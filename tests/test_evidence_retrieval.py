from __future__ import annotations

from datetime import date

import pytest

from core.domain import OutcomeEvidenceRecord
from services.evidence_retrieval import EvidenceRequest, retrieve_approved_evidence


class StubRepository:
    def __init__(self, records: tuple[OutcomeEvidenceRecord, ...]) -> None:
        self.records = records
        self.query = None

    def list_outcomes(self, query=None):
        self.query = query
        return self.records

    def get_outcome(self, evidence_id: str):
        return next((item for item in self.records if item.evidence_id == evidence_id), None)


def _record(
    evidence_id: str = "ev-1",
    *,
    status: str = "verified",
    geography_level: str = "provider",
    geography_name: str = "Provider A",
    provider_id: str | None = "P-1",
    last_verified_at: date = date(2026, 12, 1),
) -> OutcomeEvidenceRecord:
    return OutcomeEvidenceRecord(
        evidence_id=evidence_id,
        metric_code="placement_rate",
        metric_label="Placement rate",
        definition="Share of course completers placed within the stated follow-up window.",
        metric_kind="rate",
        value=62.5,
        geography_level=geography_level,
        geography_name=geography_name,
        trade_or_job_role="Electrician",
        provider_id=provider_id,
        state="Maharashtra",
        numerator=25,
        denominator=40,
        sample_size=40,
        cohort_period="2024",
        observation_period="2025",
        follow_up_period="6 months",
        source_publisher="Synthetic test publisher",
        source_url="https://example.org/report",
        source_publication_date=date(2025, 1, 1),
        last_verified_at=last_verified_at,
        verification_status=status,
    )


def _request(**overrides) -> EvidenceRequest:
    values = {
        "metric_code": "placement_rate",
        "geography_level": "provider",
        "geography_name": "Provider A",
        "trade_or_job_role": "Electrician",
        "provider_id": "P-1",
        "state": "Maharashtra",
        "cohort_period": "2024",
        "observation_period": "2025",
    }
    values.update(overrides)
    return EvidenceRequest(**values)


def test_returns_only_exact_scope_verified_fresh_records() -> None:
    repository = StubRepository(
        (
            _record(),
            _record("state-aggregate", geography_level="state", geography_name="Maharashtra", provider_id=None),
            _record("other-provider", geography_name="Provider B", provider_id="P-2"),
            _record("synthetic", status="synthetic_demo"),
            _record("stale", last_verified_at=date(2020, 1, 1)),
        )
    )

    result = retrieve_approved_evidence(repository, _request(), as_of=date(2026, 12, 15))

    assert result.status == "evidence_found"
    assert [item.source_id for item in result.evidence] == ["ev-1"]
    assert result.evidence[0].record.value == 62.5
    assert repository.query.provider_id == "P-1"
    assert repository.query.geography_level == "provider"
    assert repository.query.verification_status == "verified"


def test_empty_exact_scope_returns_insufficient_evidence_not_a_fallback() -> None:
    repository = StubRepository(
        (_record("state-only", geography_level="state", geography_name="Maharashtra", provider_id=None),)
    )

    result = retrieve_approved_evidence(repository, _request(), as_of=date(2026, 12, 15))

    assert result.status == "insufficient_evidence"
    assert result.evidence == ()
    assert result.limitations


def test_unknown_values_are_not_retrieved_as_numeric_claims() -> None:
    unknown = _record()
    unknown = OutcomeEvidenceRecord(
        evidence_id="unknown",
        metric_code=unknown.metric_code,
        metric_label=unknown.metric_label,
        definition=unknown.definition,
        metric_kind=unknown.metric_kind,
        value=None,
        geography_level=unknown.geography_level,
        geography_name=unknown.geography_name,
        trade_or_job_role=unknown.trade_or_job_role,
        provider_id=unknown.provider_id,
        state=unknown.state,
        numerator=None,
        denominator=None,
        sample_size=None,
        cohort_period=unknown.cohort_period,
        observation_period=unknown.observation_period,
        follow_up_period=unknown.follow_up_period,
        source_publisher=unknown.source_publisher,
        source_url=unknown.source_url,
        last_verified_at=unknown.last_verified_at,
        verification_status="verified",
    )
    result = retrieve_approved_evidence(
        StubRepository((unknown,)), _request(), as_of=date(2026, 12, 15)
    )

    assert result.status == "insufficient_evidence"


@pytest.mark.parametrize(
    "overrides",
    [
        {"provider_id": "P-1", "geography_level": "state"},
        {"top_k": 0},
        {"top_k": 21},
        {"max_age_days": 0},
    ],
)
def test_rejects_unsafe_or_unbounded_requests(overrides: dict) -> None:
    with pytest.raises(ValueError):
        _request(**overrides)
