"""The raised leading note against its natural (M3c.3 (A), his ruling "widen the gate": design_v2.md S1, STOP2.md).

Falsifiers, in A minor with a quarter-note beat: REJECT the refused duetto's shape -- the bass's raised G# not rising,
the upper voice's natural G a beat later; REJECT a held raised G# with its natural just before it; REJECT a raised G#
that RISES to A within the beat (widened: resolving or not). PASS a raised F# (6th) against F natural (Bach's ordinary
practice); PASS a pair sounding together (that clash is `simultaneous_false_relations`'); PASS a natural more than a
beat away.
"""
from fractions import Fraction

from common.domain import Note
from counterpoint.false_relation import LEADING_NOTE_KIND, leading_note_relations

_BEAT: Fraction = Fraction(1, 4)
_E: Fraction = Fraction(1, 8)


def _n(pitch: int, onset: Fraction, duration: Fraction, voice: int, degree: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=degree)


def _kinds(notes: list[Note]) -> list[str]:
    return [f.kind for f in leading_note_relations(notes, _BEAT)]


def check_the_refused_duetto_shape_is_refused() -> None:
    """Bass F#3-G#3 then E3 (the G# does not rise); upper G4 natural a beat after the G#."""
    notes = [_n(54, Fraction(0), _E, 1, 6), _n(56, _E, _E, 1, 7), _n(52, _BEAT, _E, 1, 5),
             _n(72, Fraction(0), _BEAT, 0, 3), _n(67, Fraction(3, 8), _E, 0, 7), _n(65, Fraction(1, 2), _E, 0, 6)]
    assert _kinds(notes) == [LEADING_NOTE_KIND]


def check_a_held_raised_note_after_its_natural_is_refused() -> None:
    notes = [_n(67, Fraction(0), _E, 0, 7), _n(65, _E, _E, 0, 6),
             _n(56, Fraction(3, 16), Fraction(1, 2), 1, 7), _n(57, Fraction(11, 16), _E, 1, 1)]
    assert _kinds(notes) == [LEADING_NOTE_KIND]


def check_a_raised_note_rising_within_the_beat_is_refused_too() -> None:
    notes = [_n(56, Fraction(0), _E, 1, 7), _n(57, _E, _E, 1, 1), _n(67, Fraction(3, 16), _E, 0, 7)]
    assert _kinds(notes) == [LEADING_NOTE_KIND]


def check_a_raised_sixth_against_its_natural_passes() -> None:
    notes = [_n(54, Fraction(0), _E, 1, 6), _n(52, _E, _E, 1, 5), _n(65, Fraction(3, 16), _E, 0, 6)]
    assert _kinds(notes) == []


def check_a_pair_sounding_together_is_left_to_the_simultaneous_gate() -> None:
    notes = [_n(56, Fraction(0), _BEAT, 1, 7), _n(52, _BEAT, _E, 1, 5), _n(67, _E, _E, 0, 7)]
    assert _kinds(notes) == []


def check_a_natural_more_than_a_beat_away_passes() -> None:
    notes = [_n(56, Fraction(0), _E, 1, 7), _n(52, _E, _E, 1, 5), _n(67, Fraction(3, 8), _E, 0, 7)]
    assert _kinds(notes) == []
