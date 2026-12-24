"""Tests for the persistent family-session Streamlit consent boundary."""
import pytest

from app.family_session_persistence import can_create_persistent_session


@pytest.mark.parametrize(
    ("learner", "parent", "expected"),
    [
        (True, True, True),
        (True, False, False),
        (False, True, False),
        (False, False, False),
    ],
)
def test_session_creation_requires_both_independent_consents(
    learner: bool, parent: bool, expected: bool
) -> None:
    assert can_create_persistent_session(learner, parent) is expected


@pytest.mark.parametrize(
    ("learner", "parent"),
    [(1, True), (True, 1), ("yes", True), (True, None)],
)
def test_session_creation_does_not_treat_truthy_values_as_consent(
    learner: object, parent: object
) -> None:
    assert can_create_persistent_session(learner, parent) is False
