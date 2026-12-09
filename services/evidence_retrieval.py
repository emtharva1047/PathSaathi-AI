"""Strict-scope retrieval gate for factual counselling answers.

This layer selects approved evidence only. It does not call an LLM, broaden a
geographic scope, infer missing values, or treat demo records as factual sources.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlsplit

from core.domain import OutcomeEvidenceRecord
from services.repositories import OutcomeEvidenceRepository, OutcomeQuery

RetrievalStatus = Literal["ready", "insufficient_evidence"]
_ALLOWED_LEVELS = {"national", "state", "district", "provider"}
_MAX_CANDIDATES = 100
_MAX_EVIDENCE = 8


@dataclass(frozen=True, slots=True)
class EvidenceScope:
    """Explicit request scope; geography, trade and cohort are never guessed."""

    geography_level: str
    geography_name: str
    trade_or_job_role: str
    provider_id: str | None = None
    cohort_period: str | None = None

    def __post_init__(self) -> None:
        if self.geography_level not in _ALLOWED_LEVELS:
            raise ValueError("Unsupported geography level.")
        for field in ("geography_name", "trade_or_job_role"):
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required for exact-scope retrieval.")
        if self.geography_level == "provider" and not self.provider_id:
            raise ValueError("Provider-level retrieval requires an exact provider_id.")
        if self.geography_level != "provider" and self.provider_id is not None:
            raise ValueError("provider_id is valid only for provider-level retrieval.")
        if self.cohort_period is not None and not self.cohort_period.strip():
            raise ValueError("cohort_period must be omitted or non-empty.")


@dataclass(frozen=True, slots=True)
class RetrievalResult:
    """Bounded retrieval result; empty evidence is an explicit non-answer state."""

    status: RetrievalStatus
    evidence: tuple[OutcomeEvidenceRecord, ...]


def _has_approved_provenance(record: OutcomeEvidenceRecord) -> bool:
    """Require source identity, safe URL and temporal/cohort context before use."""
    if record.verification_status != "verified":
        return False
    if not all(
        (
            record.source_publisher,
            record.source_url,
            record.last_verified_at,
            record.cohort_period,
            record.observation_period,
            record.metric_code,
            record.definition,
            record.geography_name,
            record.trade_or_job_role,
        )
    ):
        return False
    try:
        parsed = urlsplit(record.source_url or "")
        return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
            and parsed.port != 0
        )
    except ValueError:
        return False


def retrieve_approved_evidence(
    repository: OutcomeEvidenceRepository,
    scope: EvidenceScope,
    *,
    limit: int = 5,
) -> RetrievalResult:
    """Return only verified, fully sourced records matching every requested scope.

    The repository query is exact and bounded. A second in-process gate protects
    against adapters that implement only part of the query contract.
    """
    if not 1 <= limit <= _MAX_EVIDENCE:
        raise ValueError(f"limit must be between 1 and {_MAX_EVIDENCE}.")

    query = OutcomeQuery(
        trade_or_job_role=scope.trade_or_job_role,
        provider_id=scope.provider_id,
        geography_level=scope.geography_level,
        geography_name=scope.geography_name,
        cohort_period=scope.cohort_period,
        verification_status="verified",
        limit=_MAX_CANDIDATES,
    )
    candidates = repository.list_outcomes(query)
    selected = [
        record
        for record in candidates
        if _has_approved_provenance(record)
        and record.geography_level == scope.geography_level
        and record.geography_name.casefold() == scope.geography_name.casefold()
        and (record.trade_or_job_role or "").casefold() == scope.trade_or_job_role.casefold()
        and (scope.provider_id is None or record.provider_id == scope.provider_id)
        and (scope.cohort_period is None or record.cohort_period == scope.cohort_period)
    ]
    selected.sort(key=lambda record: record.evidence_id)
    evidence = tuple(selected[:limit])
    return RetrievalResult(
        status="ready" if evidence else "insufficient_evidence",
        evidence=evidence,
    )
