"""planner.phrase_breath_assert_seat: the phrase breath's SEAT-RECOMPUTING must-rejects and the comma's anatomy (the BR
design's S4.2, S5.4, S7.2; critique 2 build m4), through `assert_breathed` on tests/breath_door_fixture.py's hand-built
doors. The seats are recomputed from the figurations (`runner_windows`, `entry_opening`, `window_support_seat`),
never read off `BreathTouch` -- the replaced runner windows here carry none.

MUST REJECT: a runner landing off its window's planned-seat anchor (an octave below it); a lower runner's comma hold
off its planned seat; a runner approach opening off its window's opening rule (the upper runner on its root, the
foundation on its third); a parallel shadow landing outside its own seat (two octaves below it; its locked sixth is
off the root, so the landing rule refuses it); at a comma, a lower part that does not hold the dominant root over P,
an upper part sounding the held root over P (doubling it), one whose last note is not the leading tone, one leaping an
octave or more inside its approach where its cell never does (BR.1b; a plain breath's upper runner too), a leading
tone reached by a tritone or a repeat (the runner's and the carrying principal's), a last vertical an
octave against the hold and a D013 parallel into the landing (each refused, by the step into the landing and the
landing's member), a thinning comma whose resolution is not a semitone and whose continuation sounds the held tonic
root.
"""
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from tests import breath_door_fixture as dx
from tests.breath_door_fixture import (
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
    THIN_LOW,
    THREE_HALVES,
    WHOLE,
    n,
)

FIVE_QUARTERS = Fraction(5, 4)
ANCHOR, HOLD, OPENING, SHADOW = "planned-seat anchor", "not the dominant root at its window's planned seat", (
    "off its window's opening rule"), "its own seat"
HELD_ROOT, REACHED, RISES, TONIC_ROOT = "never on the held dominant root", "is reached from", "rises a semitone", (
    "sounds the held tonic root")
LEAP = "leaps an octave or more inside its approach"


def _comma_above(principal: dict, runner: dict | None = None) -> None:
    s = dx.scene(kind=dx.COMMA, lead=dx.SOPRANO)
    dx.check(s, dx.door(s, principal, runner))


def _approach(*midis: int) -> dict:
    """The full comma's upper runner window V: quavers from P (the landing window keeps fill 1's C5)."""
    return {(2, 0): tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate(midis))}


# ---- the planned seats ---------------------------------------------------------------------------------------------

def check_a_runner_landing_off_its_planned_seat_anchor_is_refused() -> None:
    """The lower runner C3 D3 E3 D3 lands on C3, its seat's root anchor; C2 is the root an octave from the seat."""
    s = dx.scene(kind=dx.PLAIN, lead=dx.BASS)
    approach = tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate((48, 50, 52, 50)))
    dx.check(s, dx.door(s, PLAIN_HIGH, {(2, 0): approach + (n(THREE_HALVES, LAND, 48),)}))
    with pytest.raises(AssertionError, match=ANCHOR):
        dx.check(s, dx.door(s, PLAIN_HIGH, {(2, 0): approach + (n(THREE_HALVES, LAND, 36),)}))


def check_a_lower_runners_comma_hold_off_its_planned_seat_is_refused() -> None:
    """The lower runner holds G2, the dominant's root at its window's seat; G1 is refused."""
    s = dx.scene(kind=dx.COMMA, lead=dx.BASS)
    with pytest.raises(AssertionError, match=HOLD):
        dx.check(s, dx.door(s, COMMA_HIGH, {(2, 0): (n(ONE, HALF, 31),)}))


@pytest.mark.parametrize("lead, principal, approach", [
    (dx.SOPRANO, PLAIN_LOW, (72, 77, 79, 77)),    # the upper runner opens on its third (or a voice-led fifth), not C5
    (dx.BASS, PLAIN_HIGH, (52, 50, 52, 50)),      # the foundation opens on its root, not E3
], ids=["upper_on_root", "foundation_on_third"])
def check_an_approach_opening_off_its_windows_rule_is_refused(lead: int, principal: dict, approach: tuple) -> None:
    s = dx.scene(kind=dx.PLAIN, lead=lead)
    landing = 76 if lead == dx.SOPRANO else 48
    notes = tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate(approach)) + (n(THREE_HALVES, LAND, landing),)
    with pytest.raises(AssertionError, match=OPENING):
        dx.check(s, dx.door(s, principal, {(2, 0): notes}))


def check_a_shadow_lands_on_its_own_seat() -> None:
    """The parallel shadow under the upper runner lands on the root of its window's planned support seat; must reject
    it two octaves below (outside the octaves its breath reads may take) and on its locked sixth (G under the runner's
    E5: off the root, refused by the landing's member)."""
    s = dx.laned(dx.scene(kind=dx.PLAIN, lead=dx.SOPRANO, family=FIGURE_FAMILY_PARALLEL))
    root = dx.own_root(s)

    def bass(landing: int) -> dict:
        return {(1, 0): (n(Fraction(0), WHOLE, 41),), (2, 0): (n(ONE, HALF, 43), n(THREE_HALVES, LAND, landing))}
    dx.check(s, dx.door(s, bass(root)))
    with pytest.raises(AssertionError, match=SHADOW):
        dx.check(s, dx.door(s, bass(root - 24)))
    with pytest.raises(AssertionError, match="the lower part on the root"):
        dx.check(s, dx.door(s, bass(67)))


# ---- the comma's anatomy -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("hold", [
    (n(ONE, QUARTER, 43), n(FIVE_QUARTERS, QUARTER, 47)),   # G2 struck, then B2: the hold broken over P
    (n(ONE, HALF, 50),),                                    # D3 held: not the dominant root
], ids=["broken", "off_root"])
def check_a_commas_lower_part_that_does_not_hold_the_dominant_root_is_refused(hold: tuple) -> None:
    with pytest.raises(AssertionError, match="HOLDS the dominant root"):
        _comma_above({**COMMA_LOW, (2, 0): hold})


@pytest.mark.parametrize("approach, match", [
    ((71, 67, 74, 71), HELD_ROOT),       # the held root G4 over P: the comma's upper part doubles the hold
    ((71, 72, 74, 74), HELD_ROOT),       # no leading tone last (D5 -> C5 still steps into the landing)
    ((71, 72, 77, 71), REACHED),         # F5 -> B4: the leading tone by a tritone
    ((71, 72, 83, 71), REACHED),         # B5 -> B4: by an octave
    ((86, 72, 74, 71), LEAP),            # D6 -> C5: a ninth inside the approach (two seats, prelude_drawn_7 b10)
    ((71, 72, 71, 71), REACHED),         # B4 B4: by a repeat
    ((71, 72, 74, 67), "steps into it"),  # G4 last: an octave against the hold, and no step into C5
], ids=["held_root", "no_leading_tone", "tritone", "octave", "leap_inside", "repeat", "last_on_root"])
def check_a_comma_upper_runner_off_its_anatomy_is_refused(approach: tuple, match: str) -> None:
    _comma_above(COMMA_LOW, _approach(71, 72, 74, 71))
    with pytest.raises(AssertionError, match=match):
        _comma_above(COMMA_LOW, _approach(*approach))


def check_a_plain_upper_runner_leaping_an_octave_its_cell_never_writes_is_refused() -> None:
    """Must-reject (BR.1b): the upper runner's plain approach E5 F5 G5 F5 -> E5 passes; E5 F6 G5 F5 -> E5 leaps a
    ninth inside it, which its stepwise cell (1, 1, -1) never writes."""
    s = dx.scene(kind=dx.PLAIN, lead=dx.SOPRANO)

    def runner(*midis: int) -> dict:
        return {(2, 0): tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate(midis)) + (
            n(THREE_HALVES, LAND, 76),)}
    dx.check(s, dx.door(s, PLAIN_LOW, runner(76, 77, 79, 77)))
    with pytest.raises(AssertionError, match=LEAP):
        dx.check(s, dx.door(s, PLAIN_LOW, runner(76, 89, 79, 77)))


def check_a_d013_parallel_into_the_comma_landing_is_refused() -> None:
    """D5 over the held G2, then G5 over C3 (parallel fifths into the landing): the upper part lands on the tonic."""
    with pytest.raises(AssertionError, match="the upper on the tonic at a full comma"):
        _comma_above(COMMA_LOW, {**_approach(71, 72, 76, 74), (2, 1): (n(THREE_HALVES, LAND, 79),)})


def check_a_carrying_principals_leading_tone_by_a_tritone_is_refused() -> None:
    """Over the lower runner's held G2 the upper principal carries E5 D5 C5 B4 -> C5; F5 -> B4 is refused."""
    s = dx.scene(kind=dx.COMMA, lead=dx.BASS)
    dx.check(s, dx.door(s, COMMA_HIGH))
    tritone = {**COMMA_HIGH, (2, 0): tuple(n(ONE + i * EIGHTH, EIGHTH, m) for i, m in enumerate((76, 74, 77, 71)))}
    with pytest.raises(AssertionError, match=REACHED):
        dx.check(s, dx.door(s, tritone))


def check_a_thinning_commas_resolution_and_continuation() -> None:
    """The upper runner D5 B4 | C5 D5 -> E5 resolves the leading tone a semitone at the arrival and never returns to
    the held tonic root after it; must reject E5 at the arrival, and C5 D5 C5 F5 -> E5."""
    s = dx.scene(kind=dx.THINNING, lead=dx.SOPRANO)
    with pytest.raises(AssertionError, match=RISES):
        dx.check(s, dx.door(s, THIN_LOW, {(2, 1): (n(FIVE_QUARTERS, EIGHTH, 76), n(Fraction(11, 8), EIGHTH, 74),
                                                   n(THREE_HALVES, LAND, 76))}))
    sixteenths = tuple(n(FIVE_QUARTERS + i * SIXTEENTH, SIXTEENTH, m) for i, m in enumerate((72, 74, 72, 77)))
    with pytest.raises(AssertionError, match=TONIC_ROOT):
        dx.check(s, dx.door(s, THIN_LOW, {(2, 1): sixteenths + (n(THREE_HALVES, LAND, 76),)}))
