"""Tests for exact-scope, provenance-gated evidence retrieval."""
from datetime import date

import pytest

from core.domain import OutcomeEvidenceRecord
from services.evidence_retrieval import EvidenceScope, retrieve_approved_evidence
from services.in_memory import InMemoryOutcomeEvidenceRepository


def record(evidence_id="e-1", **overrides):
    values = {
        "evidence_id": evidence_id,
        "metric_code": "trade_related_employment_rate",
        "metric_label": "Trade-related employment",
        "definition": "Respondents employed in the trained trade divided by respondents.",
        "metric_kind": "rate",
        "value": 62.0,
        "geography_level": "state",
        "geography_name": "Maharashtra",
        "trade_or_job_role": "Electrician",
        "state": "Maharashtra",
        "numerator": 62,
        "denominator": 100,
        "sample_size": 100,
        "cohort_period": "2023",
        "observation_period": "2024",
        "unit": "%",
        "follow_up_period": "12 months",
        "source_publisher": "Example Department",
        "source_url": "https://example.org/report",
        "source_publication_date": date(2025, 1, 1),
        "source_page_or_table": "Table 2",
        "methodology": "Illustrative test fixture.",
        "last_verified_at": date(2025, 2, 1),
        "verification_status": "verified",
    }
    values.update(overrides)
    return OutcomeEvidenceRecord(**values)


def test_retrieval_returns_only_exact_verified_scope_and_is_stable():
    repository = InMemoryOutcomeEvidenceRepository(
        [
            record("z-record"),
            record("a-record"),
            record("other-state", geography_name="Gujarat", state="Gujarat"),
            record("other-trade", trade_or_job_role="Welder"),
            record("synthetic", verification_status="synthetic_demo"),
            record("unverified", verification_status="needs_review"),
            record("missing-source", source_url=None),
        ]
    )
    result = retrieve_approved_evidence(
        repository,
        EvidenceScope("state", "Maharashtra", "Electrician"),
        limit=5,
    )
    assert result.status == "ready"
    assert [item.evidence_id for item in result.evidence] == ["a-record", "z-record"]


def test_provider_scope_never_falls_back_to_state_aggregate():
    repository = InMemoryOutcomeEvidenceRepository(
        [
            record("state-row"),
            record(
                "provider-row",
                geography_level="provider",
                geography_name="Provider 42",
                provider_id="provider-42",
            ),
        ]
    )
    result = retrieve_approved_evidence(
        repository,
        EvidenceScope("provider", "Provider 42", "Electrician", provider_id="provider-42"),
    )
    assert [item.evidence_id for item in result.evidence] == ["provider-row"]


def test_empty_or_incomplete_retrieval_is_explicit_non_answer():
    repository = InMemoryOutcomeEvidenceRepository(
        [record("no-observation-period", observation_period=None)]
    )
    result = retrieve_approved_evidence(
        repository, EvidenceScope("state", "Maharashtra", "Electrician")
    )
    assert result.status == "insufficient_evidence"
    assert result.evidence == ()


def test_invalid_or_broad_provider_scope_is_rejected():
    with pytest.raises(ValueError):
        EvidenceScope("provider", "Provider 42", "Electrician")
    with pytest.raises(ValueError):
        EvidenceScope("state", "Maharashtra", "Electrician", provider_id="provider-42")


def test_retrieval_limit_is_bounded():
    repository = InMemoryOutcomeEvidenceRepository([record()])
    with pytest.raises(ValueError):
        retrieve_approved_evidence(
            repository, EvidenceScope("state", "Maharashtra", "Electrician"), limit=9
        )
