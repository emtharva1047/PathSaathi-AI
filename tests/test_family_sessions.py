"""Persistence and consent-gate tests for joint family counselling sessions."""

from __future__ import annotations

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from core.family_sessions import FamilyConsentInput, FamilyParticipantInput, FamilyResponseInput
from database.models import FamilyConsentRecordModel, FamilyResponseModel, FamilySessionModel
from database.repositories import FamilySessionValidationError, SqlAlchemyFamilySessionRepository
from database.session import create_database_engine, create_schema, create_session_factory


@pytest.fixture
def family_session():
    engine = create_database_engine("sqlite+pysqlite:///:memory:")
    create_schema(engine)
    factory = create_session_factory(engine)
    with factory() as session:
        yield session
    engine.dispose()


def participants():
    return (
        FamilyParticipantInput("learner", "en"),
        FamilyParticipantInput("parent", "mr"),
    )


def consents(*, learner="granted", parent="granted"):
    return (
        FamilyConsentInput("learner", "session_persistence", learner, "family-consent-v1"),
        FamilyConsentInput("parent", "session_persistence", parent, "family-consent-v1"),
    )


def create_active_session(repository):
    return repository.create_session(participants=participants(), consents=consents())


def test_creation_requires_explicit_grants_from_both_roles(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    with pytest.raises(FamilySessionValidationError, match="Both learner and parent"):
        repository.create_session(
            participants=participants(),
            consents=(FamilyConsentInput("learner", "session_persistence", "granted", "v1"),),
        )
    with pytest.raises(FamilySessionValidationError, match="Both learner and parent"):
        repository.create_session(participants=participants(), consents=consents(parent="declined"))
    assert family_session.scalars(select(FamilySessionModel)).all() == []


def test_creation_persists_distinct_roles_locales_and_optional_consent(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    initial = consents() + (
        FamilyConsentInput("parent", "optional_analytics", "declined", "family-consent-v1"),
    )
    session_id = repository.create_session(participants=participants(), consents=initial)
    family_session.commit()
    stored = repository.get_session(session_id)
    assert stored is not None and stored.status == "active"
    assert {p.role: p.locale for p in repository.list_participants(session_id)} == {
        "learner": "en", "parent": "mr"
    }
    assert [(c.purpose, c.decision) for c in repository.list_consents(session_id)] == [
        ("session_persistence", "granted"),
        ("session_persistence", "granted"),
        ("optional_analytics", "declined"),
    ]


def test_answers_round_trip_with_role_ownership_and_revision(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    session_id = create_active_session(repository)
    learner = repository.save_response(
        session_id=session_id,
        response=FamilyResponseInput(
            "learner", "learner_priorities", "preference", "answered",
            ("hands_on_learning", "further_progression"),
        ),
    )
    parent = repository.save_response(
        session_id=session_id,
        response=FamilyResponseInput("parent", "parent_reported_concerns", "concern", "skipped"),
    )
    shared = repository.save_response(
        session_id=session_id,
        response=FamilyResponseInput("shared", "family_first_topic", "discussion", "empty"),
    )
    family_session.commit()
    stored = repository.list_responses(session_id)
    assert [(r.role, r.status, r.selected_values) for r in stored] == [
        ("learner", "answered", ["hands_on_learning", "further_progression"]),
        ("parent", "skipped", []),
        ("shared", "empty", []),
    ]
    assert learner.participant_id is not None and parent.participant_id is not None
    assert learner.participant_id != parent.participant_id and shared.participant_id is None

    revised = repository.save_response(
        session_id=session_id,
        response=FamilyResponseInput(
            "learner", "learner_priorities", "preference", "answered",
            ("computer_based_learning",), 1,
        ),
    )
    family_session.commit()
    assert revised.response_id == learner.response_id
    assert len(repository.list_responses(session_id)) == 3
    assert repository.list_responses(session_id)[0].selected_values == ["computer_based_learning"]
    assert repository.list_responses(session_id)[0].revision_count == 1


def test_prompt_cannot_be_reassigned_to_another_role(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    session_id = create_active_session(repository)
    repository.save_response(
        session_id=session_id,
        response=FamilyResponseInput("learner", "owned_prompt", "preference", "answered", ("a",)),
    )
    with pytest.raises(FamilySessionValidationError, match="cannot be reassigned"):
        repository.save_response(
            session_id=session_id,
            response=FamilyResponseInput("parent", "owned_prompt", "concern", "answered", ("b",)),
        )


def test_persistence_withdrawal_closes_session_and_blocks_writes(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    session_id = create_active_session(repository)
    repository.record_consent(
        session_id=session_id, role="parent", purpose="session_persistence",
        decision="withdrawn", policy_version="family-consent-v2",
    )
    family_session.commit()
    stored = repository.get_session(session_id)
    assert stored is not None and stored.status == "withdrawn"
    assert repository.list_consents(session_id)[-1].decision == "withdrawn"
    with pytest.raises(FamilySessionValidationError, match="Only active sessions"):
        repository.save_response(
            session_id=session_id,
            response=FamilyResponseInput("learner", "after_withdrawal", "preference", "answered", ("a",)),
        )


def test_optional_analytics_withdrawal_does_not_revoke_persistence(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    session_id = repository.create_session(
        participants=participants(),
        consents=consents() + (
            FamilyConsentInput("learner", "optional_analytics", "granted", "family-consent-v1"),
        ),
    )
    repository.record_consent(
        session_id=session_id, role="learner", purpose="optional_analytics",
        decision="withdrawn", policy_version="family-consent-v2",
    )
    stored = repository.get_session(session_id)
    assert stored is not None and stored.status == "active"
    repository.save_response(
        session_id=session_id,
        response=FamilyResponseInput(
            "learner", "learner_evidence_questions", "question", "answered",
            ("qualification_requirements",),
        ),
    )


def test_database_rejects_cross_session_response_participant(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    first, second = create_active_session(repository), create_active_session(repository)
    learner = next(p for p in repository.list_participants(first) if p.role == "learner")
    family_session.add(FamilyResponseModel(
        session_id=second, participant_id=learner.participant_id, role="learner",
        prompt_id="cross_session", category="preference", status="answered",
        selected_values=["a"], revision_count=0,
    ))
    with pytest.raises(IntegrityError):
        family_session.flush()


def test_database_rejects_cross_session_consent_participant(family_session) -> None:
    repository = SqlAlchemyFamilySessionRepository(family_session)
    first, second = create_active_session(repository), create_active_session(repository)
    learner = next(p for p in repository.list_participants(first) if p.role == "learner")
    family_session.add(FamilyConsentRecordModel(
        session_id=second, participant_id=learner.participant_id, purpose="optional_analytics",
        decision="granted", policy_version="family-consent-v1",
    ))
    with pytest.raises(IntegrityError):
        family_session.flush()
