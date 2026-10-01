"""planner.phrase_breath_assert: the phrase breath's GESTURE asserted on the finished door after fill 2 (the BR design's
S6, S7.2), on tests/breath_door_fixture.py's hand-built doors (fill 1's runner, a hand-written principal).

Passing doors: a plain breath with the runner above and below, a full and a thinning comma with the runner above (the
lower principal holding) and below (the upper principal carrying 2 -> 7 -> 1), a held family landing on its own
strike, the runner's residual landing at P, and a span of exactly one felt beat (its attack-free release counts).

MUST REJECT, each one note away from a passing door: the joint landing (a part silent at the landing, its landing
note broken before the release, a moving part not attacking at the landing, a thinning comma's bass not attacking at
the arrival, a held family's new strike after its own, a suspension leaning across the landing, a note sounding in the
release); a lower landing off the root and a full comma's upper landing off the tonic; a landing that re-strikes its
part's previous pitch and a comma hold that re-strikes it; an upper landing not reached by step; an approach over
which neither part moves; a runner approach note of a felt beat and a moving upper principal's step note of one; a
carried principal's on-beat note on the runner's pitch class or in a metric-class pair with it; the residual across a
window boundary, under a held family and under the shadow. The dissonance's equality fixtures: an off-triad note
dissonant over two half-beat segments (a felt beat summed) must reject; the bass on the chord's root under an upper
fourth held a felt beat must pass.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_breath import BREATH_CARRIER_PRINCIPAL, BREATH_MODE_LANDS_AT_P
from common.constants_figuration import FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PARALLEL, FIGURE_FAMILY_SUSPENSION
from planner.phrase_breath_assert import assert_breathed
from tests import breath_door_fixture as dx
from tests import breath_runner_fixture as fx
from tests.breath_door_fixture import (
    BAR1_HIGH,
    BAR1_LOW,
    COMMA_HIGH,
    COMMA_LOW,
    EIGHTH,
    HALF,
    LAND,
    ONE,
    PLAIN_HIGH,
    PLAIN_LOW,
    QUARTER,
    SIXTEENTH,
    THIN_HIGH,
    THIN_LOW,
    THREE_HALVES,
    WHOLE,
    n,
)

# The joint landing's refusal, the members', the re-strike's and step's, the release's.
JOINT, MEMBER, RESTRIKE, RELEASE = "every part sounds there", "the lower part on the root", "never re-strikes", (
    "sound in the release")


def _plain_above(principal: dict, runner: dict | None = None, family: str | None = None) -> None:
    s = dx.scene(kind=dx.PLAIN, lead=dx.SOPRANO, family=family)
    dx.check(s, dx.door(s, principal, runner))


def _plain_below(principal: dict, runner: dict | None = None) -> None:
    s = dx.scene(kind=dx.PLAIN, lead=dx.BASS)
    dx.check(s, dx.door(s, principal, runner))


def _bar2(*notes: tuple) -> dict:
    """A plain breath's bar-2 principal window (the whole bar), after PLAIN_LOW's bar 1."""
    return {(1, 0): BAR1_LOW, (2, 0): tuple(n(*x) for x in notes)}


def _runner_above(*midis: int) -> dict:
    """The plain breath's upper runner window: quavers from P, then its E5 landing."""
    return {(2, 0): tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate(midis)) + (n(THREE_HALVES, LAND, 76),)}


# ---- passing doors -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("kind, lead, principal", [
    (dx.PLAIN, dx.SOPRANO, PLAIN_LOW), (dx.PLAIN, dx.BASS, PLAIN_HIGH), (dx.COMMA, dx.SOPRANO, COMMA_LOW),
    (dx.COMMA, dx.BASS, COMMA_HIGH), (dx.THINNING, dx.SOPRANO, THIN_LOW), (dx.THINNING, dx.BASS, THIN_HIGH)],
    ids=["plain_above", "plain_below", "comma_above", "comma_below", "thinning_above", "thinning_below"])
def check_a_breath_that_lands_jointly_passes(kind: str, lead: int, principal: dict) -> None:
    s = dx.scene(kind=kind, lead=lead)
    dx.check(s, dx.door(s, principal))


def check_no_breath_is_no_assert() -> None:
    assert_breathed(door={}, breaths=(), figurations=[], harmonic_grid=fx.GRIDS[dx.PLAIN], scoring=fx.SCORING,
                    metre=fx.METRE)


def check_a_held_family_lands_on_its_own_strike() -> None:
    """The held support strikes C3 at W's start and holds it to the release: its landing is its own strike."""
    _plain_above(_bar2((ONE, Fraction(7, 8), 48)), family=FIGURE_FAMILY_GESTURE)


def check_a_span_of_exactly_one_felt_beat_counts() -> None:
    """Landing at 7/4, released at 31/16: the attack stream stops exactly one felt beat (equality: it counts)."""
    s = dx.scene(kind=dx.PLAIN, lead=dx.SOPRANO, span=QUARTER)
    dx.check(s, dx.door(s, _bar2((ONE, Fraction(3, 4), 43), (Fraction(7, 4), Fraction(3, 16), 48))))


# ---- the residual: the runner lands at P -------------------------------------------------------------------------

_RESIDUAL_RUNNER = (n(ONE, EIGHTH, 76), n(Fraction(9, 8), EIGHTH, 77), n(Fraction(5, 4), EIGHTH, 79),
                    n(Fraction(11, 8), EIGHTH, 77), n(THREE_HALVES, Fraction(7, 16), 76))
_RESIDUAL_LOW = _bar2((ONE, HALF, 43), (THREE_HALVES, EIGHTH, 45), (Fraction(13, 8), EIGHTH, 47),
                      (Fraction(7, 4), Fraction(3, 16), 48))


def check_the_residual_runner_lands_at_p_and_the_principal_carries() -> None:
    s = dx.scene(kind=dx.PLAIN, lead=dx.SOPRANO, span=QUARTER)
    dx.check(s, dx.door(s, _RESIDUAL_LOW, {(2, 0): _RESIDUAL_RUNNER}))


@pytest.mark.parametrize("family", [FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PARALLEL])
def check_the_residual_under_a_principal_that_cannot_carry_is_refused(family: str) -> None:
    s = dx.scene(kind=dx.PLAIN, lead=dx.SOPRANO, span=QUARTER, family=family)
    low = _bar2((ONE, Fraction(15, 16), 48)) if family == FIGURE_FAMILY_GESTURE else _RESIDUAL_LOW
    with pytest.raises(AssertionError, match="under a principal that can carry"):
        dx.check(s, dx.door(s, low, {(2, 0): _RESIDUAL_RUNNER}))


def check_the_residual_across_a_window_boundary_is_refused() -> None:
    """P (3/2) lies in the window before W (7/4): a runner note struck at P cannot be W's landing."""
    s = dx.scene(kind=dx.SPLIT, lead=dx.SOPRANO)
    low = {(1, 0): (n(Fraction(0), WHOLE, 48),), (2, 0): (n(ONE, HALF, 43), n(THREE_HALVES, QUARTER, 45)),
           (2, 1): (n(Fraction(7, 4), Fraction(3, 16), 48),)}
    runner = {(2, 0): _RESIDUAL_RUNNER[:4] + (n(THREE_HALVES, Fraction(7, 16), 76),), (2, 1): None}
    with pytest.raises(AssertionError, match="lands at P only inside W"):
        dx.check(s, dx.door(s, low, runner))


# ---- the joint landing --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("notes, match", [
    (((ONE, HALF, 43), (Fraction(13, 8), QUARTER, 48)), JOINT),                       # silent at the landing
    (((ONE, HALF, 43), (THREE_HALVES, QUARTER, 48)), JOINT),                          # broken before the release
    (((ONE, QUARTER, 43), (Fraction(5, 4), Fraction(5, 8), 48)), JOINT),              # not attacked at the landing
    (((ONE, HALF, 43), (THREE_HALVES, LAND, 48), (Fraction(15, 8), EIGHTH, 50)), RELEASE),  # a note in the release
    (((ONE, HALF, 43), (THREE_HALVES, LAND, 40)), MEMBER),                            # a lower landing off the root
    (((ONE, HALF, 48), (THREE_HALVES, LAND, 48)), RESTRIKE),                          # the landing re-strikes
], ids=["silent", "broken", "late_attack", "release", "off_root", "restrike"])
def check_a_lower_principal_that_does_not_land_jointly_is_refused(notes: tuple, match: str) -> None:
    _plain_above(PLAIN_LOW)
    with pytest.raises(AssertionError, match=match):
        _plain_above(_bar2(*notes))


def check_a_thinning_commas_bass_lands_at_the_arrival() -> None:
    """Must reject a thinning comma's bass that reaches the tonic root only at the landing, not at the arrival."""
    s = dx.scene(kind=dx.THINNING, lead=dx.SOPRANO)
    late = {**THIN_LOW, (2, 1): (n(Fraction(5, 4), QUARTER, 52), n(THREE_HALVES, LAND, 48))}
    with pytest.raises(AssertionError, match=JOINT):
        dx.check(s, dx.door(s, late))


@pytest.mark.parametrize("family, notes, match", [
    (FIGURE_FAMILY_GESTURE, ((ONE, HALF, 48), (THREE_HALVES, LAND, 48)), RESTRIKE),       # a new strike after its own
    (FIGURE_FAMILY_SUSPENSION, ((ONE, Fraction(5, 8), 50), (Fraction(13, 8), QUARTER, 48)), JOINT),  # leaning across t
], ids=["held_restrike", "suspension_across_t"])
def check_a_held_family_that_strikes_again_or_leans_across_the_landing_is_refused(family: str, notes: tuple,
                                                                                   match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        _plain_above(_bar2(*notes), family=family)


def check_a_full_commas_upper_landing_off_the_tonic_is_refused() -> None:
    s = dx.scene(kind=dx.COMMA, lead=dx.SOPRANO)
    with pytest.raises(AssertionError, match="the upper on the tonic at a full comma"):
        dx.check(s, dx.door(s, COMMA_LOW, {(2, 1): (n(THREE_HALVES, LAND, 76),)}))


def check_a_comma_hold_that_re_strikes_its_previous_pitch_is_refused() -> None:
    """The bass ends bar 1 on G2 and strikes G2 again at P: the hold continues it (critique 2 music m1)."""
    s = dx.scene(kind=dx.COMMA, lead=dx.SOPRANO)
    with pytest.raises(AssertionError, match="re-strikes its part's previous"):
        dx.check(s, dx.door(s, {**COMMA_LOW, (1, 0): (n(Fraction(0), WHOLE, 43),)}))


def check_an_upper_landing_not_reached_by_step_is_refused() -> None:
    _plain_above(PLAIN_LOW, _runner_above(76, 77, 79, 77))
    with pytest.raises(AssertionError, match="steps into it"):
        _plain_above(PLAIN_LOW, _runner_above(76, 77, 79, 81))


# ---- motion over P ------------------------------------------------------------------------------------------------

def check_an_approach_over_which_neither_part_moves_is_refused() -> None:
    with pytest.raises(AssertionError, match="one part at least moves"):
        _plain_above(PLAIN_LOW, {(2, 0): (n(ONE, HALF, 77), n(THREE_HALVES, LAND, 76))})


def check_a_runner_approach_note_of_a_felt_beat_is_refused() -> None:
    """The runner slows to crotchets E5 F5 (each a felt beat: held notes, not motion slowing) over G2 D3, consonant."""
    with pytest.raises(AssertionError, match="or more over the approach"):
        _plain_above(_bar2((ONE, QUARTER, 43), (Fraction(5, 4), QUARTER, 50), (THREE_HALVES, LAND, 48)), {(2, 0): (
            n(ONE, QUARTER, 76), n(Fraction(5, 4), QUARTER, 77), n(THREE_HALVES, LAND, 76))})


def check_a_moving_upper_principals_step_note_of_a_felt_beat_is_refused() -> None:
    with pytest.raises(AssertionError, match="or more over the approach"):
        _plain_below({(1, 0): BAR1_HIGH, (2, 0): (n(ONE, QUARTER, 79), n(Fraction(5, 4), QUARTER, 77),
                                                  n(THREE_HALVES, LAND, 76))})


# ---- the attributed dissonance (equality fixtures) ----------------------------------------------------------------

def check_an_off_triad_note_dissonant_over_two_half_beat_segments_is_refused() -> None:
    """B2 from 5/4 for a felt beat under E5 then F5 (a fourth, then a tritone): dissonant half a felt beat twice, a
    felt beat summed, off I's triad, unprepared."""
    low = _bar2((ONE, QUARTER, 43), (Fraction(5, 4), QUARTER, 47), (THREE_HALVES, LAND, 48))
    _plain_above(low, _runner_above(76, 77, 79, 77))   # under G5 F5 a third and a fifth: consonant, it passes
    with pytest.raises(AssertionError, match="off their window's triad"):
        _plain_above(low, _runner_above(76, 77, 76, 77))


def check_the_bass_on_the_root_under_an_upper_fourth_held_a_felt_beat_passes() -> None:
    """C2 from 5/4 for a felt beat under F5 F5: dissonant a felt beat, but on the chord's root -- the dissonance is the
    upper note's (each a quaver), never the bass's."""
    _plain_above(_bar2((ONE, QUARTER, 43), (Fraction(5, 4), QUARTER, 36), (THREE_HALVES, LAND, 48)),
                 _runner_above(76, 77, 77, 77))


def check_a_prepared_dissonance_passes() -> None:
    """B2 tied over P from bar 1 under E5 F5: dissonant a felt beat, off the triad, but PREPARED (the part's own
    previous note on its pitch, ending at its onset: a suspension's preparation)."""
    _plain_above({(1, 0): (n(Fraction(0), Fraction(3, 4), 41), n(Fraction(3, 4), QUARTER, 47)), (2, 0): (
        n(ONE, QUARTER, 47), n(Fraction(5, 4), QUARTER, 43), n(THREE_HALVES, LAND, 48))})


def check_a_note_consonant_at_its_onset_is_not_its_own_dissonance() -> None:
    """A2 from P under E5 (a fifth) then G5 G5 (a seventh) then F5: dissonant a felt beat summed, off the triad and
    unprepared, but consonant at its onset -- the dissonance is the runner's arriving against it."""
    _plain_above(_bar2((ONE, HALF, 45), (THREE_HALVES, LAND, 48)), _runner_above(76, 79, 79, 77))


# ---- the carried principal (critique 2 music MAJOR 1) -------------------------------------------------------------

def _carried(*midis: int) -> dict:
    """An upper principal carrying the approach rhythm (quavers from P) over the lower runner C3 D3 E3 D3, then E5."""
    return {(1, 0): BAR1_HIGH, (2, 0): tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate(midis)) + (
        n(THREE_HALVES, LAND, 76),)}


def check_a_carried_principals_on_beat_note_is_a_chord_tone_off_the_runners_pitch_class() -> None:
    """E5 F5 G5 F5 over C3 D3 E3 D3 passes; must reject E5 on the third beat over the runner's E3 (its pitch class),
    and G5 A5 B5 F5, whose beat-3 B5 over E3 makes parallel fifths with G5 over C3 a beat before (the metric class)."""
    _plain_below(_carried(76, 77, 79, 77))
    with pytest.raises(AssertionError, match="is on its pitch class"):
        _plain_below(_carried(76, 77, 76, 77))
    with pytest.raises(AssertionError, match="in a metric-class pair with it"):
        _plain_below(_carried(79, 81, 83, 77))


def check_the_residuals_carrying_principal_is_not_judged_as_carried() -> None:
    """The lower runner lands on C3 at P (the residual) and the upper principal carries the approach rhythm over P,
    C5 on the beat over the runner's held C3: the on-beat chord-tone rule binds a principal that carries FOR a moving
    runner (critique 2 music MAJOR 1), never the residual's carrier."""
    s = dx.scene(kind=dx.PLAIN, lead=dx.BASS, span=QUARTER)
    runner = tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate((48, 50, 52, 50))) + (
        n(THREE_HALVES, Fraction(7, 16), 48),)
    high = {(1, 0): BAR1_HIGH, (2, 0): (n(ONE, HALF, 79), n(THREE_HALVES, EIGHTH, 72), n(Fraction(13, 8), EIGHTH, 77),
                                        n(Fraction(7, 4), Fraction(3, 16), 76))}
    plan = dx.door(s, high, {(2, 0): runner})
    touch = replace(s.runner_window((2, 0)).breath, runner_mode=BREATH_MODE_LANDS_AT_P, carrier=BREATH_CARRIER_PRINCIPAL)
    plan[s.runner][(2, 0)] = replace(plan[s.runner][(2, 0)], breath=touch)
    dx.check(s, plan)


def check_sixteenths_are_not_the_carried_rhythm() -> None:
    """An upper principal moving in its own semiquavers is not the carried rhythm: its on-beat note may share the
    runner's pitch class (the family's own line, which the breath does not judge)."""
    _plain_below({(1, 0): BAR1_HIGH, (2, 0): tuple(n(ONE + i * SIXTEENTH, SIXTEENTH, m) for i, m in enumerate(
        (79, 77, 79, 77, 76, 77, 79, 77))) + (n(THREE_HALVES, LAND, 76),)})
