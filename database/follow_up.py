"""Minimal, consent-scoped follow-up request records for family sessions."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


def _utc_now() -> datetime:
    return datetime.now(UTC)


class CounsellorFollowUpRequestModel(Base):
    """A local request marker; it contains no contact details or conversation text."""

    __tablename__ = "counsellor_follow_up_requests"
    __table_args__ = (
        CheckConstraint(
            "reason IN ('income', 'safety', 'job_security', 'progression', 'other')",
            name="follow_up_reason",
        ),
        CheckConstraint(
            "status IN ('requested', 'pending', 'closed')",
            name="follow_up_status",
        ),
        CheckConstraint("locale IN ('en', 'mr')", name="follow_up_locale"),
        ForeignKeyConstraint(
            ["participant_id", "session_id"],
            ["family_participants.participant_id", "family_participants.session_id"],
            ondelete="CASCADE",
            name="follow_up_participant_session",
        ),
        Index("ix_follow_up_session_participant", "session_id", "participant_id"),
    )

    request_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("family_sessions.session_id", ondelete="CASCADE"), nullable=False
    )
    participant_id: Mapped[str] = mapped_column(String(36), nullable=False)
    requested_by_role: Mapped[str] = mapped_column(String(16), nullable=False)
    reason: Mapped[str] = mapped_column(String(24), nullable=False)
    locale: Mapped[str] = mapped_column(String(5), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="requested")
    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now, onupdate=_utc_now
    )
