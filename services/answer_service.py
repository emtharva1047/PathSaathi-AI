"""Deterministic bilingual answer envelopes over approved retrieved evidence.

This module formats retrieved records; it does not generate, aggregate or infer facts.
Marathi copy is draft text pending fluent human review.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

from services.evidence_retrieval import RetrievalResult

Locale = Literal["en", "mr"]
AnswerStatus = Literal["answered", "insufficient_evidence"]


@dataclass(frozen=True, slots=True)
class EvidenceCitation:
    source_id: str
    publisher: str
    source_url: str
    metric_label: str
    definition: str
    value_label: str
    geography: str
    geography_level: str
    trade_or_job_role: str | None
    cohort_period: str | None
    observation_period: str | None
    follow_up_period: str | None
    numerator: int | None
    denominator: int | None
    sample_size: int | None
    source_publication_date: date | None
    last_verified_at: date


@dataclass(frozen=True, slots=True)
class AnswerEnvelope:
    status: AnswerStatus
    locale: Locale
    answer: str
    evidence: tuple[EvidenceCitation, ...]
    limitations: tuple[str, ...]
    follow_up: str
    translation_review_required: bool


def _value_label(record, locale: Locale) -> str:
    value = record.value
    if value is None:
        return "Unknown" if locale == "en" else "माहिती उपलब्ध नाही"
    if record.metric_kind == "rate":
        return f"{value:g}%"
    if record.metric_kind == "earnings":
        return f"{record.currency} {value:g} / {record.unit} ({record.statistic_type})"
    if record.unit:
        return f"{value:g} {record.unit}"
    return f"{value:g}"


def build_deterministic_answer(
    retrieval: RetrievalResult,
    *,
    locale: Locale = "en",
) -> AnswerEnvelope:
    """Format only the exact evidence IDs returned by the retrieval service."""
    if locale not in {"en", "mr"}:
        raise ValueError("locale must be 'en' or 'mr'.")

    if retrieval.status != "evidence_found" or not retrieval.evidence:
        answer = (
            "There is not enough fresh, verified evidence for this exact scope. "
            "No estimate has been substituted."
            if locale == "en"
            else "या नेमक्या संदर्भासाठी पुरेसा अद्ययावत व पडताळलेला पुरावा उपलब्ध नाही. "
                 "त्याऐवजी कोणताही अंदाज वापरलेला नाही."
        )
        return AnswerEnvelope(
            status="insufficient_evidence",
            locale=locale,
            answer=answer,
            evidence=(),
            limitations=retrieval.limitations,
            follow_up=(
                "Ask a counsellor to help identify an approved source or a broader question."
                if locale == "en"
                else "मान्यताप्राप्त स्रोत किंवा अधिक व्यापक प्रश्नासाठी समुपदेशकाची मदत घ्या."
            ),
            translation_review_required=locale == "mr",
        )

    citations: list[EvidenceCitation] = []
    for item in retrieval.evidence:
        record = item.record
        # Retrieval is the trust boundary; still fail closed if its source metadata is incomplete.
        if (
            not record.is_verified_displayable
            or not record.source_publisher
            or not record.source_url
            or record.last_verified_at is None
        ):
            continue
        citations.append(
            EvidenceCitation(
                source_id=item.source_id,
                publisher=record.source_publisher,
                source_url=record.source_url,
                metric_label=record.metric_label,
                definition=record.definition,
                value_label=_value_label(record, locale),
                geography=record.geography_name,
                geography_level=record.geography_level,
                trade_or_job_role=record.trade_or_job_role,
                cohort_period=record.cohort_period,
                observation_period=record.observation_period,
                follow_up_period=record.follow_up_period,
                numerator=record.numerator,
                denominator=record.denominator,
                sample_size=record.sample_size,
                source_publication_date=record.source_publication_date,
                last_verified_at=record.last_verified_at,
            )
        )

    if not citations:
        return build_deterministic_answer(
            RetrievalResult(
                status="insufficient_evidence",
                evidence=(),
                as_of=retrieval.as_of,
                limitations=retrieval.limitations
                + ("Retrieved records lacked complete displayable provenance.",),
            ),
            locale=locale,
        )

    if locale == "en":
        answer = (
            f"Found {len(citations)} independently sourced observation(s) "
            "matching the requested metric, geography, trade and cohort filters. "
            "Review each source and its definition separately; these observations "
            "have not been combined."
        )
        follow_up = (
            "Discuss the source, denominator and follow-up period with a counsellor "
            "before using this evidence in a family decision."
        )
    else:
        answer = (
            f"विनंती केलेल्या मोजमाप, भौगोलिक क्षेत्र, व्यवसाय आणि गटाशी जुळणारे "
            f"{len(citations)} स्वतंत्र स्रोत-अवलोकन सापडले. प्रत्येक स्रोत व त्याची "
            "व्याख्या स्वतंत्रपणे तपासा; हे आकडे एकत्र केलेले नाहीत."
        )
        follow_up = (
            "कौटुंबिक निर्णयासाठी वापरण्यापूर्वी स्रोत, हर आणि पाठपुरावा कालावधी "
            "समुपदेशकासोबत तपासा."
        )

    caveats = list(retrieval.limitations)
    caveats.append(
        "Evidence is descriptive, not a guarantee of admission, employment, earnings, "
        "job security or safety."
        if locale == "en"
        else "हा पुरावा वर्णनात्मक आहे; प्रवेश, नोकरी, उत्पन्न, नोकरीची सुरक्षितता "
             "किंवा कामाच्या ठिकाणच्या सुरक्षिततेची हमी नाही."
    )
    return AnswerEnvelope(
        status="answered",
        locale=locale,
        answer=answer,
        evidence=tuple(citations),
        limitations=tuple(caveats),
        follow_up=follow_up,
        translation_review_required=locale == "mr",
    )
