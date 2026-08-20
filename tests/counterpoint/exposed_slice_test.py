"""The D3 exposed-second-over-sustain gate (finding 0313): both directions pinned.

The bar-16 clash the whole-piece checker misses -- upper C4 (an 1/8) attacks a
held 2nd over lower B3 (a 1/4) and LEAPS up an octave to C5 -- must FIRE. A 1/16
clash now FIRES too (the dissonance tolerance dropped from 1/16 to 1/32, operator
ruling 2026-08-19). Falsifiers that must NOT fire: the same shape resolving DOWN
by step (a treated dissonance), a fleeting sub-1/16 (1/32) clash (figuration
weight), and a bar-long pedal partner (pedal exemption).
"""
from fractions import Fraction

from common.domain import Note
from checker.piece_checker import check_piece as _check_piece
from checker.piece_checker_exposed_sustain import KIND, exposed_second_over_sustain

_METRE: tuple[int, int] = (4, 4)
_E: Fraction = Fraction(1, 8)
_Q: Fraction = Fraction(1, 4)
_S: Fraction = Fraction(1, 16)
_T: Fraction = Fraction(1, 32)


def _n(pitch: int, onset: Fraction, dur: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1)


def check_fires_on_escape_over_sustain() -> None:
    # upper: D4 -> C4(1/8) -> C5 ; lower: B3 held a 1/4 under the C4 (finding 0313).
    notes = [
        _n(62, Fraction(0), _Q, 0),      # D4, beat 1
        _n(60, _Q, _E, 0),               # C4, beat 2 -- attacks the 2nd
        _n(72, _Q + _E, _E, 0),          # C5 -- leaps up an octave (the escape)
        _n(59, _Q, _Q, 1),               # B3, beat 2 -- sustains the 2nd
    ]
    faults = exposed_second_over_sustain(notes=notes, metre=_METRE)
    assert [f.kind for f in faults] == [KIND], faults
    assert faults[0].onset == _Q, faults


def check_fires_when_second_is_abandoned_to_a_rest() -> None:
    # the REAL finding-0313 shape: C4 (1/8) over held B3, then an eighth REST,
    # then C5 -- the 2nd is abandoned, not resolved down by step (non-contiguous).
    notes = [
        _n(62, Fraction(0), _Q, 0),          # D4
        _n(60, _Q, _E, 0),                   # C4 -- then a rest to the next note
        _n(72, _Q + _E + _E, _E, 0),         # C5 after an eighth rest
        _n(59, _Q, _Q, 1),                   # B3 sustains under the C4
    ]
    faults = exposed_second_over_sustain(notes=notes, metre=_METRE)
    assert [f.kind for f in faults] == [KIND], faults


def check_spares_downward_step_resolution() -> None:
    # same, but C4 resolves DOWN by step to B3 -- a treated dissonance, no fault.
    notes = [
        _n(62, Fraction(0), _Q, 0),
        _n(60, _Q, _E, 0),
        _n(59, _Q + _E, _E, 0),          # B3 -- down a step (resolves), not a leap
        _n(59, _Q, _Q, 1),
    ]
    assert exposed_second_over_sustain(notes=notes, metre=_METRE) == []


def check_fires_on_a_sixteenth_second() -> None:
    # the escape shape with a 1/16 clashing note: under the new 1/32 tolerance a 1/16 is no
    # longer fleeting figuration -- it is WEIGHTY, and the unresolved leap-away FIRES (the
    # audible collisions the old 1/8 floor let pass, operator ruling 2026-08-19).
    notes = [
        _n(62, Fraction(0), _Q, 0),
        _n(60, _Q, _S, 0),               # C4 a 1/16 -- now at/above the dissonance weight floor
        _n(72, _Q + _S, _S, 0),          # C5 -- leaps up (unresolved)
        _n(59, _Q, _Q, 1),               # B3 sustains the 2nd
    ]
    assert [f.kind for f in exposed_second_over_sustain(notes=notes, metre=_METRE)] == [KIND]


def check_spares_fleeting_second() -> None:
    # the escape shape but the clashing note is a sub-1/16 demisemiquaver (1/32) -- figuration.
    notes = [
        _n(62, Fraction(0), _Q, 0),
        _n(60, _Q, _T, 0),               # C4 a 1/32 -- below the new vertical weight floor
        _n(72, _Q + _T, _T, 0),
        _n(59, _Q, _Q, 1),
    ]
    assert exposed_second_over_sustain(notes=notes, metre=_METRE) == []


def check_wired_into_check_piece_as_a_global_error() -> None:
    # promoted from a D3-slice-only gate to a global check_piece ERROR (operator ruling
    # 2026-08-19): the bar-16 audible clash -- C4 (1/8) over sustained B3, abandoned into a rest.
    notes = [
        _n(62, Fraction(0), _Q, 0),          # D4
        _n(60, _Q, _E, 0),                   # C4 over B3
        _n(72, _Q + _E + _E, _E, 0),         # C5 after an eighth rest (abandoned)
        _n(59, _Q, _Q, 1),                   # B3 sustains under C4
    ]
    faults = [f for f in _check_piece(notes=notes, metre=_METRE) if f.kind == KIND]
    assert faults and all(f.severity == "error" for f in faults), faults


def check_spares_pedal_partner() -> None:
    # the escape shape but the sustained partner is a bar-long pedal (exempt).
    notes = [
        _n(62, Fraction(0), _Q, 0),
        _n(60, _Q, _E, 0),
        _n(72, _Q + _E, _E, 0),
        _n(59, Fraction(0), Fraction(1), 1),   # B3 held a whole bar -- a pedal point
    ]
    assert exposed_second_over_sustain(notes=notes, metre=_METRE) == []
