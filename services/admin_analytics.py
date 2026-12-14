"""Consent-aware aggregate analytics with small-cohort suppression.

This module accepts already-authorised, minimised event records. It never returns
session identifiers or participant-level rows and never infers emotion from text.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from statistics import fmean
from typing import Iterable, Literal

Dimension = Literal["region", "trade", "language"]
Stage = Literal["before", "after"]


@dataclass(frozen=True, slots=True)
class EngagementRecord:
    """Minimal aggregate input; session_key is used only for de-duplication."""

    session_key: str
    region: str | None
    trade: str | None
    language: str
    completed: bool
    joint_participation: bool
    analytics_consent: bool


@dataclass(frozen=True, slots=True)
class ConcernCheckIn:
    """Explicit self-report; this is not a model-derived sentiment label."""

    session_key: str
    category: str
    stage: Stage
    rating: int
    analytics_consent: bool


@dataclass(frozen=True, slots=True)
class EngagementAggregate:
    dimension: Dimension
    value: str
    sessions: int
    completed: int
    joint_sessions: int


@dataclass(frozen=True, slots=True)
class ConcernAggregate:
    category: str
    responses: int


@dataclass(frozen=True, slots=True)
class ConcernShiftAggregate:
    category: str
    paired_sessions: int
    mean_change: float


@dataclass(frozen=True, slots=True)
class AdminAnalytics:
    """Only privacy-safe aggregates; suppressed groups are omitted, not zeroed."""

    minimum_group_size: int
    engagement: tuple[EngagementAggregate, ...]
    concerns: tuple[ConcernAggregate, ...]
    concern_shifts: tuple[ConcernShiftAggregate, ...]
    suppressed_group_count: int


def build_admin_analytics(
    engagement_records: Iterable[EngagementRecord],
    concern_check_ins: Iterable[ConcernCheckIn] = (),
    *,
    minimum_group_size: int = 5,
) -> AdminAnalytics:
    """Build aggregate-only metrics after explicit analytics consent.

    Duplicate session records are rejected rather than counted twice. Concern
    shifts use only sessions with both explicit before/after self-reports for the
    same category. Small groups are omitted to reduce disclosure risk.
    """
    if (
        isinstance(minimum_group_size, bool)
        or not isinstance(minimum_group_size, int)
        or minimum_group_size < 2
    ):
        raise ValueError("minimum_group_size must be an integer of at least 2.")

    records = [record for record in engagement_records if record.analytics_consent]
    session_keys = [record.session_key for record in records]
    if any(not key.strip() for key in session_keys):
        raise ValueError("session_key cannot be empty.")
    if len(session_keys) != len(set(session_keys)):
        raise ValueError("duplicate analytics session records are not allowed.")

    grouped: dict[tuple[str, str], list[EngagementRecord]] = defaultdict(list)
    suppressed = 0
    for record in records:
        for dimension in ("region", "trade", "language"):
            value = getattr(record, dimension)
            if value is None or not value.strip():
                continue
            grouped[(dimension, value.strip())].append(record)

    engagement: list[EngagementAggregate] = []
    for (dimension, value), group in sorted(grouped.items()):
        if len(group) < minimum_group_size:
            suppressed += 1
            continue
        engagement.append(
            EngagementAggregate(
                dimension=dimension,  # type: ignore[arg-type]
                value=value,
                sessions=len(group),
                completed=sum(item.completed for item in group),
                joint_sessions=sum(item.joint_participation for item in group),
            )
        )

    allowed_session_keys = set(session_keys)
    check_ins = [
        item
        for item in concern_check_ins
        if item.analytics_consent and item.session_key in allowed_session_keys
    ]
    for item in check_ins:
        if item.stage not in {"before", "after"}:
            raise ValueError("stage must be before or after.")
        if (
            isinstance(item.rating, bool)
            or not isinstance(item.rating, int)
            or not 1 <= item.rating <= 5
        ):
            raise ValueError("self-reported rating must be an integer between 1 and 5.")
        if not item.category.strip():
            raise ValueError("category cannot be empty.")

    counts = Counter(item.category.strip() for item in check_ins)
    concerns: list[ConcernAggregate] = []
    for category, count in sorted(counts.items()):
        if count < minimum_group_size:
            suppressed += 1
            continue
        concerns.append(ConcernAggregate(category=category, responses=count))

    paired: dict[tuple[str, str], dict[str, int]] = defaultdict(dict)
    for item in check_ins:
        key = (item.session_key, item.category.strip())
        if item.stage in paired[key]:
            raise ValueError("duplicate self-report for the same session, category and stage.")
        paired[key][item.stage] = item.rating

    shifts: list[ConcernShiftAggregate] = []
    by_category: dict[str, list[int]] = defaultdict(list)
    for (_, category), stages in paired.items():
        if "before" in stages and "after" in stages:
            by_category[category].append(stages["after"] - stages["before"])
    for category, changes in sorted(by_category.items()):
        if len(changes) < minimum_group_size:
            suppressed += 1
            continue
        shifts.append(
            ConcernShiftAggregate(
                category=category,
                paired_sessions=len(changes),
                mean_change=round(fmean(changes), 2),
            )
        )

    return AdminAnalytics(
        minimum_group_size=minimum_group_size,
        engagement=tuple(engagement),
        concerns=tuple(concerns),
        concern_shifts=tuple(shifts),
        suppressed_group_count=suppressed,
    )
