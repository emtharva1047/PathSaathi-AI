from datetime import date

import pytest

from services.evidence_answers import build_outcome_answer


def verified_record(**overrides: object) -> dict[str, object]:
    record: dict[str, object] = {
        "evidence_id": "ev-1",
        "metric_label": "Trade-related employment",
        "definition": "Share of surveyed graduates in trade-related work.",
        "value_status": "verified",
        "displayable": True,
        "source_verified": True,
        "verification_status": "verified",
        "value": 42.5,
        "unit": "%",
        "currency": None,
        "statistic_type": "unknown",
        "geography_level": "state",
        "geography_name": "Maharashtra",
        "source_publisher": "Example public authority",
        "source_url": "https://example.gov.in/report",
        "source_publication_date": date(2025, 1, 1),
        "last_verified_at": date(2026, 12, 1),
        "cohort_period": "2023 graduates",
        "observation_period": "Jan-Dec 2024",
        "follow_up_period": "12 months",
        "denominator": 200,
        "sample_size": 200,
    }
    record.update(overrides)
    return record


def test_verified_value_keeps_source_scope_and_citation() -> None:
    answer = build_outcome_answer([verified_record()], locale="en")

    assert answer.status == "answered"
    assert "42.5 %" in answer.answer
    assert "state: Maharashtra" in answer.answer
    assert "cohort: 2023 graduates" in answer.limitations[0]
    assert "denominator: 200" in answer.limitations[0]
    assert answer.evidence[0].evidence_id == "ev-1"
    assert answer.evidence[0].url == "https://example.gov.in/report"


@pytest.mark.parametrize(
    "changes",
    [
        {"value_status": "withheld"},
        {"displayable": False},
        {"source_verified": False},
        {"verification_status": "synthetic_demo"},
        {"source_url": "javascript:alert(1)"},
        {"source_publisher": None},
        {"last_verified_at": None},
    ],
)
def test_unverified_or_incomplete_evidence_never_supports_a_value(
    changes: dict[str, object],
) -> None:
    answer = build_outcome_answer([verified_record(**changes)], locale="en")

    assert answer.status == "insufficient_evidence"
    assert answer.evidence == ()
    assert "42.5" not in answer.answer


def test_empty_evidence_returns_explicit_unknown_in_marathi() -> None:
    answer = build_outcome_answer(
        [verified_record(value_status="unknown", value=None)],
        locale="mr",
    )

    assert answer.status == "insufficient_evidence"
    assert "उपलब्ध नाही" in answer.answer
    assert answer.evidence == ()


def test_no_silent_locale_fallback() -> None:
    with pytest.raises(ValueError, match="locale"):
        build_outcome_answer([], locale="hi")  # type: ignore[arg-type]


def test_boolean_is_not_accepted_as_a_numeric_value() -> None:
    answer = build_outcome_answer([verified_record(value=True)], locale="en")

    assert answer.status == "insufficient_evidence"
