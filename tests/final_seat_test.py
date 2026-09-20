"""Falsifiable tests for where a retrieved Bach final may be SEATED (#0481).

A retrieved gesture moves by WHOLE OCTAVES only, so it can be narrower than the compass and still
have no legal placement -- every octave position overshoots one end or the other. `invention
G/1002` closed on G6 against an F6 ceiling and carried 12 `range` errors (E010, not fit for
audition) because the renderer's ceiling safety was blocked: dropping an octave would have pushed
the gesture's bass under the keyboard's bottom F.

The arithmetic is checked on the fixtures it must REJECT (a line too wide; a line that fits but
whose window falls between two octaves; two lines each fine alone but with no SHARED shift). The
guarantee is then checked end to end over the real vocabulary: whatever the draw returns, seated
by the real renderer, sounds inside the compass the CHECKER gates on.
"""

from fractions import Fraction

import pytest

from cadence import cadence_retrieval as cr
from cadence.cadence_gesture_render import render_retrieved
from cadence.final_seat import (
    is_seatable, line_seat_shifts, nearest_seat, shared_seat_shifts,
)
from common import voice_layout
from common.domain import CadenceSpec
from driver_scoring import keyboard_scoring
from theory.harmony import parse_key

_SIXTEENTH: Fraction = Fraction(1, 16)
_KEYS: tuple[str, ...] = ("C", "G", "D", "F", "Bb", "Am", "Dm", "Em", "Gm")


def _line(*pitches: int) -> tuple:
    """A retrieved line: (onset, duration, midi) per note. Only the pitches matter here."""
    return tuple((Fraction(i, 4), Fraction(1, 4), p) for i, p in enumerate(pitches))


# --------------------------------------------------------------------------- #
# The arithmetic, on the fixtures it must reject
# --------------------------------------------------------------------------- #
def check_a_line_inside_its_compass_keeps_the_zero_shift() -> None:
    assert 0 in line_seat_shifts(line=_line(60, 64, 67), delta_pc=0, compass=(48, 72))


def check_a_line_wider_than_its_compass_has_no_seat() -> None:
    """FALSIFIABLE: a gesture that cannot fit at all is refused rather than placed somewhere."""
    assert line_seat_shifts(line=_line(40, 100), delta_pc=0, compass=(48, 72)) == ()


def check_a_line_narrower_than_its_compass_can_still_have_no_seat() -> None:
    """FALSIFIABLE, and the case the module exists for: the line spans 3 semitones inside a
    compass 8 wide, so it "fits" -- but the window of legal shifts is only 5 semitones long and
    falls between two multiples of 12, so NO whole-octave placement works."""
    compass: tuple[int, int] = (61, 69)
    line: tuple = _line(72, 75)
    assert (line[-1][2] - line[0][2]) < (compass[1] - compass[0]), "fixture is not narrower"
    assert line_seat_shifts(line=line, delta_pc=0, compass=compass) == ()


def check_the_key_delta_decides_whether_a_line_fits() -> None:
    """The same gesture is seatable in one key and not in another -- which is why the seat is
    filtered at the DRAW, where the piece's tonic is known, and not in the vocabulary."""
    line: tuple = _line(72, 75)
    fits: list[int] = [d for d in range(12)
                       if line_seat_shifts(line=line, delta_pc=d, compass=(61, 69))]
    assert fits and len(fits) < 12, fits


def check_two_lines_each_seatable_can_have_no_shared_seat() -> None:
    """FALSIFIABLE, and the invention G/1002 shape: each line alone has a legal placement, but the
    frame moves as ONE body and the two sets do not meet."""
    upper, lower = _line(79, 91), _line(38, 50)
    compasses = ((77, 93), (36, 52))
    assert line_seat_shifts(line=upper, delta_pc=0, compass=compasses[0])
    assert line_seat_shifts(line=lower, delta_pc=0, compass=compasses[1])
    assert shared_seat_shifts(lines=(upper, lower), delta_pc=0, compasses=compasses) == (0,)
    # ... now move one compass so that only a non-zero shift would serve it:
    apart = ((65, 81), (36, 52))
    assert shared_seat_shifts(lines=(upper, lower), delta_pc=0, compasses=apart) == ()
    assert not is_seatable(lines=(upper, lower), delta_pc=0, compasses=apart, shared=True)
    # independently seated (an N-voice draw), each line still has somewhere to go
    assert is_seatable(lines=(upper, lower), delta_pc=0, compasses=apart, shared=False)


def check_a_mismatched_compass_count_is_refused() -> None:
    """FALSIFIABLE: one compass per line, or the zip would silently judge a subset."""
    with pytest.raises(AssertionError, match="one compass per line"):
        shared_seat_shifts(lines=(_line(60), _line(48)), delta_pc=0, compasses=((48, 72),))


# --------------------------------------------------------------------------- #
# The clamp
# --------------------------------------------------------------------------- #
def check_a_legal_ideal_is_returned_unchanged() -> None:
    """The property that keeps this change from perturbing pieces that already close cleanly: the
    clamp only moves a shift that is out of compass."""
    assert nearest_seat(ideal=12, shifts=(-12, 0, 12, 24)) == 12


def check_an_illegal_ideal_is_pulled_to_the_nearest_legal_seat() -> None:
    assert nearest_seat(ideal=5, shifts=(-12, 0, 24)) == 0
    assert nearest_seat(ideal=20, shifts=(-12, 0, 24)) == 24


def check_a_tie_takes_the_lower_seat() -> None:
    """A close sits under its body rather than over it."""
    assert nearest_seat(ideal=6, shifts=(0, 12)) == 0


def check_clamping_with_no_legal_seat_is_refused() -> None:
    """FALSIFIABLE: the renderer never squeezes a gesture that has no seat -- the DRAW is what
    guarantees one exists, so reaching here with none is a bug, not a case to absorb (L030)."""
    with pytest.raises(AssertionError, match="REJECTED at the draw"):
        nearest_seat(ideal=0, shifts=())


# --------------------------------------------------------------------------- #
# End to end over the real vocabulary and the real renderer
# --------------------------------------------------------------------------- #
def _spec(*, final, key: str) -> CadenceSpec:
    return CadenceSpec(bar=final.bars, cadence_type="PAC", local_key=key, suspension=None,
                       bars=final.bars, octaves={}, retrieved=final)


@pytest.mark.parametrize("voice_count", [2, 3])
def check_every_drawn_final_sounds_inside_the_checker_s_compass(voice_count: int) -> None:
    """THE GUARANTEE (#0481): across keys and variants, the final the draw returns -- seated by the
    real renderer -- puts every note inside the compass the checker gates a `range` fault on. This
    is what `invention G/1002` failed: 12 errors, 15 otherwise-clean pieces lost to the class."""
    scoring = keyboard_scoring("harpsichord", voice_count)
    compasses = voice_layout.body_compasses(scoring=scoring)
    seated = voice_layout.from_scoring(scoring=scoring).present
    checked: int = 0
    for key in _KEYS:
        tonic_pc, mode = parse_key(key=key)
        for variant in range(0, 24, 5):
            final = cr.draw_retrieved_final(
                mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=variant,
                voice_count=voice_count, tonic_pc=tonic_pc, compasses=compasses)
            for note in render_retrieved(
                    spec=_spec(final=final, key=key), metre=(4, 4), scoring=scoring):
                lo, hi = compasses[seated.index(note.voice)]
                assert lo <= note.pitch <= hi, (
                    key, variant, final.bwv, note.voice, note.pitch, (lo, hi))
                checked += 1
    assert checked > 0, "no note was judged; the sweep did not reach the renderer"


def check_the_draw_refuses_the_final_that_cannot_be_seated() -> None:
    """FALSIFIABLE against the live vocabulary: at least one fit final is UNSEATABLE on the
    keyboard in some key, and the draw never returns it. Without this the filter could be a no-op
    and the guarantee above would pass vacuously."""
    scoring = keyboard_scoring("harpsichord", 2)
    compasses = voice_layout.body_compasses(scoring=scoring)
    unseatable: list[tuple[str, str]] = []
    for key in _KEYS:
        tonic_pc, mode = parse_key(key=key)
        for final in cr.outer_frame_finals(
                mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=0):
            if not cr.seatable_in(final=final, tonic_pc=tonic_pc, compasses=compasses,
                                  shared=True):
                unseatable.append((key, final.bwv))
    assert unseatable, (
        "no fit two-voice final is unseatable on the keyboard in any tested key, so #0481's "
        "filter is exercised by nothing real -- re-point this test at a narrower compass")
    for key, bwv in unseatable:
        tonic_pc, mode = parse_key(key=key)
        for variant in range(0, 40, 3):
            drawn = cr.draw_retrieved_final(
                mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=variant, voice_count=2,
                tonic_pc=tonic_pc, compasses=compasses)
            assert drawn.bwv != bwv or cr.seatable_in(
                final=drawn, tonic_pc=tonic_pc, compasses=compasses, shared=True), (key, bwv)
