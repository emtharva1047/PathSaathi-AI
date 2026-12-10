"""Exact-scope retrieval for verified outcome evidence.

This module deliberately does not perform semantic search or call an LLM. It
selects only source-verified, numerically displayable observations at the
requested geography/cohort scope and leaves incompatible evidence untouched.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from core.domain import OutcomeEvidenceRecord, GeographyLevel
from services.repositories import OutcomeEvidenceRepository, OutcomeQuery

RetrievalStatus = Literal["evidence_found", "insufficient_evidence"]


@dataclass(frozen=True, slots=True)
class EvidenceRetrievalResult:
    """Deterministic retrieval result with exact source records and caveats."""

    status: RetrievalStatus
    evidence: tuple[OutcomeEvidenceRecord, ...]
    requested_geography_level: GeographyLevel
    requested_geography_name: str
    limitations: tuple[str, ...]


def retrieve_verified_outcomes(
    repository: OutcomeEvidenceRepository,
    *,
    metric_code: str,
    trade_or_job_role: str,
    geography_level: GeographyLevel,
    geography_name: str,
    provider_id: str | None = None,
    cohort_period: str | None = None,
    top_k: int = 5,
) -> EvidenceRetrievalResult:
    """Retrieve verified evidence without broadening any supplied scope.

    A provider request is always provider-geography-only. No state, district or
    national aggregate can be substituted for a provider result. Synthetic,
    stale, review-required and value-unknown records are never returned as
    factual outcome evidence.
    """
    if isinstance(top_k, bool) or not 1 <= top_k <= 10:
        raise ValueError("top_k must be an integer between 1 and 10.")
    for field_name, value in (
        ("metric_code", metric_code),
        ("trade_or_job_role", trade_or_job_role),
        ("geography_name", geography_name),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string.")
    if provider_id is not None and geography_level != "provider":
        raise ValueError("provider_id requires provider-level geography.")

    query = OutcomeQuery(
        metric_code=metric_code.strip(),
        trade_or_job_role=trade_or_job_role.strip(),
        provider_id=provider_id.strip() if provider_id else None,
        geography_level=geography_level,
        geography_name=geography_name.strip(),
        cohort_period=cohort_period.strip() if cohort_period else None,
        verification_status="verified",
        limit=100,
    )
    candidates = repository.list_outcomes(query)
    eligible = tuple(
        record
        for record in candidates
        if record.is_verified_displayable
        and record.geography_level == geography_level
        and record.geography_name.casefold() == geography_name.strip().casefold()
        and (provider_id is None or record.provider_id == provider_id.strip())
        and (cohort_period is None or record.cohort_period == cohort_period.strip())
    )
    selected = eligible[:top_k]
    limitations: list[str] = []
    if not selected:
        limitations.append(
            "No verified, numeric evidence matches the exact requested metric, "
            "trade, geography and cohort. No broader aggregate or synthetic value was substituted."
        )
    else:
        for record in selected:
            if record.denominator is None:
                limitations.append(
                    f"{record.evidence_id}: denominator not reported; do not interpret as a population rate."
                )
            if record.sample_size is None:
                limitations.append(f"{record.evidence_id}: sample size not reported.")
            if record.observation_period is None:
                limitations.append(f"{record.evidence_id}: observation period not reported.")
            if record.follow_up_period is None:
                limitations.append(f"{record.evidence_id}: follow-up period not reported.")
    return EvidenceRetrievalResult(
        status="evidence_found" if selected else "insufficient_evidence",
        evidence=selected,
        requested_geography_level=geography_level,
        requested_geography_name=geography_name.strip(),
        limitations=tuple(limitations),
    )
