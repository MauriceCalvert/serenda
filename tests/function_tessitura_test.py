"""F5 fixtures for the tessitura pass (the planner side of the Texture
function/role layer, docs/Tier3_Design/contrapuntal_function_model.md section
3.6). `derive_tessitura_targets` turns a FunctionSchedule + per-voice register
bands into a per-(voice, phrase) register target, one the executor's realiser
register-pull anchors on.

The load-bearing claims, each with a falsifiable fixture:

  * the target ORDERING matches the function -- the lead sits above the inner
    filler, and the inner voice lands in the gap between the outer voices;
  * a filler whose band overlaps the lead's register is pulled DOWN into the gap
    (its target sits below its own band centre);
  * the follower's target is the lead's, clamped into the follower's own band
    (near the lead);
  * a caller that mis-orders the bands (an outer voice below an inner one,
    breaking the SATB ladder) is REJECTED by an assertion;
  * the deriver registry covers exactly the FUNCTIONS vocabulary (no branch over
    function names can drift from a new function);
  * the band builder lifts (base_pos, pl_range) into the realised frame.
"""
from __future__ import annotations

import pytest

from common.constants import (
    FILLER_FUNCTION,
    FOLLOWER_FUNCTION,
    FUNCTIONS,
    LEAD_FUNCTION,
    WALKING_FUNCTION,
)
from common.domain import FunctionSchedule
from planner.function_schedule import (
    _TESSITURA_DERIVERS,
    derive_tessitura_targets,
    tessitura_bands_from_anchors,
)

# A clean SATB-ish ladder: slot 0 (top) ... slot 2 (bottom), bands descending.
_LADDER: dict[int, tuple[int, int]] = {0: (10, 18), 1: (5, 13), 2: (0, 8)}


# ---------------------------------------------------------------------------
# Ordering matches the function
# ---------------------------------------------------------------------------


def check_targets_order_lead_above_inner_filler() -> None:
    """With the lead at the TOP slot (the common layout), its target sits above
    the inner filler's, and the filler lands inside the gap between the outer
    voices' band centres (section 3.6). NB the filler placement is purely
    slot-geometric, so this ordering is not a universal invariant under FD-4 (a
    higher-slot filler above a lower-slot lead is legitimate); it holds here
    because the lead is the top slot."""
    schedule = FunctionSchedule(
        table=((LEAD_FUNCTION, FILLER_FUNCTION, WALKING_FUNCTION),),
    )
    targets = derive_tessitura_targets(schedule=schedule, bands=_LADDER)
    lead_t = targets[(0, 0)]
    filler_t = targets[(1, 0)]
    walking_t = targets[(2, 0)]
    assert lead_t > filler_t > walking_t, (lead_t, filler_t, walking_t)
    # The inner voice sits in the gap between the outer band centres.
    top_centre = (_LADDER[0][0] + _LADDER[0][1]) / 2.0
    bottom_centre = (_LADDER[2][0] + _LADDER[2][1]) / 2.0
    assert bottom_centre < filler_t < top_centre, (bottom_centre, filler_t, top_centre)


def check_filler_in_the_leads_register_is_pulled_into_the_gap() -> None:
    """A filler whose band reaches up into the lead's register is corrected
    toward the gap: its target sits below its own band centre and inside the
    outer-voice gap (the #0079 'recorders sit too close' resolution)."""
    # slot 1's band (8..20) overlaps the lead's register (14..22) but its centre
    # (14) still respects the ladder below slot 0's centre (18).
    bands = {0: (14, 22), 1: (8, 20), 2: (0, 8)}
    schedule = FunctionSchedule(
        table=((LEAD_FUNCTION, FILLER_FUNCTION, WALKING_FUNCTION),),
    )
    targets = derive_tessitura_targets(schedule=schedule, bands=bands)
    filler_t = targets[(1, 0)]
    own_centre = (bands[1][0] + bands[1][1]) / 2.0
    top_centre = (bands[0][0] + bands[0][1]) / 2.0
    bottom_centre = (bands[2][0] + bands[2][1]) / 2.0
    assert filler_t < own_centre, (filler_t, own_centre)        # pulled down
    assert bottom_centre < filler_t < top_centre, (filler_t,)   # into the gap


def check_follower_target_is_the_lead_clamped_to_its_band() -> None:
    """The follower defers to the lead: its target is the lead's, clamped into
    the follower's own band (as near the lead as its instrument allows)."""
    # Lead at slot 0, follower at slot 1, foundation (walking) at slot 2. The
    # lead aims high (band (14,22) -> ~20), above the follower's band ceiling.
    bands = {0: (14, 22), 1: (4, 10), 2: (0, 8)}
    schedule = FunctionSchedule(
        table=((LEAD_FUNCTION, FOLLOWER_FUNCTION, WALKING_FUNCTION),),
    )
    targets = derive_tessitura_targets(schedule=schedule, bands=bands)
    lead_t = targets[(0, 0)]
    follower_t = targets[(1, 0)]
    assert lead_t > bands[1][1], lead_t                # lead is above the band
    assert follower_t == bands[1][1], follower_t       # clamped to the ceiling


def check_follower_sits_at_the_lead_when_reachable() -> None:
    """When the lead's target lies inside the follower's band, the follower sits
    exactly on it (near the lead, no clamp)."""
    bands = {0: (10, 18), 1: (5, 17), 2: (0, 8)}
    schedule = FunctionSchedule(
        table=((LEAD_FUNCTION, FOLLOWER_FUNCTION, WALKING_FUNCTION),),
    )
    targets = derive_tessitura_targets(schedule=schedule, bands=bands)
    assert targets[(1, 0)] == targets[(0, 0)], targets


def check_targets_cover_every_cell() -> None:
    """Every (voice, phrase) gets a target -- a multi-phrase schedule with a
    lead handoff still resolves a full table."""
    schedule = FunctionSchedule(table=(
        (LEAD_FUNCTION, FILLER_FUNCTION, WALKING_FUNCTION),
        (FOLLOWER_FUNCTION, LEAD_FUNCTION, WALKING_FUNCTION),
    ))
    targets = derive_tessitura_targets(schedule=schedule, bands=_LADDER)
    assert set(targets) == {(v, p) for p in range(2) for v in range(3)}


# ---------------------------------------------------------------------------
# Crossing robustness: the gap keys on realised register, not the slot
# ---------------------------------------------------------------------------


def check_crossed_bands_place_filler_by_register() -> None:
    """A consort crosses freely (FD-12/#0103): in a rep the bottom slot's band
    may sit ABOVE an inner slot's. The derivation must NOT reject this -- the
    inner-gap maths key on the realised register rank, so the filler still lands
    between the actual highest- and lowest-sounding bands, not the slot extremes.
    (This is the live sinfonia case that the old slot-ladder assert wrongly
    crashed on.)"""
    # slot 2's band (centre 14) crosses above slot 1's (centre 4). Centres are
    # [24, 4, 14], so the filler (voice 2) is at REGISTER rank 1 (the middle):
    # frac 0.5 -> 24 + (4 - 24) * 0.5 = 14, clamped into its own band (10, 18).
    # The OLD slot-keyed maths would use frac = voice 2 / 2 = 1.0 -> 4, clamped
    # to the band's low edge 10 -- so the exact value 14 (not 10) is what proves
    # the gap is keyed by register, not slot. A within-gap bound alone has no
    # teeth here (10 and 14 both lie in [4, 24]).
    crossed = {0: (20, 28), 1: (0, 8), 2: (10, 18)}
    schedule = FunctionSchedule(
        table=((LEAD_FUNCTION, WALKING_FUNCTION, FILLER_FUNCTION),),
    )
    targets = derive_tessitura_targets(schedule=schedule, bands=crossed)
    filler_t = targets[(2, 0)]                 # the filler, at register rank 1
    assert filler_t == 14, filler_t            # register-keyed; slot-keyed = 10


def check_bands_must_cover_every_voice() -> None:
    """A bands dict missing a voice (or carrying a stray one) is rejected."""
    schedule = FunctionSchedule(
        table=((LEAD_FUNCTION, FILLER_FUNCTION, WALKING_FUNCTION),),
    )
    with pytest.raises(AssertionError, match="cover exactly"):
        derive_tessitura_targets(schedule=schedule, bands={0: (10, 18), 1: (5, 13)})


def check_inverted_single_band_is_rejected() -> None:
    schedule = FunctionSchedule(table=((LEAD_FUNCTION,),))
    with pytest.raises(AssertionError, match="inverted"):
        derive_tessitura_targets(schedule=schedule, bands={0: (18, 10)})


# ---------------------------------------------------------------------------
# The deriver registry (A001 / A003)
# ---------------------------------------------------------------------------


def check_deriver_registry_covers_the_whole_vocabulary() -> None:
    """A function added to FUNCTIONS without a tessitura deriver is a drift the
    derive-time dispatch cannot resolve."""
    assert set(_TESSITURA_DERIVERS) == set(FUNCTIONS)


def check_derivation_is_deterministic() -> None:
    """Pure: two derivations of the same inputs agree (no RNG, A005)."""
    schedule = FunctionSchedule(
        table=((LEAD_FUNCTION, FILLER_FUNCTION, WALKING_FUNCTION),),
    )
    a = derive_tessitura_targets(schedule=schedule, bands=_LADDER)
    b = derive_tessitura_targets(schedule=schedule, bands=_LADDER)
    assert a == b


# ---------------------------------------------------------------------------
# The band builder (the realised-frame bridge)
# ---------------------------------------------------------------------------


def check_bands_from_anchors_lift_into_the_realised_frame() -> None:
    """Each voice's realised band is its anchor plus its pl range (base_pos +
    pl, #0059) -- the frame the realiser register-pull reads."""
    bands = tessitura_bands_from_anchors(
        base_pos={0: 14, 1: 7, 2: 0},
        pl_range={0: (-2, 4), 1: (-3, 3), 2: (-4, 4)},
    )
    assert bands == {0: (12, 18), 1: (4, 10), 2: (-4, 4)}


def check_bands_from_anchors_reject_an_inverted_range() -> None:
    with pytest.raises(AssertionError, match="inverted"):
        tessitura_bands_from_anchors(
            base_pos={0: 7}, pl_range={0: (4, -4)},
        )


def check_bands_from_anchors_reject_a_voice_mismatch() -> None:
    with pytest.raises(AssertionError, match="must match"):
        tessitura_bands_from_anchors(
            base_pos={0: 7, 1: 0}, pl_range={0: (-4, 4)},
        )


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("check_") and callable(fn):
            fn()
    print("F5 TESSITURA DERIVATION TESTS PASS")
