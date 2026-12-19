from datetime import date

import pytest

from core.domain import OutcomeEvidenceRecord
from services.answer_service import build_deterministic_answer
from services.evidence_retrieval import RetrievalResult, RetrievedEvidence


def _record(**overrides):
    values = dict(
        evidence_id="ev-1",
        metric_code="placement_rate",
        metric_label="Placement rate",
        definition="Share of course completers placed within six months.",
        metric_kind="rate",
        value=62.5,
        geography_level="provider",
        geography_name="Provider A",
        trade_or_job_role="Electrician",
        provider_id="P-1",
        state="Maharashtra",
        numerator=25,
        denominator=40,
        sample_size=40,
        cohort_period="2024",
        observation_period="2025",
        follow_up_period="6 months",
        source_publisher="Test publisher",
        source_url="https://example.org/source",
        source_publication_date=date(2025, 1, 1),
        last_verified_at=date(2026, 12, 1),
        verification_status="verified",
    )
    values.update(overrides)
    return OutcomeEvidenceRecord(**values)


def _result(record=None, status="evidence_found"):
    selected_record = _record() if record is None else record
    evidence = (RetrievedEvidence(selected_record, "ev-1"),)
    return RetrievalResult(status, evidence, date(2026, 12, 17), ())


def test_english_answer_preserves_source_scope_and_denominator():
    answer = build_deterministic_answer(_result())

    assert answer.status == "answered"
    assert answer.locale == "en"
    assert len(answer.evidence) == 1
    citation = answer.evidence[0]
    assert citation.source_id == "ev-1"
    assert citation.value_label == "62.5%"
    assert citation.geography == "Provider A"
    assert citation.denominator == 40
    assert citation.sample_size == 40
    assert citation.follow_up_period == "6 months"
    assert "not a guarantee" in answer.limitations[-1]


def test_marathi_answer_is_explicitly_marked_for_human_review():
    answer = build_deterministic_answer(_result(), locale="mr")

    assert answer.status == "answered"
    assert answer.translation_review_required is True
    assert answer.evidence[0].source_id == "ev-1"


def test_insufficient_evidence_never_invents_a_value():
    answer = build_deterministic_answer(_result(status="insufficient_evidence"))

    assert answer.status == "insufficient_evidence"
    assert answer.evidence == ()
    assert "not enough" in answer.answer
    assert answer.follow_up


def test_incomplete_provenance_fails_closed():
    record = _record(
        source_publisher=None,
        source_url=None,
        last_verified_at=None,
        verification_status="needs_review",
    )
    answer = build_deterministic_answer(_result(record))

    assert answer.status == "insufficient_evidence"
    assert answer.evidence == ()


def test_unknown_numeric_value_cannot_become_a_claim():
    record = _record(
        value=None,
        numerator=None,
        denominator=None,
        verification_status="needs_review",
        source_publisher=None,
        source_url=None,
        last_verified_at=None,
    )
    answer = build_deterministic_answer(_result(record))

    assert answer.status == "insufficient_evidence"
    assert answer.evidence == ()


def test_rejects_unsupported_locale():
    with pytest.raises(ValueError):
        build_deterministic_answer(_result(), locale="hi")
