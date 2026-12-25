"""API tests for consent-gated, role-scoped counsellor follow-up requests."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from backend.dependencies import get_db_session
from backend.main import app
from database.follow_up import CounsellorFollowUpRequestModel
from database.session import create_database_engine, create_schema, create_session_factory
from tests.test_family_session_api import bearer, create_active_session


@pytest.fixture
def follow_up_client() -> Iterator[tuple[TestClient, sessionmaker[Session]]]:
    engine = create_database_engine("sqlite+pysqlite:///:memory:")
    create_schema(engine)
    factory = create_session_factory(engine)

    def override_session() -> Iterator[Session]:
        with factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_session
    try:
        with TestClient(app) as client:
            yield client, factory
    finally:
        app.dependency_overrides.pop(get_db_session, None)
        engine.dispose()


def _consent(client: TestClient, session_id: str, token: str, decision: str) -> None:
    response = client.post(
        f"/api/v1/family-sessions/{session_id}/consent",
        headers=bearer(token),
        json={
            "purpose": "counsellor_contact",
            "decision": decision,
            "policy_version": "follow-up-v1",
        },
    )
    assert response.status_code == 200


def test_follow_up_requires_explicit_contact_consent(follow_up_client) -> None:
    client, _ = follow_up_client
    created = create_active_session(client)
    token = created["participant_tokens"]["learner"]
    url = f"/api/v1/family-sessions/{created['session_id']}/follow-up-requests"

    denied = client.post(url, headers=bearer(token), json={"reason": "safety"})
    assert denied.status_code == 403

    _consent(client, created["session_id"], token, "granted")
    allowed = client.post(url, headers=bearer(token), json={"reason": "safety"})
    assert allowed.status_code == 201
    assert allowed.json()["status"] == "requested"
    assert allowed.json()["requested_by_role"] == "learner"


def test_follow_up_is_private_and_does_not_claim_delivery(follow_up_client) -> None:
    client, _ = follow_up_client
    created = create_active_session(client)
    session_id = created["session_id"]
    learner_token = created["participant_tokens"]["learner"]
    parent_token = created["participant_tokens"]["parent"]
    _consent(client, session_id, learner_token, "granted")
    _consent(client, session_id, parent_token, "granted")

    response = client.post(
        f"/api/v1/family-sessions/{session_id}/follow-up-requests",
        headers=bearer(learner_token),
        json={"reason": "job_security"},
    )
    assert response.status_code == 201
    assert "delivered" not in response.json()

    learner_list = client.get(
        f"/api/v1/family-sessions/{session_id}/follow-up-requests",
        headers=bearer(learner_token),
    )
    parent_list = client.get(
        f"/api/v1/family-sessions/{session_id}/follow-up-requests",
        headers=bearer(parent_token),
    )
    assert len(learner_list.json()) == 1
    assert parent_list.json() == []


def test_withdrawn_contact_consent_blocks_new_request(follow_up_client) -> None:
    client, _ = follow_up_client
    created = create_active_session(client)
    session_id = created["session_id"]
    token = created["participant_tokens"]["learner"]
    _consent(client, session_id, token, "granted")
    _consent(client, session_id, token, "withdrawn")

    response = client.post(
        f"/api/v1/family-sessions/{session_id}/follow-up-requests",
        headers=bearer(token),
        json={"reason": "income"},
    )
    assert response.status_code == 403


def test_duplicate_open_follow_up_request_is_rejected(follow_up_client) -> None:
    client, _ = follow_up_client
    created = create_active_session(client)
    session_id = created["session_id"]
    token = created["participant_tokens"]["learner"]
    _consent(client, session_id, token, "granted")
    url = f"/api/v1/family-sessions/{session_id}/follow-up-requests"
    first = client.post(url, headers=bearer(token), json={"reason": "progression"})
    duplicate = client.post(url, headers=bearer(token), json={"reason": "safety"})
    assert first.status_code == 201
    assert duplicate.status_code == 409
