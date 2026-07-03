"""The section-10 head gate: two floors ANDed + no re-struck note
(docs/Tier4_Specs/prelude_planner.md). The reject-fixtures are the design's
three failure classes: a bouncer (leaps out and snaps back -- static), a
one-direction sweep (predictable), and a stalling head (re-struck notes).
The singer fixture is the ear-approved #2 pattern (+2+2-2-2 rungs), whose
documented bar-1 measures (distinct 12, turns 6) are pinned exactly --
calibration drift against the section-10 probe trips this file."""

from fractions import Fraction

from figuration.fortspinnung.engine import load_engine, load_register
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

_ENGINE = load_engine("descending_fifths")
_REG = load_register("low")
_C = Key(0, "major")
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
                                       immediate_repeat=False))
    assert passes_gate(WalkMetrics(distinct=DISTINCT_FLOOR, direction_changes=TURNS_FLOOR,
                                   immediate_repeat=False))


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
