"""Safety and scope tests for deterministic outcome evidence retrieval."""
from datetime import date

import pytest

from app.evidence_retrieval import retrieve_verified_outcomes
from core.domain import OutcomeEvidenceRecord
from services.in_memory import InMemoryOutcomeEvidenceRepository


def outcome(
    evidence_id: str,
    *,
    geography_level: str = "state",
    geography_name: str = "Maharashtra",
    provider_id: str | None = None,
    verification_status: str = "verified",
    value: float | None = 61.0,
    cohort_period: str = "2023-24",
) -> OutcomeEvidenceRecord:
    return OutcomeEvidenceRecord(
        evidence_id=evidence_id,
        metric_code="trade_related_employment_rate",
        metric_label="Trade-related employment",
        definition="Share of the defined respondent cohort employed in the trained trade.",
        metric_kind="rate",
        value=value,
        geography_level=geography_level,  # type: ignore[arg-type]
        geography_name=geography_name,
        trade_or_job_role="Electrician",
        provider_id=provider_id,
        state="Maharashtra",
        numerator=61 if value is not None else None,
        denominator=100 if value is not None else None,
        sample_size=100,
        cohort_period=cohort_period,
        observation_period="2024",
        follow_up_period="12 months after completion",
        source_publisher="Test public authority",
        source_url="https://example.gov.in/report",
        source_publication_date=date(2025, 1, 1),
        last_verified_at=date(2026, 12, 1),
        verification_status=verification_status,  # type: ignore[arg-type]
    )


def retrieve(repository, **overrides):
    values = {
        "metric_code": "trade_related_employment_rate",
        "trade_or_job_role": "Electrician",
        "geography_level": "state",
        "geography_name": "Maharashtra",
        "cohort_period": "2023-24",
    }
    values.update(overrides)
    return retrieve_verified_outcomes(repository, **values)


def test_returns_only_exact_verified_scope_in_stable_order() -> None:
    repository = InMemoryOutcomeEvidenceRepository(
        (
            outcome("z"),
            outcome("a"),
            outcome("other-state", geography_name="Gujarat"),
            outcome("other-cohort", cohort_period="2022-23"),
        )
    )

    result = retrieve(repository)

    assert result.status == "evidence_found"
    assert [record.evidence_id for record in result.evidence] == ["a", "z"]


def test_synthetic_stale_review_and_unknown_values_are_excluded() -> None:
    repository = InMemoryOutcomeEvidenceRepository(
        (
            outcome("synthetic", verification_status="synthetic_demo"),
            outcome("stale", verification_status="stale"),
            outcome("review", verification_status="needs_review"),
            outcome("unknown", value=None),
        )
    )

    result = retrieve(repository)

    assert result.status == "insufficient_evidence"
    assert result.evidence == ()
    assert "No broader aggregate or synthetic value was substituted" in result.limitations[0]


def test_provider_query_never_falls_back_to_state_aggregate() -> None:
    repository = InMemoryOutcomeEvidenceRepository(
        (
            outcome("state", provider_id="provider-1"),
            outcome(
                "provider",
                geography_level="provider",
                geography_name="provider-1",
                provider_id="provider-1",
            ),
        )
    )

    result = retrieve(
        repository,
        geography_level="provider",
        geography_name="provider-1",
        provider_id="provider-1",
    )

    assert [record.evidence_id for record in result.evidence] == ["provider"]


def test_provider_filter_rejects_non_provider_geography() -> None:
    repository = InMemoryOutcomeEvidenceRepository()

    with pytest.raises(ValueError, match="provider-level"):
        retrieve(repository, provider_id="provider-1")


def test_top_k_is_bounded_and_rejects_boolean() -> None:
    repository = InMemoryOutcomeEvidenceRepository()

    with pytest.raises(ValueError, match="top_k"):
        retrieve(repository, top_k=11)
    with pytest.raises(ValueError, match="top_k"):
        retrieve(repository, top_k=True)


def test_limitations_disclose_missing_methodology_fields() -> None:
    record = outcome("partial")
    record = OutcomeEvidenceRecord(
        **{
            field: getattr(record, field)
            for field in record.__dataclass_fields__
            if field not in {"denominator", "sample_size", "observation_period", "follow_up_period"}
        }
    )
    repository = InMemoryOutcomeEvidenceRepository((record,))

    result = retrieve(repository)

    assert len(result.evidence) == 1
    assert len(result.limitations) == 4
