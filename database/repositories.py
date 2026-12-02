"""SQLAlchemy adapters implementing the storage-independent repository contracts."""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from core.domain import CourseRecord, OutcomeEvidenceRecord
from core.family_sessions import FamilyConsentInput, FamilyParticipantInput, FamilyResponseInput
from database.models import CourseModel, FamilyConsentRecordModel, FamilyParticipantModel, FamilyResponseModel, FamilySessionModel, OutcomeEvidenceModel
from services.repositories import CourseQuery, OutcomeQuery


class SqlAlchemyCourseRepository:
    """Session-scoped course repository; callers own transaction boundaries."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add_course(self, record: CourseRecord) -> None:
        """Stage a new course record; the caller commits or rolls back."""
        self._session.add(CourseModel.from_domain(record))
        self._session.flush()

    def list_courses(self, query: CourseQuery | None = None) -> tuple[CourseRecord, ...]:
        statement = select(CourseModel)
        if query is not None:
            for field_name in ("state", "district", "trade", "provider_id"):
                expected = getattr(query, field_name)
                if expected is not None:
                    column = getattr(CourseModel, field_name)
                    statement = statement.where(func.lower(column) == expected.strip().lower())
            if query.min_nsqf_level is not None:
                statement = statement.where(CourseModel.nsqf_level >= query.min_nsqf_level)
            if query.max_nsqf_level is not None:
                statement = statement.where(CourseModel.nsqf_level <= query.max_nsqf_level)
            statement = statement.offset(query.offset)
            if query.limit is not None:
                statement = statement.limit(query.limit)
        records = self._session.scalars(statement.order_by(CourseModel.course_id)).all()
        return tuple(record.to_domain() for record in records)

    def get_course(self, course_id: str) -> CourseRecord | None:
        record = self._session.get(CourseModel, course_id)
        return record.to_domain() if record is not None else None


class SqlAlchemyOutcomeEvidenceRepository:
    """Session-scoped outcome repository that never broadens evidence scope."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add_outcome(self, record: OutcomeEvidenceRecord) -> None:
        """Stage a new outcome record; the caller commits or rolls back."""
        self._session.add(OutcomeEvidenceModel.from_domain(record))
        self._session.flush()

    def list_outcomes(self, query: OutcomeQuery | None = None) -> tuple[OutcomeEvidenceRecord, ...]:
        statement = select(OutcomeEvidenceModel)
        if query is not None:
            for field_name in (
                "metric_code",
                "trade_or_job_role",
                "provider_id",
                "state",
                "district",
                "geography_level",
                "geography_name",
                "cohort_period",
                "observation_period",
                "verification_status",
            ):
                expected = getattr(query, field_name)
                if expected is not None:
                    column = getattr(OutcomeEvidenceModel, field_name)
                    statement = statement.where(func.lower(column) == expected.strip().lower())
            if query.provider_id is not None:
                statement = statement.where(OutcomeEvidenceModel.geography_level == "provider")
            statement = statement.offset(query.offset)
            if query.limit is not None:
                statement = statement.limit(query.limit)
        records = self._session.scalars(statement.order_by(OutcomeEvidenceModel.evidence_id)).all()
        return tuple(record.to_domain() for record in records)

    def get_outcome(self, evidence_id: str) -> OutcomeEvidenceRecord | None:
        record = self._session.get(OutcomeEvidenceModel, evidence_id)
        return record.to_domain() if record is not None else None


class FamilySessionValidationError(ValueError):
    """Raised when a family-session write violates consent or role invariants."""


class SqlAlchemyFamilySessionRepository:
    """Persist role-separated family sessions behind explicit consent gates."""

    _ROLES = ("learner", "parent")
    _PURPOSES = ("session_persistence", "counsellor_contact", "optional_analytics")

    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _version(value: str) -> str:
        value = value.strip()
        if not value or len(value) > 40:
            raise FamilySessionValidationError("A valid consent policy version is required.")
        return value

    def create_session(
        self,
        *,
        participants: Iterable[FamilyParticipantInput],
        consents: Iterable[FamilyConsentInput],
        session_id: str | None = None,
        access_token_hashes: Mapping[str, str] | None = None,
    ) -> str:
        """Create only after both participants grant session persistence."""
        by_role: dict[str, FamilyParticipantInput] = {}
        for participant in participants:
            if participant.role not in self._ROLES or participant.role in by_role:
                raise FamilySessionValidationError("Provide one learner and one parent participant.")
            if participant.locale not in ("en", "mr"):
                raise FamilySessionValidationError("Participant locale must be en or mr.")
            by_role[participant.role] = participant
        if set(by_role) != set(self._ROLES):
            raise FamilySessionValidationError("Provide one learner and one parent participant.")

        consent_map: dict[tuple[str, str], FamilyConsentInput] = {}
        for consent in consents:
            if consent.role not in self._ROLES or consent.purpose not in self._PURPOSES:
                raise FamilySessionValidationError("Unsupported consent role or purpose.")
            if consent.decision not in ("granted", "declined"):
                raise FamilySessionValidationError("Initial consent must be granted or declined.")
            key = (consent.role, consent.purpose)
            if key in consent_map:
                raise FamilySessionValidationError("Duplicate initial consent decision.")
            self._version(consent.policy_version)
            consent_map[key] = consent
        if any(
            (consent_map.get((role, "session_persistence")) is None)
            or consent_map[(role, "session_persistence")].decision != "granted"
            for role in self._ROLES
        ):
            raise FamilySessionValidationError("Both learner and parent must explicitly grant session persistence.")

        if access_token_hashes is not None:
            if set(access_token_hashes) != set(self._ROLES):
                raise FamilySessionValidationError("Provide one access-token hash for each participant.")
            if any(
                len(value) != 64 or any(character not in "0123456789abcdef" for character in value)
                for value in access_token_hashes.values()
            ):
                raise FamilySessionValidationError("Participant access-token hashes must be SHA-256 hex digests.")

        resolved_id = (session_id or str(uuid4())).strip()
        if not resolved_id or len(resolved_id) > 36:
            raise FamilySessionValidationError("Session ID must contain 1 to 36 characters.")
        header = FamilySessionModel(session_id=resolved_id, status="active")
        participant_rows = {
            role: FamilyParticipantModel(
                participant_id=str(uuid4()), session_id=resolved_id, role=role,
                locale=participant.locale,
                access_token_hash=(access_token_hashes or {}).get(role),
            )
            for role, participant in by_role.items()
        }
        consent_rows = [
            FamilyConsentRecordModel(
                session_id=resolved_id,
                participant_id=participant_rows[item.role].participant_id,
                purpose=item.purpose,
                decision=item.decision,
                policy_version=self._version(item.policy_version),
            )
            for item in consent_map.values()
        ]
        self._session.add(header)
        self._session.flush()
        self._session.add_all(participant_rows.values())
        self._session.flush()
        self._session.add_all(consent_rows)
        self._session.flush()
        return resolved_id

    def get_session(self, session_id: str) -> FamilySessionModel | None:
        return self._session.get(FamilySessionModel, session_id)

    def get_participant_by_token_hash(self, token_hash: str) -> FamilyParticipantModel | None:
        """Resolve a role-scoped bearer token using its one-way database hash."""
        statement = select(FamilyParticipantModel).where(
            FamilyParticipantModel.access_token_hash == token_hash
        )
        return self._session.scalar(statement)

    def get_response(self, session_id: str, prompt_id: str) -> FamilyResponseModel | None:
        """Fetch one response so the service can assign revision counts server-side."""
        statement = select(FamilyResponseModel).where(
            FamilyResponseModel.session_id == session_id,
            FamilyResponseModel.prompt_id == prompt_id,
        )
        return self._session.scalar(statement)

    def list_participants(self, session_id: str) -> tuple[FamilyParticipantModel, ...]:
        statement = select(FamilyParticipantModel).where(
            FamilyParticipantModel.session_id == session_id
        ).order_by(FamilyParticipantModel.role)
        return tuple(self._session.scalars(statement).all())

    def list_consents(self, session_id: str) -> tuple[FamilyConsentRecordModel, ...]:
        statement = select(FamilyConsentRecordModel).where(
            FamilyConsentRecordModel.session_id == session_id
        ).order_by(FamilyConsentRecordModel.consent_id)
        return tuple(self._session.scalars(statement).all())

    def list_responses(self, session_id: str) -> tuple[FamilyResponseModel, ...]:
        statement = select(FamilyResponseModel).where(
            FamilyResponseModel.session_id == session_id
        ).order_by(FamilyResponseModel.response_id)
        return tuple(self._session.scalars(statement).all())

    def _latest_persistence_decision(self, session_id: str, role: str) -> str | None:
        statement = (
            select(FamilyConsentRecordModel.decision)
            .join(FamilyParticipantModel, FamilyParticipantModel.participant_id == FamilyConsentRecordModel.participant_id)
            .where(
                FamilyConsentRecordModel.session_id == session_id,
                FamilyParticipantModel.role == role,
                FamilyConsentRecordModel.purpose == "session_persistence",
            )
            .order_by(FamilyConsentRecordModel.consent_id.desc())
            .limit(1)
        )
        return self._session.scalar(statement)

    def record_consent(
        self, *, session_id: str, role: str, purpose: str, decision: str, policy_version: str
    ) -> FamilyConsentRecordModel:
        """Append a consent decision; persistence withdrawal closes the session."""
        if role not in self._ROLES or purpose not in self._PURPOSES:
            raise FamilySessionValidationError("Unsupported consent role or purpose.")
        if decision not in ("granted", "declined", "withdrawn"):
            raise FamilySessionValidationError("Unsupported consent decision.")
        header = self.get_session(session_id)
        if header is None:
            raise KeyError("Family session not found.")
        if header.status != "active":
            raise FamilySessionValidationError("A closed or withdrawn session cannot be changed.")
        participant = self._session.scalar(select(FamilyParticipantModel).where(
            FamilyParticipantModel.session_id == session_id,
            FamilyParticipantModel.role == role,
        ))
        if participant is None:
            raise FamilySessionValidationError("Participant role does not belong to this session.")
        record = FamilyConsentRecordModel(
            session_id=session_id, participant_id=participant.participant_id,
            purpose=purpose, decision=decision, policy_version=self._version(policy_version),
        )
        self._session.add(record)
        if purpose == "session_persistence" and decision != "granted":
            header.status = "withdrawn"
            header.updated_at = datetime.now(UTC)
        self._session.flush()
        return record

    def save_response(self, *, session_id: str, response: FamilyResponseInput) -> FamilyResponseModel:
        """Insert or revise one role-owned option response after both current grants."""
        if response.role not in ("learner", "parent", "shared"):
            raise FamilySessionValidationError("Response role must be learner, parent or shared.")
        if not response.prompt_id.strip() or len(response.prompt_id) > 80:
            raise FamilySessionValidationError("Prompt ID must contain 1 to 80 characters.")
        if not response.category.strip() or len(response.category) > 40:
            raise FamilySessionValidationError("Response category must contain 1 to 40 characters.")
        if response.status not in ("answered", "empty", "skipped"):
            raise FamilySessionValidationError("Unsupported response status.")
        if isinstance(response.revision_count, bool) or not isinstance(response.revision_count, int) or response.revision_count < 0:
            raise FamilySessionValidationError("Revision count must be a non-negative integer.")
        if response.status == "answered" and not response.selected_values:
            raise FamilySessionValidationError("Answered responses require at least one option.")
        if response.status != "answered" and response.selected_values:
            raise FamilySessionValidationError("Empty and skipped responses cannot contain selected options.")
        if any(not value.strip() or len(value) > 80 for value in response.selected_values):
            raise FamilySessionValidationError("Selected values must be non-empty option IDs.")

        header = self.get_session(session_id)
        if header is None:
            raise KeyError("Family session not found.")
        if header.status != "active":
            raise FamilySessionValidationError("Only active sessions can accept responses.")
        if any(self._latest_persistence_decision(session_id, role) != "granted" for role in self._ROLES):
            raise FamilySessionValidationError("Current learner and parent persistence consent is required.")

        participant_id = None
        if response.role in self._ROLES:
            participant = self._session.scalar(select(FamilyParticipantModel).where(
                FamilyParticipantModel.session_id == session_id,
                FamilyParticipantModel.role == response.role,
            ))
            if participant is None:
                raise FamilySessionValidationError("Response owner is not part of this session.")
            participant_id = participant.participant_id

        existing = self._session.scalar(select(FamilyResponseModel).where(
            FamilyResponseModel.session_id == session_id,
            FamilyResponseModel.prompt_id == response.prompt_id,
        ))
        if existing is not None and existing.role != response.role:
            raise FamilySessionValidationError("A prompt response cannot be reassigned to another participant role.")
        if existing is None:
            existing = FamilyResponseModel(
                session_id=session_id, participant_id=participant_id, role=response.role,
                prompt_id=response.prompt_id, category=response.category, status=response.status,
                selected_values=list(response.selected_values), revision_count=response.revision_count,
            )
            self._session.add(existing)
        else:
            existing.participant_id = participant_id
            existing.category = response.category
            existing.status = response.status
            existing.selected_values = list(response.selected_values)
            existing.revision_count = response.revision_count
            existing.updated_at = datetime.now(UTC)
        self._session.flush()
        return existing
