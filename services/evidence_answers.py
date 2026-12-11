"""Deterministic, provenance-gated answers over API-shaped outcome evidence.

This module deliberately has no LLM, network, database or Streamlit dependency.
The API remains the authority for value withholding; this layer fails closed again.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal
from urllib.parse import urlsplit

Locale = Literal["en", "mr"]
AnswerStatus = Literal["answered", "insufficient_evidence"]


@dataclass(frozen=True, slots=True)
class EvidenceCitation:
    """A source reference attached to a factual statement."""

    evidence_id: str
    publisher: str
    url: str
    publication_date: date | None
    verified_at: date


@dataclass(frozen=True, slots=True)
class EvidenceAnswer:
    """Deterministic answer envelope consumed by UI/reporting layers."""

    status: AnswerStatus
    locale: Locale
    answer: str
    evidence: tuple[EvidenceCitation, ...]
    limitations: tuple[str, ...]
    follow_up: str | None = None


def _safe_http_url(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    return value


def build_outcome_answer(
    records: list[dict[str, object]],
    *,
    locale: Locale,
) -> EvidenceAnswer:
    """Summarise only API records whose numeric value and provenance are verified.

    No ranking, pooling, extrapolation, translation fallback or metric conversion
    occurs here. The caller supplies records already scoped by the read-only API.
    """
    if locale not in {"en", "mr"}:
        raise ValueError("locale must be 'en' or 'mr'")

    statements: list[str] = []
    citations: list[EvidenceCitation] = []
    limitations: list[str] = []

    for record in records:
        if (
            record.get("value_status") != "verified"
            or record.get("displayable") is not True
            or record.get("source_verified") is not True
            or record.get("verification_status") != "verified"
        ):
            continue

        evidence_id = record.get("evidence_id")
        publisher = record.get("source_publisher")
        source_url = _safe_http_url(record.get("source_url"))
        verified_at = record.get("last_verified_at")
        value = record.get("value")
        label = record.get("metric_label")
        definition = record.get("definition")
        geography = record.get("geography_name")
        geography_level = record.get("geography_level")
        if (
            not isinstance(evidence_id, str)
            or not evidence_id
            or not isinstance(publisher, str)
            or not publisher
            or source_url is None
            or not isinstance(verified_at, date)
            or not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not isinstance(label, str)
            or not isinstance(definition, str)
            or not isinstance(geography, str)
            or not isinstance(geography_level, str)
        ):
            continue

        unit = record.get("unit")
        currency = record.get("currency")
        statistic = record.get("statistic_type")
        rendered_value = f"{value:g}"
        if isinstance(currency, str) and currency:
            rendered_value = f"{currency} {rendered_value}"
        if isinstance(unit, str) and unit:
            rendered_value = f"{rendered_value} {unit}"

        if locale == "en":
            statements.append(
                f"{label}: {rendered_value} ({geography_level}: {geography}). "
                f"Definition: {definition}."
            )
        else:
            statements.append(
                f"{label}: {rendered_value} ({geography_level}: {geography}). "
                f"अर्थ: {definition}."
            )

        publication_date = record.get("source_publication_date")
        citations.append(
            EvidenceCitation(
                evidence_id=evidence_id,
                publisher=publisher,
                url=source_url,
                publication_date=(
                    publication_date if isinstance(publication_date, date) else None
                ),
                verified_at=verified_at,
            )
        )

        cohort = record.get("cohort_period")
        observation = record.get("observation_period")
        follow_up = record.get("follow_up_period")
        denominator = record.get("denominator")
        sample_size = record.get("sample_size")
        if locale == "en":
            details = [
                f"cohort: {cohort}" if cohort else "cohort: not reported",
                f"observation period: {observation}" if observation else "observation period: not reported",
                f"follow-up: {follow_up}" if follow_up else "follow-up: not reported",
                f"denominator: {denominator}" if denominator is not None else "denominator: not reported",
                f"sample size: {sample_size}" if sample_size is not None else "sample size: not reported",
                f"statistic: {statistic}" if statistic else "statistic: not specified",
            ]
            limitations.append("; ".join(details))
        else:
            limitations.append(
                "स्रोत, समूह, निरीक्षण कालावधी, नमुना आणि मोजमापाच्या मर्यादा "
                "मूळ नोंदीत तपासा."
            )

    if not statements:
        message = (
            "No verified, source-complete outcome value is available for this query."
            if locale == "en"
            else "या प्रश्नासाठी पडताळलेला आणि पूर्ण स्रोत असलेला निकाल उपलब्ध नाही."
        )
        return EvidenceAnswer(
            status="insufficient_evidence",
            locale=locale,
            answer=message,
            evidence=(),
            limitations=("Unknown or withheld values are not estimates.",)
            if locale == "en"
            else ("अज्ञात किंवा रोखलेली मूल्ये अंदाज म्हणून दाखवली जात नाहीत.",),
            follow_up=(
                "Try a broader geography or ask a counsellor to verify the source."
                if locale == "en"
                else "व्यापक भौगोलिक क्षेत्र निवडा किंवा समुपदेशकाकडून स्रोत तपासून घ्या."
            ),
        )

    disclaimer = (
        "These observations are not guarantees and must not be compared across "
        "incompatible cohorts, metrics or periods."
        if locale == "en"
        else "हे निरीक्षण हमी नाहीत; विसंगत समूह, मोजमाप किंवा कालावधींची तुलना करू नका."
    )
    return EvidenceAnswer(
        status="answered",
        locale=locale,
        answer="\n".join(statements + [disclaimer]),
        evidence=tuple(citations),
        limitations=tuple(limitations),
    )
