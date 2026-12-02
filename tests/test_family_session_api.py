"""API tests for consent-gated, role-scoped family counselling sessions."""

from __future__ import annotations

from collections.abc import Iterator
from hashlib import sha256

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from backend.dependencies import get_db_session
from backend.main import app
from database.models import FamilyParticipantModel, FamilySessionModel
from database.session import create_database_engine, create_schema, create_session_factory


@pytest.fixture
def family_api_client() -> Iterator[tuple[TestClient, sessionmaker[Session]]]:
    """Use a fresh SQLite database and the real family-session API routes."""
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


def create_payload(*, parent_decision: str = "granted") -> dict:
    return {
        "participants": [
            {"role": "learner", "locale": "en"},
            {"role": "parent", "locale": "mr"},
        ],
        "consents": [
            {
                "role": "learner",
                "purpose": "session_persistence",
                "decision": "granted",
                "policy_version": "family-consent-v1",
            },
            {
                "role": "parent",
                "purpose": "session_persistence",
                "decision": parent_decision,
                "policy_version": "family-consent-v1",
            },
            {
                "role": "parent",
                "purpose": "optional_analytics",
                "decision": "declined",
                "policy_version": "family-consent-v1",
            },
        ],
    }


def create_active_session(client: TestClient) -> dict:
    response = client.post("/api/v1/family-sessions", json=create_payload())
    assert response.status_code == 201
    return response.json()


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_create_requires_both_explicit_persistence_grants_and_stages_no_rows(
    family_api_client,
) -> None:
    client, factory = family_api_client
    response = client.post(
        "/api/v1/family-sessions",
        json=create_payload(parent_decision="declined"),
    )
    assert response.status_code == 422
    with factory() as session:
        assert session.scalars(select(FamilySessionModel)).all() == []
        assert session.scalars(select(FamilyParticipantModel)).all() == []


def test_creation_returns_role_tokens_and_persists_only_their_hashes(family_api_client) -> None:
    client, factory = family_api_client
    created = create_active_session(client)
    tokens = created["participant_tokens"]

    assert created["status"] == "active"
    assert set(tokens) == {"learner", "parent"}
    assert tokens["learner"] != tokens["parent"]
    with factory() as session:
        rows = session.scalars(select(FamilyParticipantModel)).all()
        stored = {row.role: row.access_token_hash for row in rows}
    assert stored["learner"] == sha256(tokens["learner"].encode()).hexdigest()
    assert stored["parent"] == sha256(tokens["parent"].encode()).hexdigest()
    assert tokens["learner"] not in stored.values()
    assert tokens["parent"] not in stored.values()


def test_participant_tokens_enforce_role_owned_responses_and_private_reads(family_api_client) -> None:
    client, _ = family_api_client
    created = create_active_session(client)
    session_id = created["session_id"]
    learner_headers = bearer(created["participant_tokens"]["learner"])
    parent_headers = bearer(created["participant_tokens"]["parent"])

    learner_write = client.put(
        f"/api/v1/family-sessions/{session_id}/responses/learner_priorities",
        headers=learner_headers,
        json={"status": "answered", "selected_values": ["hands_on_learning"]},
    )
    assert learner_write.status_code == 200
    assert learner_write.json()["role"] == "learner"
    assert learner_write.json()["revision_count"] == 0

    forbidden = client.put(
        f"/api/v1/family-sessions/{session_id}/responses/learner_priorities",
        headers=parent_headers,
        json={"status": "answered", "selected_values": ["not_sure"]},
    )
    assert forbidden.status_code == 403

    parent_write = client.put(
        f"/api/v1/family-sessions/{session_id}/responses/parent_reported_concerns",
        headers=parent_headers,
        json={"status": "answered", "selected_values": ["workplace_safety"]},
    )
    assert parent_write.status_code == 200
    shared_write = client.put(
        f"/api/v1/family-sessions/{session_id}/responses/family_first_topic",
        headers=learner_headers,
        json={"status": "answered", "selected_values": ["compare_known_and_unknown"]},
    )
    assert shared_write.status_code == 200
    assert shared_write.json()["role"] == "shared"

    learner_view = client.get(
        f"/api/v1/family-sessions/{session_id}", headers=learner_headers
    ).json()
    parent_view = client.get(
        f"/api/v1/family-sessions/{session_id}", headers=parent_headers
    ).json()
    assert {item["prompt_id"] for item in learner_view["visible_responses"]} == {
        "learner_priorities",
        "family_first_topic",
    }
    assert {item["prompt_id"] for item in parent_view["visible_responses"]} == {
        "parent_reported_concerns",
        "family_first_topic",
    }
    assert {item["purpose"] for item in learner_view["own_consents"]} == {
        "session_persistence"
    }
    assert {item["purpose"] for item in parent_view["own_consents"]} == {
        "session_persistence",
        "optional_analytics",
    }


def test_response_options_are_allow_listed_and_revisions_are_server_counted(family_api_client) -> None:
    client, _ = family_api_client
    created = create_active_session(client)
    session_id = created["session_id"]
    headers = bearer(created["participant_tokens"]["learner"])
    url = f"/api/v1/family-sessions/{session_id}/responses/learner_priorities"

    invalid = client.put(
        url,
        headers=headers,
        json={"status": "answered", "selected_values": ["invented_option"]},
    )
    assert invalid.status_code == 422

    first = client.put(
        url,
        headers=headers,
        json={"status": "answered", "selected_values": ["hands_on_learning"]},
    )
    revised = client.put(
        url,
        headers=headers,
        json={"status": "answered", "selected_values": ["computer_based_learning"]},
    )
    assert first.status_code == revised.status_code == 200
    assert first.json()["revision_count"] == 0
    assert revised.json()["revision_count"] == 1


def test_missing_invalid_and_cross_session_tokens_are_rejected(family_api_client) -> None:
    client, _ = family_api_client
    created = create_active_session(client)
    session_id = created["session_id"]

    missing = client.get(f"/api/v1/family-sessions/{session_id}")
    invalid = client.get(
        f"/api/v1/family-sessions/{session_id}",
        headers=bearer("not-a-valid-token"),
    )
    wrong_session = client.get(
        "/api/v1/family-sessions/00000000-0000-0000-0000-000000000000",
        headers=bearer(created["participant_tokens"]["learner"]),
    )
    assert missing.status_code == 401
    assert invalid.status_code == 401
    assert wrong_session.status_code == 404


def test_persistence_withdrawal_closes_session_and_blocks_future_writes(family_api_client) -> None:
    client, _ = family_api_client
    created = create_active_session(client)
    session_id = created["session_id"]
    learner_headers = bearer(created["participant_tokens"]["learner"])
    parent_headers = bearer(created["participant_tokens"]["parent"])

    withdrawal = client.post(
        f"/api/v1/family-sessions/{session_id}/consent",
        headers=parent_headers,
        json={
            "purpose": "session_persistence",
            "decision": "withdrawn",
            "policy_version": "family-consent-v2",
        },
    )
    assert withdrawal.status_code == 200
    assert withdrawal.json()["session_status"] == "withdrawn"

    view = client.get(
        f"/api/v1/family-sessions/{session_id}", headers=learner_headers
    )
    assert view.status_code == 200
    assert view.json()["status"] == "withdrawn"

    blocked = client.put(
        f"/api/v1/family-sessions/{session_id}/responses/learner_priorities",
        headers=learner_headers,
        json={"status": "answered", "selected_values": ["hands_on_learning"]},
    )
    assert blocked.status_code == 422
