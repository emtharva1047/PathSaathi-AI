"""Deterministic, provenance-gated retrieval for counselling answers.

Retrieval is deliberately independent of an LLM provider. It applies exact scope
filters before returning evidence and never broadens a provider query to regional data.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal

from core.domain import GeographyLevel, OutcomeEvidenceRecord
from services.repositories import OutcomeEvidenceRepository, OutcomeQuery

RetrievalStatus = Literal["evidence_found", "insufficient_evidence"]


@dataclass(frozen=True, slots=True)
class EvidenceRequest:
    """Exact evidence scope supplied by the counselling flow."""

    metric_code: str
    geography_level: GeographyLevel
    geography_name: str
    trade_or_job_role: str | None = None
    provider_id: str | None = None
    state: str | None = None
    district: str | None = None
    cohort_period: str | None = None
    observation_period: str | None = None
    top_k: int = 5
    max_age_days: int = 730

    def __post_init__(self) -> None:
        for name in ("metric_code", "geography_name"):
            value = getattr(self, name)
            if not value or not value.strip():
                raise ValueError(f"{name} is required.")
        if self.provider_id is not None and self.geography_level != "provider":
            raise ValueError("provider_id requires provider-level geography.")
        if isinstance(self.top_k, bool) or not 1 <= self.top_k <= 20:
            raise ValueError("top_k must be between 1 and 20.")
        if isinstance(self.max_age_days, bool) or not 1 <= self.max_age_days <= 3650:
            raise ValueError("max_age_days must be between 1 and 3650.")


@dataclass(frozen=True, slots=True)
class RetrievedEvidence:
    """One independently sourced observation; metrics are never pooled."""

    record: OutcomeEvidenceRecord
    source_id: str


@dataclass(frozen=True, slots=True)
class RetrievalResult:
    status: RetrievalStatus
    evidence: tuple[RetrievedEvidence, ...]
    as_of: date
    limitations: tuple[str, ...]


def retrieve_approved_evidence(
    repository: OutcomeEvidenceRepository,
    request: EvidenceRequest,
    *,
    as_of: date | None = None,
) -> RetrievalResult:
    """Return only fresh, verified, numeric evidence matching the exact request.

    No fallback geography, cohort widening, metric aggregation or synthetic-data
    substitution is performed. The caller must render each record separately.
    """
    today = as_of or date.today()
    query = OutcomeQuery(
        metric_code=request.metric_code,
        trade_or_job_role=request.trade_or_job_role,
        provider_id=request.provider_id,
        state=request.state,
        district=request.district,
        geography_level=request.geography_level,
        geography_name=request.geography_name,
        cohort_period=request.cohort_period,
        observation_period=request.observation_period,
        verification_status="verified",
        limit=100,
        offset=0,
    )
    candidates = repository.list_outcomes(query)
    cutoff = today - timedelta(days=request.max_age_days)
    approved: list[RetrievedEvidence] = []
    for record in candidates:
        if not record.is_verified_displayable:
            continue
        if record.last_verified_at is None or record.last_verified_at < cutoff:
            continue
        # Defend the service boundary even if a repository adapter ignores filters.
        if record.metric_code != request.metric_code:
            continue
        if record.geography_level != request.geography_level:
            continue
        if record.geography_name.casefold() != request.geography_name.casefold():
            continue
        if record.trade_or_job_role != request.trade_or_job_role:
            continue
        if record.provider_id != request.provider_id:
            continue
        if record.state != request.state or record.district != request.district:
            continue
        if record.cohort_period != request.cohort_period:
            continue
        if record.observation_period != request.observation_period:
            continue
        approved.append(RetrievedEvidence(record=record, source_id=record.evidence_id))
        if len(approved) == request.top_k:
            break

    limitations: list[str] = []
    if not approved:
        limitations.append(
            "No fresh, verified, source-backed numeric evidence matched the exact requested scope."
        )
    return RetrievalResult(
        status="evidence_found" if approved else "insufficient_evidence",
        evidence=tuple(approved),
        as_of=today,
        limitations=tuple(limitations),
    )
