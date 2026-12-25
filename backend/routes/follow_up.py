"""Truthful, participant-scoped counsellor follow-up request queue."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.dependencies import get_db_session
from backend.routes.family_sessions import get_current_participant
from database.follow_up import CounsellorFollowUpRequestModel
from database.models import FamilyConsentRecordModel, FamilyParticipantModel, FamilySessionModel

router = APIRouter(
    prefix="/api/v1/family-sessions/{session_id}/follow-up-requests",
    tags=["counsellor follow-up"],
)


class FollowUpCreate(BaseModel):
    reason: Literal["income", "safety", "job_security", "progression", "other"]


class FollowUpView(BaseModel):
    request_id: str
    session_id: str
    requested_by_role: Literal["learner", "parent"]
    reason: str
    locale: Literal["en", "mr"]
    status: Literal["requested", "pending", "closed"]
    requested_at: str
    updated_at: str


def _latest_consent(
    session: Session, participant_id: str, purpose: str
) -> FamilyConsentRecordModel | None:
    return session.scalar(
        select(FamilyConsentRecordModel)
        .where(
            FamilyConsentRecordModel.participant_id == participant_id,
            FamilyConsentRecordModel.purpose == purpose,
        )
        .order_by(
            FamilyConsentRecordModel.recorded_at.desc(),
            FamilyConsentRecordModel.consent_id.desc(),
        )
        .limit(1)
    )


def _view(row: CounsellorFollowUpRequestModel) -> FollowUpView:
    return FollowUpView(
        request_id=row.request_id,
        session_id=row.session_id,
        requested_by_role=row.requested_by_role,
        reason=row.reason,
        locale=row.locale,
        status=row.status,
        requested_at=row.requested_at.isoformat(),
        updated_at=row.updated_at.isoformat(),
    )


@router.post("", response_model=FollowUpView, status_code=201)
def create_follow_up_request(
    session_id: str,
    request: FollowUpCreate,
    session: Session = Depends(get_db_session),
    participant: FamilyParticipantModel = Depends(get_current_participant),
) -> FollowUpView:
    """Record a request only after the caller's own contact and persistence consent."""
    if participant.session_id != session_id:
        raise HTTPException(status_code=404, detail="Family session not found.")

    family_session = session.get(FamilySessionModel, session_id)
    if family_session is None:
        raise HTTPException(status_code=404, detail="Family session not found.")
    if family_session.status != "active":
        raise HTTPException(status_code=409, detail="This family session is not active.")

    for purpose in ("session_persistence", "counsellor_contact"):
        consent = _latest_consent(session, participant.participant_id, purpose)
        if consent is None or consent.decision != "granted":
            raise HTTPException(
                status_code=403,
                detail="The participant must grant persistence and counsellor-contact consent.",
            )

    active_request = session.scalar(
        select(CounsellorFollowUpRequestModel).where(
            CounsellorFollowUpRequestModel.session_id == session_id,
            CounsellorFollowUpRequestModel.participant_id == participant.participant_id,
            CounsellorFollowUpRequestModel.status.in_(("requested", "pending")),
        )
    )
    if active_request is not None:
        raise HTTPException(
            status_code=409,
            detail="An open follow-up request already exists for this participant.",
        )

    now = datetime.now(UTC)
    row = CounsellorFollowUpRequestModel(
        request_id=str(uuid4()),
        session_id=session_id,
        participant_id=participant.participant_id,
        requested_by_role=participant.role,
        reason=request.reason,
        locale=participant.locale,
        status="requested",
        requested_at=now,
        updated_at=now,
    )
    try:
        session.add(row)
        session.commit()
        session.refresh(row)
    except Exception:
        session.rollback()
        raise
    return _view(row)


@router.get("", response_model=list[FollowUpView])
def list_follow_up_requests(
    session_id: str,
    session: Session = Depends(get_db_session),
    participant: FamilyParticipantModel = Depends(get_current_participant),
) -> list[FollowUpView]:
    """Return only the caller's requests; never expose the other participant's requests."""
    if participant.session_id != session_id:
        raise HTTPException(status_code=404, detail="Family session not found.")
    rows = session.scalars(
        select(CounsellorFollowUpRequestModel)
        .where(
            CounsellorFollowUpRequestModel.session_id == session_id,
            CounsellorFollowUpRequestModel.participant_id == participant.participant_id,
        )
        .order_by(CounsellorFollowUpRequestModel.requested_at.desc())
    ).all()
    return [_view(row) for row in rows]
