from __future__ import annotations

import pytest

from services.admin_analytics import (
    ConcernCheckIn,
    EngagementRecord,
    build_admin_analytics,
)


def _engagement(count: int = 6) -> list[EngagementRecord]:
    return [
        EngagementRecord(
            session_key=f"synthetic-{index}",
            region="Pune",
            trade="Electrician",
            language="mr",
            completed=index % 2 == 0,
            joint_participation=index % 3 == 0,
            analytics_consent=True,
        )
        for index in range(count)
    ]


def test_aggregates_only_consented_sessions_and_suppresses_small_groups() -> None:
    records = _engagement()
    records.append(
        EngagementRecord("no-consent", "Pune", "Electrician", "mr", True, True, False)
    )
    result = build_admin_analytics(records, minimum_group_size=5)

    assert len(result.engagement) == 3
    assert all(item.sessions == 6 for item in result.engagement)
    assert all(item.sessions >= result.minimum_group_size for item in result.engagement)
    assert all(not hasattr(item, "session_key") for item in result.engagement)


def test_suppresses_small_dimension_and_reports_only_suppression_count() -> None:
    result = build_admin_analytics(_engagement(4), minimum_group_size=5)

    assert result.engagement == ()
    assert result.suppressed_group_count == 3


def test_concern_shift_requires_paired_explicit_self_reports() -> None:
    records = _engagement()
    check_ins = []
    for index in range(6):
        key = f"synthetic-{index}"
        check_ins.extend(
            [
                ConcernCheckIn(key, "safety", "before", 4, True),
                ConcernCheckIn(key, "safety", "after", 2, True),
            ]
        )
    # An unpaired response must not be treated as a change.
    check_ins.append(ConcernCheckIn("synthetic-0", "income", "before", 3, True))
    result = build_admin_analytics(records, check_ins, minimum_group_size=5)

    assert len(result.concerns) == 1
    assert result.concerns[0].category == "safety"
    assert result.concerns[0].responses == 12
    assert result.concern_shifts[0].category == "safety"
    assert result.concern_shifts[0].paired_sessions == 6
    assert result.concern_shifts[0].mean_change == -2.0


def test_rejects_duplicate_sessions_and_duplicate_checkins() -> None:
    records = _engagement()
    with pytest.raises(ValueError, match="duplicate analytics session"):
        build_admin_analytics(records + records)

    check_ins = [
        ConcernCheckIn("synthetic-0", "safety", "before", 3, True),
        ConcernCheckIn("synthetic-0", "safety", "before", 4, True),
    ]
    with pytest.raises(ValueError, match="duplicate self-report"):
        build_admin_analytics(records, check_ins)


@pytest.mark.parametrize(
    "rating",
    [0, 6],
)
def test_rejects_out_of_range_self_report(rating: int) -> None:
    check_ins = [ConcernCheckIn("synthetic-0", "safety", "before", rating, True)]
    with pytest.raises(ValueError, match="between 1 and 5"):
        build_admin_analytics(_engagement(), check_ins)
