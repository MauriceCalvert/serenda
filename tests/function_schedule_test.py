"""F1 fixtures for the contrapuntal-function schedule (the Texture function/
role layer, docs/Tier3_Design/contrapuntal_function_model.md §3.2).

Every validator ships a fixture it must reject. The universal invariants
(rectangular, known functions, exactly one lead) are asserted in
FunctionSchedule.__post_init__; the contextual constraints (foundation
present, no global re-deal) are validate_function_schedule's job.
"""

import pytest

from common.constants import FUNCTIONS, LEAD_FUNCTION
from common.domain import FunctionSchedule, LeadSchedule
from planner.function_schedule import (
    default_function_schedule,
    load_function_profiles,
    validate_function_schedule,
)

LEAD = "lead"
FOLLOWER = "follower"
WALKING = "walking"
FILLER = "filler"


# ---------------------------------------------------------------------------
# Data <-> constant agreement (A003)
# ---------------------------------------------------------------------------


def check_functions_yaml_matches_the_normative_vocabulary() -> None:
    """data/texture/functions.yaml keys must equal common.constants.FUNCTIONS
    — the loader asserts it, so a drift between data and constant is caught."""
    profiles = load_function_profiles()
    assert set(profiles) == set(FUNCTIONS), set(profiles)
    # The lead/follower carry thematic material; walking/filler do not (FD-5).
    assert profiles[LEAD]["thematic"] is True
    assert profiles[WALKING]["thematic"] is False


# ---------------------------------------------------------------------------
# Universal invariants (FunctionSchedule.__post_init__)
# ---------------------------------------------------------------------------


def check_well_formed_schedule_accessors() -> None:
    fs = FunctionSchedule(table=(
        (LEAD, FOLLOWER, FILLER),
        (FOLLOWER, LEAD, FILLER),
    ))
    assert fs.phrase_count == 2
    assert fs.voice_count == 3
    assert fs.function_for(voice=2, phrase_index=0) == FILLER
    assert fs.lead_for(phrase_index=1) == 1
    assert fs.lead_order() == (0, 1)


def check_two_leads_in_a_phrase_rejected() -> None:
    """No two-headed texture: a phrase with two 'lead' voices must be rejected
    at construction (the falsifying mutation of exactly-one-lead)."""
    with pytest.raises(AssertionError, match="exactly one"):
        FunctionSchedule(table=((LEAD, LEAD, FILLER),))


def check_headless_phrase_rejected() -> None:
    """No headless texture: a phrase with no 'lead' is rejected."""
    with pytest.raises(AssertionError, match="exactly one"):
        FunctionSchedule(table=((FOLLOWER, FOLLOWER, FILLER),))


def check_unknown_function_rejected() -> None:
    with pytest.raises(AssertionError, match="unknown function"):
        FunctionSchedule(table=((LEAD, "noodle"),))


def check_ragged_table_rejected() -> None:
    with pytest.raises(AssertionError, match="rectangular"):
        FunctionSchedule(table=((LEAD, FOLLOWER), (LEAD,)))


# ---------------------------------------------------------------------------
# Default strategy reproduces the lead layer (byte-identity bridge)
# ---------------------------------------------------------------------------


def check_default_schedule_is_lead_plus_followers() -> None:
    fs = default_function_schedule(voice_count=3, lead_per_phrase=[0, 2])
    assert fs.table == (
        (LEAD, FOLLOWER, FOLLOWER),
        (FOLLOWER, FOLLOWER, LEAD),
    )


def check_default_schedule_lead_order_reproduces_lead_schedule() -> None:
    """The F1 byte-identity bridge: the default schedule's lead projection
    reproduces the old LeadSchedule output exactly. A LeadSchedule order
    replayed over N rotating phrases, fed as lead_per_phrase, round-trips
    through lead_order() — so the function layer subsumes the lead concept
    without the executor reading anything new (inert)."""
    lead = LeadSchedule(strategy="round_robin", order=(0, 1, 2))
    n_phrases = 7
    lead_per_phrase = [lead.lead_for(i) for i in range(n_phrases)]
    fs = default_function_schedule(voice_count=3, lead_per_phrase=lead_per_phrase)
    assert fs.lead_order() == tuple(lead_per_phrase)
    # Every non-lead voice follows (no walking/filler in the default).
    for p in range(n_phrases):
        for v in range(3):
            want = LEAD_FUNCTION if v == lead.lead_for(p) else FOLLOWER
            assert fs.function_for(voice=v, phrase_index=p) == want


# ---------------------------------------------------------------------------
# Contextual constraints (validate_function_schedule)
# ---------------------------------------------------------------------------


def check_foundation_present_passes() -> None:
    """Lowest slot (voice 2) walks/fills every phrase -> legal consort floor."""
    fs = FunctionSchedule(table=(
        (LEAD, FOLLOWER, WALKING),
        (FOLLOWER, LEAD, FILLER),
    ))
    violations = validate_function_schedule(
        fs, lowest_active_slot=2, require_foundation=True,
    )
    assert violations == [], violations


def check_no_foundation_rejected() -> None:
    """The falsifying mutation: the lowest slot is a follower (no walking/
    filler), so the consort has no bass floor -> rejected (#0081/#0079).
    The same table is LEGAL when foundation is not required (the keyboard
    default path), proving the gate is scoped, not universal."""
    fs = FunctionSchedule(table=(
        (LEAD, FOLLOWER, FOLLOWER),
        (FOLLOWER, LEAD, FOLLOWER),
    ))
    rejected = validate_function_schedule(
        fs, lowest_active_slot=2, require_foundation=True,
    )
    assert any("foundation" in v for v in rejected), rejected
    assert validate_function_schedule(
        fs, lowest_active_slot=2, require_foundation=False,
    ) == []


def check_lead_handoff_is_legal() -> None:
    """A coordinated lead handoff (lead leaves voice 0, arrives at voice 1) is
    ONE sanctioned event — not a global re-deal, even though two voices change."""
    fs = FunctionSchedule(table=(
        (LEAD, FOLLOWER, WALKING),
        (FOLLOWER, LEAD, WALKING),
    ))
    assert validate_function_schedule(
        fs, lowest_active_slot=2, require_foundation=True,
    ) == []


def check_global_redeal_rejected() -> None:
    """The falsifying mutation: the lead stays on voice 0 (no handoff), yet
    BOTH inner voices are re-roled across the boundary -> two changes outside a
    handoff is a global re-deal, rejected (FD-7: at most one). With a handoff
    occupying two of three voices the rule can only bite when the lead is
    static, which is exactly this case."""
    fs = FunctionSchedule(table=(
        (LEAD, FOLLOWER, WALKING),
        (LEAD, WALKING, FILLER),   # lead static; voices 1 and 2 both re-roled
    ))
    rejected = validate_function_schedule(
        fs, lowest_active_slot=2, require_foundation=False,
    )
    assert any("global re-deal" in v for v in rejected), rejected


def check_handoff_plus_one_is_legal() -> None:
    """A lead handoff (0->1) PLUS one further voice changing (voice 2 walking
    -> filler) is the staggered budget exactly — legal, not a re-deal (FD-7)."""
    fs = FunctionSchedule(table=(
        (LEAD, FOLLOWER, WALKING),
        (FOLLOWER, LEAD, FILLER),
    ))
    assert validate_function_schedule(
        fs, lowest_active_slot=2, require_foundation=False,
    ) == []
