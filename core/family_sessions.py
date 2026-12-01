"""Typed, privacy-minimised inputs for persistent family counselling sessions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ParticipantRole = Literal["learner", "parent"]
ResponseRole = Literal["learner", "parent", "shared"]
ConsentPurpose = Literal["session_persistence", "counsellor_contact", "optional_analytics"]
ConsentDecision = Literal["granted", "declined", "withdrawn"]
ResponseStatus = Literal["answered", "empty", "skipped"]


@dataclass(frozen=True)
class FamilyParticipantInput:
    role: ParticipantRole
    locale: Literal["en", "mr"] = "en"


@dataclass(frozen=True)
class FamilyConsentInput:
    role: ParticipantRole
    purpose: ConsentPurpose
    decision: ConsentDecision
    policy_version: str


@dataclass(frozen=True)
class FamilyResponseInput:
    role: ResponseRole
    prompt_id: str
    category: str
    status: ResponseStatus
    selected_values: tuple[str, ...] = ()
    revision_count: int = 0
