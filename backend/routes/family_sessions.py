"""Consent-aware API for the role-separated family counselling prototype."""

from __future__ import annotations

from hashlib import sha256
from secrets import token_urlsafe
from typing import Literal

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.counselling_flow import PROMPT_BY_ID
from backend.dependencies import get_db_session
from core.family_sessions import FamilyConsentInput, FamilyParticipantInput, FamilyResponseInput
from database.models import FamilyParticipantModel
from database.repositories import FamilySessionValidationError, SqlAlchemyFamilySessionRepository

router = APIRouter(prefix="/api/v1/family-sessions", tags=["family sessions"])


class ParticipantCreate(BaseModel):
    role: Literal["learner", "parent"]
    locale: Literal["en", "mr"] = "en"


class ConsentCreate(BaseModel):
    role: Literal["learner", "parent"]
    purpose: Literal["session_persistence", "counsellor_contact", "optional_analytics"]
    decision: Literal["granted", "declined"]
    policy_version: str = Field(min_length=1, max_length=40)


class FamilySessionCreate(BaseModel):
    participants: list[ParticipantCreate]
    consents: list[ConsentCreate]


class FamilyConsentUpdate(BaseModel):
    purpose: Literal["session_persistence", "counsellor_contact", "optional_analytics"]
    decision: Literal["granted", "declined", "withdrawn"]
    policy_version: str = Field(min_length=1, max_length=40)


class FamilyResponseWrite(BaseModel):
    status: Literal["answered", "empty", "skipped"]
    selected_values: list[str] = Field(default_factory=list, max_length=12)


class ParticipantView(BaseModel):
    role: Literal["learner", "parent"]
    locale: Literal["en", "mr"]


class ConsentView(BaseModel):
    purpose: str
    decision: str
    policy_version: str
    recorded_at: str


class ResponseView(BaseModel):
    prompt_id: str
    role: Literal["learner", "parent", "shared"]
    category: str
    status: Literal["answered", "empty", "skipped"]
    selected_values: list[str]
    revision_count: int
    updated_at: str


class FamilySessionView(BaseModel):
    session_id: str
    status: Literal["active", "completed", "withdrawn"]
    created_at: str
    updated_at: str
    participants: list[ParticipantView]
    own_consents: list[ConsentView]
    visible_responses: list[ResponseView]


class FamilySessionCreated(BaseModel):
    session_id: str
    status: Literal["active"]
    participant_tokens: dict[Literal["learner", "parent"], str]
    token_warning: str


class ConsentUpdated(BaseModel):
    purpose: str
    decision: str
    policy_version: str
    session_status: Literal["active", "completed", "withdrawn"]
    recorded_at: str


def _token_hash(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()


def get_current_participant(
    authorization: str | None = Header(default=None, alias="Authorization"),
    session: Session = Depends(get_db_session),
) -> FamilyParticipantModel:
    """Resolve a role-scoped bearer capability without claiming real-world identity."""
    scheme, separator, credential = (authorization or "").partition(" ")
    token = credential.strip()
    if (
        not separator
        or scheme.lower() != "bearer"
        or len(token) < 32
        or len(token) > 128
        or any(character.isspace() for character in token)
    ):
        raise HTTPException(
            status_code=401,
            detail="A valid participant bearer token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    participant = SqlAlchemyFamilySessionRepository(session).get_participant_by_token_hash(
        _token_hash(token)
    )
    if participant is None:
        raise HTTPException(
            status_code=401,
            detail="A valid participant bearer token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return participant


def _session_view(
    repository: SqlAlchemyFamilySessionRepository,
    session_id: str,
    participant: FamilyParticipantModel,
) -> FamilySessionView:
    header = repository.get_session(session_id)
    if header is None:
        raise HTTPException(status_code=404, detail="Family session not found.")

    participant_rows = repository.list_participants(session_id)
    consent_rows = repository.list_consents(session_id)
    response_rows = repository.list_responses(session_id)

    return FamilySessionView(
        session_id=header.session_id,
        status=header.status,
        created_at=header.created_at.isoformat(),
        updated_at=header.updated_at.isoformat(),
        participants=[
            ParticipantView(role=row.role, locale=row.locale) for row in participant_rows
        ],
        own_consents=[
            ConsentView(
                purpose=row.purpose,
                decision=row.decision,
                policy_version=row.policy_version,
                recorded_at=row.recorded_at.isoformat(),
            )
            for row in consent_rows
            if row.participant_id == participant.participant_id
        ],
        # A participant sees their own role-owned answers and shared discussion items,
        # not the other participant's private preference/concern responses.
        visible_responses=[
            ResponseView(
                prompt_id=row.prompt_id,
                role=row.role,
                category=row.category,
                status=row.status,
                selected_values=list(row.selected_values),
                revision_count=row.revision_count,
                updated_at=row.updated_at.isoformat(),
            )
            for row in response_rows
            if row.role in (participant.role, "shared")
        ],
    )


@router.post("", response_model=FamilySessionCreated, status_code=201)
def create_family_session(
    request: FamilySessionCreate,
    session: Session = Depends(get_db_session),
) -> FamilySessionCreated:
    """Create a session only after explicit persistence consent from both roles."""
    repository = SqlAlchemyFamilySessionRepository(session)
    participant_tokens = {
        "learner": token_urlsafe(32),
        "parent": token_urlsafe(32),
    }
    try:
        session_id = repository.create_session(
            participants=(
                FamilyParticipantInput(role=item.role, locale=item.locale)
                for item in request.participants
            ),
            consents=(
                FamilyConsentInput(
                    role=item.role,
                    purpose=item.purpose,
                    decision=item.decision,
                    policy_version=item.policy_version,
                )
                for item in request.consents
            ),
            access_token_hashes={
                role: _token_hash(token) for role, token in participant_tokens.items()
            },
        )
        session.commit()
    except FamilySessionValidationError as exc:
        session.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        session.rollback()
        raise

    return FamilySessionCreated(
        session_id=session_id,
        status="active",
        participant_tokens=participant_tokens,
        token_warning=(
            "Prototype only: the creator receives both role tokens. Hand them to participants "
            "separately and privately; tokens do not verify real-world identity."
        ),
    )


@router.get("/{session_id}", response_model=FamilySessionView)
def get_family_session(
    session_id: str,
    session: Session = Depends(get_db_session),
    participant: FamilyParticipantModel = Depends(get_current_participant),
) -> FamilySessionView:
    """Read the caller's own consent and answers plus shared discussion responses."""
    if participant.session_id != session_id:
        raise HTTPException(status_code=404, detail="Family session not found.")
    return _session_view(SqlAlchemyFamilySessionRepository(session), session_id, participant)


@router.put("/{session_id}/responses/{prompt_id}", response_model=ResponseView)
def save_family_response(
    session_id: str,
    prompt_id: str,
    request: FamilyResponseWrite,
    session: Session = Depends(get_db_session),
    participant: FamilyParticipantModel = Depends(get_current_participant),
) -> ResponseView:
    """Save one allow-listed prompt response under the authenticated participant role."""
    if participant.session_id != session_id:
        raise HTTPException(status_code=404, detail="Family session not found.")

    prompt = PROMPT_BY_ID.get(prompt_id)
    if prompt is None:
        raise HTTPException(status_code=404, detail="Counselling prompt not found.")
    if prompt.role != "shared" and prompt.role != participant.role:
        raise HTTPException(status_code=403, detail="This prompt belongs to the other participant.")
    if len(set(request.selected_values)) != len(request.selected_values):
        raise HTTPException(status_code=422, detail="Duplicate options are not allowed.")
    if any(value not in prompt.options for value in request.selected_values):
        raise HTTPException(status_code=422, detail="One or more options are not valid for this prompt.")

    repository = SqlAlchemyFamilySessionRepository(session)
    existing = repository.get_response(session_id, prompt_id)
    response_role = "shared" if prompt.role == "shared" else participant.role
    try:
        saved = repository.save_response(
            session_id=session_id,
            response=FamilyResponseInput(
                role=response_role,
                prompt_id=prompt.prompt_id,
                category=prompt.category,
                status=request.status,
                selected_values=tuple(request.selected_values),
                revision_count=existing.revision_count + 1 if existing is not None else 0,
            ),
        )
        session.commit()
    except KeyError as exc:
        session.rollback()
        raise HTTPException(status_code=404, detail="Family session not found.") from exc
    except FamilySessionValidationError as exc:
        session.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        session.rollback()
        raise

    return ResponseView(
        prompt_id=saved.prompt_id,
        role=saved.role,
        category=saved.category,
        status=saved.status,
        selected_values=list(saved.selected_values),
        revision_count=saved.revision_count,
        updated_at=saved.updated_at.isoformat(),
    )


@router.post("/{session_id}/consent", response_model=ConsentUpdated)
def update_family_consent(
    session_id: str,
    request: FamilyConsentUpdate,
    session: Session = Depends(get_db_session),
    participant: FamilyParticipantModel = Depends(get_current_participant),
) -> ConsentUpdated:
    """Append a consent change for the caller's role; persistence withdrawal closes the session."""
    if participant.session_id != session_id:
        raise HTTPException(status_code=404, detail="Family session not found.")

    repository = SqlAlchemyFamilySessionRepository(session)
    try:
        record = repository.record_consent(
            session_id=session_id,
            role=participant.role,
            purpose=request.purpose,
            decision=request.decision,
            policy_version=request.policy_version,
        )
        session.commit()
    except KeyError as exc:
        session.rollback()
        raise HTTPException(status_code=404, detail="Family session not found.") from exc
    except FamilySessionValidationError as exc:
        session.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        session.rollback()
        raise

    header = repository.get_session(session_id)
    if header is None:
        raise HTTPException(status_code=404, detail="Family session not found.")
    return ConsentUpdated(
        purpose=record.purpose,
        decision=record.decision,
        policy_version=record.policy_version,
        session_status=header.status,
        recorded_at=record.recorded_at.isoformat(),
    )
