"""Safety and provenance tests for deterministic guidance assembly."""
from datetime import date

from core.domain import CourseRecord, OutcomeEvidenceRecord
from services.evidence_guidance import build_guidance_answer
from services.in_memory import InMemoryCourseRepository, InMemoryOutcomeEvidenceRepository


def outcome(**overrides):
    values = dict(
        evidence_id="ev-1",
        metric_code="placement_rate",
        metric_label="Placement rate",
        definition="Share of completed learners placed under the source definition.",
        metric_kind="rate",
        value=72.0,
        geography_level="provider",
        geography_name="Provider A",
        trade_or_job_role="Electrician",
        provider_id="provider-a",
        state="Maharashtra",
        district="Pune",
        numerator=72,
        denominator=100,
        sample_size=100,
        cohort_period="2024 cohort",
        observation_period="2025",
        follow_up_period="6 months",
        source_publisher="Official test source",
        source_url="https://example.gov.in/report",
        last_verified_at=date(2026, 1, 1),
        verification_status="verified",
    )
    values.update(overrides)
    return OutcomeEvidenceRecord(**values)


def test_verified_exact_scope_evidence_is_cited_with_denominator_and_cohort():
    answer = build_guidance_answer(
        outcomes=InMemoryOutcomeEvidenceRepository([outcome()]),
        courses=InMemoryCourseRepository(),
        locale="en",
        trade="Electrician",
        provider_id="provider-a",
        state="Maharashtra",
        district="Pune",
        cohort_period="2024 cohort",
        metric_code="placement_rate",
    )
    assert answer.status == "answered"
    assert "72%" in answer.answer
    assert "72/100" in answer.answer
    assert "2024 cohort" in answer.answer
    assert [item.evidence_id for item in answer.citations] == ["ev-1"]


def test_provider_request_never_uses_state_aggregate_fallback():
    aggregate = outcome(
        evidence_id="state-ev",
        geography_level="state",
        geography_name="Maharashtra",
        provider_id="provider-a",
    )
    answer = build_guidance_answer(
        outcomes=InMemoryOutcomeEvidenceRepository([aggregate]),
        courses=InMemoryCourseRepository(),
        locale="en",
        provider_id="provider-a",
        state="Maharashtra",
    )
    assert answer.status == "insufficient_evidence"
    assert answer.citations == ()
    assert "will not estimate" in answer.answer


def test_synthetic_stale_and_unknown_values_are_not_factual_answers():
    records = [
        outcome(evidence_id="synthetic", verification_status="synthetic_demo"),
        outcome(evidence_id="stale", verification_status="stale"),
        outcome(evidence_id="unknown", value=None),
    ]
    answer = build_guidance_answer(
        outcomes=InMemoryOutcomeEvidenceRepository(records),
        courses=InMemoryCourseRepository(),
        locale="mr",
    )
    assert answer.status == "insufficient_evidence"
    assert answer.citations == ()
    assert "अज्ञात" in answer.answer


def test_verified_qualification_is_cited_but_unknown_outcome_is_not_filled():
    course = CourseRecord(
        course_id="q-1",
        title="Assistant Technician",
        trade="Electrical",
        nsqf_level="3",
        source_publisher="NQR",
        source_url="https://nqr.gov.in/qualification",
        last_verified_at=date(2026, 2, 1),
        verification_status="verified",
    )
    answer = build_guidance_answer(
        outcomes=InMemoryOutcomeEvidenceRepository([outcome(value=None)]),
        courses=InMemoryCourseRepository([course]),
        locale="en",
        trade="Electrical",
    )
    assert answer.status == "answered"
    assert "Assistant Technician" in answer.answer
    assert "placement" not in answer.answer.lower()
    assert [item.evidence_id for item in answer.citations] == ["q-1"]


def test_locale_is_explicit_and_invalid_locale_is_rejected():
    import pytest

    with pytest.raises(ValueError, match="locale"):
        build_guidance_answer(
            outcomes=InMemoryOutcomeEvidenceRepository(),
            courses=InMemoryCourseRepository(),
            locale="hi",
        )
