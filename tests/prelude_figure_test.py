"""The metric-slot figure rider (#0120 Cause 3 / grammar Move 3, first
slice). Technical: strong slots and the final note land chord tones, weak
slots admit only isolated stepwise passing/neighbour tones (R015 by
construction), and interval MAGNITUDE is respected -- a mined third travels
two scale steps where a step travels one, on heads the classic rider renders
IDENTICALLY (the collapse, exhibited and falsified in one pair). Negative
technical (reject fixtures): a non-grid grain, a 1-note figure, a truncated
classic, and a slot figure on a dialogue leg all throw. Musical: the voiced
full prelude carries BOTH eighth and sixteenth lead rhythms, the drive leg
accelerating at its midpoint; the all-classic map (the old one-rhythm
surface) is the rejected fixture."""

from fractions import Fraction

import pytest

from figuration.fortspinnung.engine import load_register
from figuration.fortspinnung.figure import ride_figure
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.prelude import step_spans
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure, figure_span, ride_slots
from figuration.fortspinnung.textures import LegTexture

_REG = load_register("low")
_C_TRIAD = frozenset({0, 4, 7})
_SLOT16 = StepFigure(slots=True)


def _head(*ivs: int) -> HeadGesture:
    return HeadGesture(name="fixture", notes=len(ivs) + 1, intervals_raw=ivs,
                       rhythm=(Fraction(1, 16),) * (len(ivs) + 1))


def check_magnitude_is_respected_where_the_classic_rider_collapses() -> None:
    """A third (raw 20) and a step (raw 10) render IDENTICALLY under the
    classic rider (both >= leap_threshold -> +2 rungs) but differ under the
    slot rider: the step becomes a neighbour tone, the third a real skip."""
    third, step = _head(20, -10), _head(10, -10)
    classic = [ride_figure(h, _C_TRIAD, 67, _REG)[0] for h in (third, step)]
    assert classic[0] == classic[1] == [67, 76, 67], f"collapse changed: {classic}"
    slot = [ride_slots(h, key_pc=0, mode="major", pcs=_C_TRIAD, anchor=67,
                       reg=_REG, fig=_SLOT16)[0] for h in (third, step)]
    assert slot[0] == [67, 72, 67] and slot[1] == [67, 69, 67], f"magnitude lost: {slot}"


def check_strong_slots_land_chord_tones_and_ncts_are_stepwise() -> None:
    """A rising stepwise head: strong slots (even indices) and the final note
    are chord tones; the one admitted non-chord tone (77, F5) is reached by
    step and left by step onto a chord tone -- R015 by construction."""
    mids, durs = ride_slots(_head(10, 10, 10, 10), key_pc=0, mode="major",
                            pcs=_C_TRIAD, anchor=67, reg=_REG, fig=_SLOT16)
    assert mids == [67, 72, 76, 77, 79], f"slot walk drifted: {mids}"
    assert all(mids[k] % 12 in _C_TRIAD for k in (0, 2, 4))
    assert durs == [Fraction(1, 16)] * 5


def check_grain_and_truncation_set_the_span() -> None:
    """An augmented 4-note figure spans 1/2 whole note in eighths; the
    classic full 7-note head spans 7/16 in sixteenths."""
    seven = _head(10, 10, 10, 10, 10, 10)
    still = StepFigure(grain=Fraction(1, 8), notes=4, slots=True)
    assert figure_span(still, seven) == Fraction(1, 2)
    assert figure_span(CLASSIC, seven) == Fraction(7, 16)
    mids, durs = ride_slots(seven, key_pc=0, mode="major", pcs=_C_TRIAD,
                            anchor=67, reg=_REG, fig=still)
    assert len(mids) == 4 and durs == [Fraction(1, 8)] * 4


def check_arpeggio_family_sweeps_its_own_chord() -> None:
    """The 846 straight-up family (moves 20,20,20) sweeps rising chord tones
    that FOLLOW the harmony -- adjacent cells differ with the chord (the
    stuck-turn 'nonsense' the head's own arc produced is the rejected
    behaviour: re-seated identically, cells barely changed)."""
    arp = StepFigure(grain=Fraction(1, 8), notes=4, slots=True, moves=(20, 20, 20))
    am = ride_slots(_head(0), key_pc=9, mode="minor", pcs=frozenset({9, 0, 4}),
                    anchor=67, reg=_REG, fig=arp)[0]
    dm = ride_slots(_head(0), key_pc=9, mode="minor", pcs=frozenset({2, 5, 9}),
                    anchor=67, reg=_REG, fig=arp)[0]
    assert am == sorted(am) and dm == sorted(dm), f"the 846 family must rise: {am} {dm}"
    assert all(m % 12 in {9, 0, 4} for m in am) and all(m % 12 in {2, 5, 9} for m in dm)
    assert am != dm, "adjacent cells must differ with the harmony"


def check_illegal_figures_throw() -> None:
    """Reject fixtures: an off-grid grain, a 1-note figure, a truncated or
    slowed CLASSIC, a contour pattern off the slot rider or mis-sized, and a
    slot figure on a dialogue leg."""
    with pytest.raises(AssertionError, match="grain"):
        StepFigure(grain=Fraction(1, 4), slots=True)
    with pytest.raises(AssertionError, match="at least 2 notes"):
        StepFigure(notes=1, slots=True)
    with pytest.raises(AssertionError, match="classic rider"):
        StepFigure(grain=Fraction(1, 8))
    with pytest.raises(AssertionError, match="contour-family"):
        StepFigure(moves=(20, 20))
    with pytest.raises(AssertionError, match="contour-family"):
        StepFigure(notes=4, slots=True, moves=(20, 20))
    with pytest.raises(AssertionError, match="static-texture only"):
        LegTexture(intensity="held", chords_per_lead=4,
                   figure=StepFigure(grain=Fraction(1, 8), notes=4, slots=True))


def check_sections_carry_different_rhythms_and_the_drive_accelerates() -> None:
    """#0120 Cause 3, falsified: the shipped map plays the stillness leg in
    EIGHTHS and accelerates the drive leg to sixteenths at its midpoint; the
    all-classic map (the old surface) is one rhythm everywhere."""
    events, plan, head, end = compose_full_prelude(home=Key(0, "major"), notes=5, repeats=2)
    spans = step_spans(plan, head)
    assert end == sum(spans, Fraction(0)) + Fraction(1, 2), "spans must tile the piece"
    grains = [ps.figure.grain for ps in plan]
    assert Fraction(1, 8) in grains and Fraction(1, 16) in grains
    drive = [i for i, ps in enumerate(plan) if ps.lead_high is None
             and ps.intensity == "broken"]
    assert plan[drive[0]].figure.grain == Fraction(1, 8), "the drive must start slower"
    assert plan[drive[-1]].figure == CLASSIC, "the drive must accelerate to 16ths"
    onset = sum(spans[:drive[0]], Fraction(0))
    lead_durs = {e.duration for e in events if e.voice == 0 and e.onset >= onset
                 and e.onset < onset + spans[drive[0]]}
    assert lead_durs == {Fraction(1, 8)}, f"early drive lead must stride in 8ths: {lead_durs}"
    classic_map = (LegTexture(intensity="held", chords_per_lead=4),
                   LegTexture(intensity="held"),
                   LegTexture(intensity="sparse", chords_per_lead=3),
                   LegTexture(intensity="broken"),
                   LegTexture(intensity="held", solo_tail=1))
    _, uplan, _, _ = compose_full_prelude(home=Key(0, "major"), notes=5, repeats=2,
                                          textures=classic_map)
    assert {ps.figure.grain for ps in uplan} == {Fraction(1, 16)}, (
        "the rejected one-rhythm fixture should be classic everywhere"
    )