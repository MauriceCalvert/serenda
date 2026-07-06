"""The section-10 head gate: two floors ANDed + no re-struck note
(docs/Tier4_Specs/prelude_planner.md). The reject-fixtures are the design's
three failure classes: a bouncer (leaps out and snaps back -- static), a
one-direction sweep (predictable), and a stalling head (re-struck notes).
The singer fixture is the ear-approved #2 pattern (+2+2-2-2 rungs), whose
documented bar-1 measures (distinct 12, turns 6) are pinned exactly --
calibration drift against the section-10 probe trips this file.

The gate is now judged under the RIDER the form renders with (finding #0125):
the CLASSIC checks above still hold, and a parallel SLOT-rider block pins the
same floors under the magnitude rider (gain 2, the shipped leaping form). Under
the slot rider the classic-era stepwise singer is bland (distinct 7 -- rejected)
and the winners carry real leaps; the floors (10/5) carry over unchanged, so the
same three failure classes must still be rejected -- proven falsifiable below."""

from fractions import Fraction

from figuration.fortspinnung.engine_library import load_engine, load_register
from figuration.fortspinnung.head_gate import (
    DISTINCT_FLOOR,
    TURNS_FLOOR,
    good_keys,
    passes_gate,
    walk_metrics,
)
from figuration.fortspinnung.head_space import enumerate_heads
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.slot_figure import StepFigure

_ENGINE = load_engine("descending_fifths")
_REG = load_register("low")
_C = Key(0, "major")
_SLOT2 = StepFigure(slots=True, gain=2)   # the shipped leaping-form head rider
_ALL_KEYS = tuple(Key(pc, mode) for pc, mode in
                  ((4, "minor"), (7, "minor"), (11, "minor"), (2, "minor"),
                   (9, "minor"), (0, "major"), (5, "major")))


def _head(name: str, ivs: tuple[int, ...]) -> HeadGesture:
    return HeadGesture(name=name, notes=len(ivs) + 1, intervals_raw=ivs,
                       rhythm=(Fraction(1, 16),) * (len(ivs) + 1))


def check_singer_pattern_passes_with_documented_measures() -> None:
    """The ear-approved #2 (leap up, up, down, down) must pass in C major with
    the section-10 documented bar-1 measures: distinct 12, turns 6."""
    m = walk_metrics(head=_head("singer2", (10, 10, -10, -10)), key=_C,
                     engine=_ENGINE, reg=_REG)
    assert m.distinct == 12 and m.direction_changes == 6 and not m.immediate_repeat, (
        f"the singer's calibration drifted from the section-10 probe: {m}"
    )
    assert passes_gate(m)


def check_bouncer_fails_the_distinct_floor() -> None:
    """The static bouncer (out-and-snap-back) paints the documented 5 distinct
    pitches -- under the floor of {DISTINCT_FLOOR}; the gate must drop it."""
    m = walk_metrics(head=_head("bouncer", (10, -10, 10, -10)), key=_C,
                     engine=_ENGINE, reg=_REG)
    assert m.distinct == 5 < DISTINCT_FLOOR, f"bouncer measured {m}"
    assert not passes_gate(m)


def check_sweep_is_rejected_by_saturation() -> None:
    """The predictable one-direction sweep is a musically-dead fixture (E004):
    over the wheel it stalls at the ladder ceiling -- a re-struck note -- so the
    gate drops it on the immediate-repeat clause. (With this coarse figure model
    the turns floor never binds ALONE -- the per-chord re-seat always
    manufactures turns; the turns clause is exercised directly below.)"""
    m = walk_metrics(head=_head("sweep", (10, 10, 10, 10)), key=_C,
                     engine=_ENGINE, reg=_REG)
    assert m.immediate_repeat and not passes_gate(m), f"the sweep must be rejected, got {m}"


def check_turns_floor_is_live_in_the_gate() -> None:
    """The gate ANDs the turns floor: a wide, non-repeating line with too few
    turning points is rejected even though it clears the distinct floor. Tested
    on the predicate directly -- no single head isolates the turns floor with
    the current coarse rider (section 10's magnitude-collapse), but a finer
    figure model would bind it, so the AND-logic must enforce it now.
    Falsifiable: dropping the turns clause from passes_gate trips the first
    assertion."""
    from figuration.fortspinnung.head_gate import WalkMetrics
    assert not passes_gate(WalkMetrics(distinct=12, direction_changes=TURNS_FLOOR - 1,
                                       immediate_repeat=False, top=80))
    assert passes_gate(WalkMetrics(distinct=DISTINCT_FLOOR, direction_changes=TURNS_FLOOR,
                                   immediate_repeat=False, top=80))


def check_unison_head_fails_immediate_repeat() -> None:
    """A head with a stay move re-strikes a note; the third clause drops it
    even when both floors clear."""
    m = walk_metrics(head=_head("staller", (10, 0, -10, 10)), key=_C,
                     engine=_ENGINE, reg=_REG)
    assert m.immediate_repeat and not passes_gate(m)


def check_keys_are_per_head() -> None:
    """Section 10's verdict: a head carries the keys it sings in. The gated
    space must contain a head that passes in SOME keys and fails in others
    (a strict subset) -- all-or-nothing gating would smuggle robustness back."""
    partial = 0
    for head in enumerate_heads(notes=5):
        n = len(good_keys(head=head, keys=_ALL_KEYS, engine=_ENGINE, reg=_REG))
        if 0 < n < len(_ALL_KEYS):
            partial += 1
    assert partial > 0, "no generated head is key-selective -- the gate is key-blind"


# --- the SLOT rider (finding #0125): the same floors, judged the way the
# --- shipped leaping form renders. Each fixture is measured under _SLOT2.

def check_slot_leaping_singer_passes_with_documented_measures() -> None:
    """A leaping Kopfmotiv -- up a 5th, down a 3rd, up a 5th, down a 3rd (raw
    20,-10,20,-10 at gain 2) -- passes under the magnitude rider with pinned
    C-major measures (distinct 10, turns 11, no re-strike). Calibration drift
    against the slot probe trips this."""
    m = walk_metrics(head=_head("slot_singer", (20, -10, 20, -10)), key=_C,
                     engine=_ENGINE, reg=_REG, fig=_SLOT2)
    assert m.distinct == 10 and m.direction_changes == 11 and not m.immediate_repeat, (
        f"the leaping singer's slot calibration drifted: {m}"
    )
    assert passes_gate(m)


def check_slot_classic_singer_is_bland_under_the_magnitude_rider() -> None:
    """The point of #0125: the classic-era stepwise singer (+2+2-2-2 rungs) is
    BLAND under the magnitude rider -- it paints only 7 distinct pitches (under
    the floor of 10), so the slot gate rejects it. Judged classic it passed;
    judged the way it will now SOUND it does not."""
    m = walk_metrics(head=_head("classic_singer", (10, 10, -10, -10)), key=_C,
                     engine=_ENGINE, reg=_REG, fig=_SLOT2)
    assert m.distinct == 7 < DISTINCT_FLOOR and not passes_gate(m), (
        f"the classic singer must be bland under the slot rider, got {m}"
    )


def check_slot_narrow_head_fails_only_the_distinct_floor() -> None:
    """FALSIFIABLE (distinct floor under the slot rider): a restless but NARROW
    head (raw -30,5,-10,5) turns plenty (11) and never re-strikes, yet paints
    only 8 distinct pitches -- rejected on the distinct floor alone. Dropping the
    distinct clause from passes_gate would admit it."""
    m = walk_metrics(head=_head("slot_narrow", (-30, 5, -10, 5)), key=_C,
                     engine=_ENGINE, reg=_REG, fig=_SLOT2)
    assert m.distinct == 8 < DISTINCT_FLOOR, f"narrow head measured {m}"
    assert m.direction_changes >= TURNS_FLOOR and not m.immediate_repeat, (
        f"the narrow head must fail on distinct ALONE (turns/repeat clear): {m}"
    )
    assert not passes_gate(m)


def check_slot_sweep_fails_only_immediate_repeat() -> None:
    """FALSIFIABLE (re-strike clause under the slot rider): a saturating sweep
    (raw 10,10,10,10) is wide enough (distinct 11) and turns enough (5), but
    re-strikes a note at the ladder ceiling -- rejected on the immediate-repeat
    clause alone. Dropping that clause would admit it."""
    m = walk_metrics(head=_head("slot_sweep", (10, 10, 10, 10)), key=_C,
                     engine=_ENGINE, reg=_REG, fig=_SLOT2)
    assert m.distinct >= DISTINCT_FLOOR and m.direction_changes >= TURNS_FLOOR, (
        f"the sweep must clear both floors and fail on repeat alone: {m}"
    )
    assert m.immediate_repeat and not passes_gate(m)


def check_slot_keys_are_per_head() -> None:
    """The per-head verdict holds under the slot rider too: the LEAPING space
    contains heads that sing in some keys and not others (a strict subset)."""
    partial = 0
    for head in enumerate_heads(notes=5, leaps=True):
        n = len(good_keys(head=head, keys=_ALL_KEYS, engine=_ENGINE, reg=_REG, fig=_SLOT2))
        if 0 < n < len(_ALL_KEYS):
            partial += 1
            break
    assert partial > 0, "no leaping head is key-selective under the slot rider"
