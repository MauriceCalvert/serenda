"""Falsifiable checks for the final-sonority rule (#0399).

Every must-reject and must-hold case here is the finding's own list, at its own pitches (A2 is
MIDI 45), plus the two the Bach calibration forced. The rule gates an audition (E010, operator
tier ruling 2026-09-21), so the cases it must REFUSE are the point: #0387 ended a sarabande on a
bare fourth and the checker reported 0 errors and 0 warnings.

Two behaviours are load-bearing and easy to break:

* a single-pitch ending is ADMITTED -- 20% of the 312 movements measured end with one voice
  already silent, so a rule demanding an interval would refuse a fifth of Bach outright;
* the sonority is read from the PITCHES, so a pitch doubled between two voices is ONE chord
  member and a doubled unison does not read as a chord.

And the tier itself is checked: the kind must gate the piece but must NOT be in
TWO_VOICE_HARD_ERROR_KINDS, or the two-voice subject and seat gates -- which call check_piece on
fragments whose last note is not a close -- would start refusing every fragment.
"""
from __future__ import annotations

from fractions import Fraction

# Aliased with a leading underscore: pytest.ini collects `check_*` FUNCTIONS as tests, so an
# imported production function of that name would be collected as one (the convention
# tests/masked_resolution_test.py and tests/cadence_renderer_test.py already use).
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker_final import check_final_sonority as _final_sonority
from common.constants import (
    PIECE_ERROR_KINDS, PIECE_FAULT_KINDS, PIECE_FINAL_SONORITY_CLASSES,
    TWO_VOICE_HARD_ERROR_KINDS)
from common.domain import Note

_KIND: str = "final_sonority"
_W: Fraction = Fraction(1)
_H: Fraction = Fraction(1, 2)
_A2: int = 45


def _n(pitch: int, onset: Fraction = Fraction(0), duration: Fraction = _W,
       voice: int = 0) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _over_bass(upper: int) -> list[Note]:
    """A two-note ending: *upper* over A2."""
    return [_n(_A2, voice=1), _n(upper, voice=0)]


def check_the_admitted_classes_are_the_octave_thirds_and_fifth() -> None:
    assert PIECE_FINAL_SONORITY_CLASSES == frozenset({0, 3, 4, 7})


def check_the_kind_gates_the_piece_but_not_the_two_voice_fragment_gates() -> None:
    """The finding's own wiring requirement. If this ever fails, every seat-search fragment
    starts being refused for not ending on a triad, which is not what a fragment is."""
    assert _KIND in PIECE_FAULT_KINDS, "the kind must be registered"
    assert _KIND in PIECE_ERROR_KINDS, "operator tier ruling 2026-09-21: it gates E010"
    assert _KIND not in TWO_VOICE_HARD_ERROR_KINDS, (
        "the fragment gates call check_piece on spans whose last note is not a close; they drop "
        "this fault by KIND, which is why the rule needs no is-this-a-fragment flag")


def check_it_refuses_the_bug_that_shipped_and_its_neighbours() -> None:
    """#0387's actual ending (D5 over A2) and the other intervals #0399 names."""
    for upper, name in ((74, "bare fourth D5"), (77, "minor sixth F5"),
                        (79, "minor seventh G5"), (71, "major second B4"),
                        (75, "tritone D#5")):
        faults = _final_sonority(notes=_over_bass(upper))
        assert len(faults) == 1, f"a {name} above the bass must be refused"
        assert faults[0].kind == _KIND and faults[0].onset == Fraction(0)


def check_it_holds_an_octave_a_fifth_and_both_thirds() -> None:
    for upper, name in ((69, "octave A4"), (76, "fifth E5"),
                        (72, "minor tenth C5"), (73, "major tenth C#5 (Picardy)")):
        assert not _final_sonority(notes=_over_bass(upper)), f"{name} must hold"


def check_a_single_pitch_ending_is_admitted() -> None:
    """20% of the measured corpus ends this way; refusing it would refuse a fifth of Bach."""
    assert not _final_sonority(notes=[_n(_A2)])


def check_a_pitch_doubled_between_voices_is_one_chord_member() -> None:
    assert not _final_sonority(notes=[_n(_A2, voice=0), _n(_A2, voice=1)])


def check_an_empty_piece_has_no_final_sonority_fault() -> None:
    assert not _final_sonority(notes=[])


def check_a_bass_still_held_from_earlier_counts_in_the_final_chord() -> None:
    """The bass sustains; only the upper voice re-attacks at the last onset."""
    held = [_n(_A2, duration=_W, voice=1), _n(74, onset=_H, duration=_H, voice=0)]
    faults = _final_sonority(notes=held)
    assert len(faults) == 1 and faults[0].onset == _H, "the fourth over the held bass is the fault"


def check_a_note_that_has_already_stopped_is_not_in_the_sonority() -> None:
    """A2 ends at the half; the piece ends on D5 alone, which is a single-pitch ending."""
    stopped = [_n(_A2, duration=_H, voice=1), _n(74, onset=_H, duration=_H, voice=0)]
    assert not _final_sonority(notes=stopped)


def check_a_third_voice_below_becomes_the_bass() -> None:
    """The bass is the LOWEST sounding pitch, not a nominated voice: C3 under A4/E5 makes the
    A4 a major sixth and refuses, which is the finding's 'final bass off the root' case."""
    faults = _final_sonority(notes=[_n(48, voice=2), _n(69, voice=1), _n(76, voice=0)])
    assert len(faults) == 1
    assert "major 6th" in faults[0].detail


def check_the_fault_reaches_check_piece_and_names_its_voices() -> None:
    faults = [f for f in _check_piece(notes=_over_bass(74), metre=(4, 4)) if f.kind == _KIND]
    assert len(faults) == 1
    assert faults[0].voices == (0, 1)
    assert faults[0].severity == "error", "it gates unconditionally, not cadence-scoped"
