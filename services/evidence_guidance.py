"""Deterministic, provenance-first guidance assembled from approved repositories.

This module intentionally has no LLM, network, session, or persistence side effects.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from core.domain import CourseRecord, OutcomeEvidenceRecord
from services.repositories import CourseQuery, CourseRepository, OutcomeQuery, OutcomeEvidenceRepository

Locale = Literal["en", "mr"]
AnswerStatus = Literal["answered", "insufficient_evidence"]


@dataclass(frozen=True, slots=True)
class EvidenceCitation:
    """A source reference actually used to assemble an answer."""

    evidence_id: str
    publisher: str
    source_url: str
    verified_on: str
    geography: str
    cohort: str | None
    observation_period: str | None
    metric_definition: str | None


@dataclass(frozen=True, slots=True)
class GuidanceAnswer:
    """Stable answer envelope; evidence and limitations are explicit."""

    status: AnswerStatus
    locale: Locale
    answer: str
    citations: tuple[EvidenceCitation, ...]
    limitations: tuple[str, ...]
    follow_up: str


def _citation(record: OutcomeEvidenceRecord | CourseRecord) -> EvidenceCitation | None:
    if (
        record.verification_status != "verified"
        or not record.source_publisher
        or not record.source_url
        or record.last_verified_at is None
    ):
        return None
    if isinstance(record, OutcomeEvidenceRecord):
        return EvidenceCitation(
            evidence_id=record.evidence_id,
            publisher=record.source_publisher,
            source_url=record.source_url,
            verified_on=record.last_verified_at.isoformat(),
            geography=f"{record.geography_level}: {record.geography_name}",
            cohort=record.cohort_period,
            observation_period=record.observation_period,
            metric_definition=record.definition,
        )
    return EvidenceCitation(
        evidence_id=record.course_id,
        publisher=record.source_publisher,
        source_url=record.source_url,
        verified_on=record.last_verified_at.isoformat(),
        geography="qualification catalogue",
        cohort=None,
        observation_period=None,
        metric_definition=None,
    )


def build_guidance_answer(
    *,
    outcomes: OutcomeEvidenceRepository,
    courses: CourseRepository,
    locale: Locale,
    trade: str | None = None,
    state: str | None = None,
    district: str | None = None,
    provider_id: str | None = None,
    cohort_period: str | None = None,
    metric_code: str | None = None,
) -> GuidanceAnswer:
    """Build a deterministic answer from exact-scope, verified source records.

    Provider requests are constrained to provider geography. No aggregate fallback,
    synthetic fixture, stale record, unknown value, or unsupported estimate is used.
    """
    if locale not in ("en", "mr"):
        raise ValueError("locale must be 'en' or 'mr'.")

    outcome_query = OutcomeQuery(
        metric_code=metric_code,
        trade_or_job_role=trade,
        provider_id=provider_id,
        state=state,
        district=district,
        geography_level="provider" if provider_id else None,
        cohort_period=cohort_period,
        verification_status="verified",
        limit=20,
    )
    outcome_records = outcomes.list_outcomes(outcome_query)
    verified_outcomes = tuple(
        record for record in outcome_records if record.is_verified_displayable
    )

    course_records = courses.list_courses(
        CourseQuery(state=state, district=district, trade=trade, provider_id=provider_id, limit=20)
    )
    verified_courses = tuple(record for record in course_records if record.has_verified_source)

    citations = tuple(
        citation
        for record in (*verified_outcomes, *verified_courses)
        if (citation := _citation(record)) is not None
    )
    if not citations:
        answer = (
            "No compatible, verified source evidence is available for the selected filters. "
            "Missing values remain unknown; this prototype will not estimate placement, "
            "earnings, fees, safety or job security."
            if locale == "en"
            else "निवडलेल्या अटींसाठी सुसंगत आणि पडताळलेला स्रोत उपलब्ध नाही. "
            "माहिती नसल्यास ती अज्ञातच राहते; हा नमुना प्लेसमेंट, उत्पन्न, शुल्क, "
            "सुरक्षितता किंवा नोकरीची हमी यांचा अंदाज लावत नाही."
        )
        return GuidanceAnswer(
            status="insufficient_evidence",
            locale=locale,
            answer=answer,
            citations=(),
            limitations=("No compatible verified evidence was retrieved.",),
            follow_up=(
                "Try a broader geography or ask a qualified counsellor to verify current local options."
                if locale == "en"
                else "भौगोलिक अट व्यापक करून पहा किंवा समुपदेशकाकडून स्थानिक पर्याय पडताळा."
            ),
        )

    lines: list[str] = []
    for record in verified_outcomes:
        value = f"{record.value:g}"
        unit = record.unit or ("%" if record.metric_kind == "rate" else "")
        if record.metric_kind == "earnings":
            value = f"{record.currency} {value} {unit}".strip()
        else:
            value = f"{value}{unit}"
        denominator = (
            f"; numerator/denominator {record.numerator}/{record.denominator}"
            if record.numerator is not None and record.denominator is not None
            else ""
        )
        sample = f"; sample n={record.sample_size}" if record.sample_size else ""
        cohort = f"; cohort {record.cohort_period}" if record.cohort_period else ""
        follow_up = f"; follow-up {record.follow_up_period}" if record.follow_up_period else ""
        lines.append(
            f"{record.metric_label}: {value} — {record.definition}"
            f"{denominator}{sample}{cohort}{follow_up}."
        )
    for record in verified_courses:
        level = f" (NSQF {record.nsqf_level})" if record.nsqf_level is not None else ""
        lines.append(f"Qualification: {record.title}{level}; trade: {record.trade}.")

    limitations = (
        "Historical cohort evidence is not an individual prediction or guarantee.",
        "Evidence is limited to the exact geography, provider and cohort returned; no aggregate fallback was applied.",
        "Marathi wording is draft pending fluent human review." if locale == "mr" else
        "English wording is a plain-language summary; consult the cited source for full methodology.",
    )
    prefix = (
        "उपलब्ध पडताळलेल्या स्रोतांमधील माहिती: "
        if locale == "mr"
        else "Information from the retrieved verified sources: "
    )
    return GuidanceAnswer(
        status="answered",
        locale=locale,
        answer=prefix + " ".join(lines),
        citations=citations,
        limitations=limitations,
        follow_up=(
            "मूळ स्रोत आणि गटाची माहिती तपासा; वैयक्तिक निर्णयासाठी समुपदेशकाशी चर्चा करा."
            if locale == "mr"
            else "Review the original sources and cohort details; discuss individual decisions with a counsellor."
        ),
    )
