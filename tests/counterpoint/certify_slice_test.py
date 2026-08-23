"""certify_slice: the realised fragment gate. Both directions pinned.

A clean consonant slice passes; a parallel-fifth slice, a strong-beat unprepared
dissonance, and a slice whose realisation carries the finding-0313 escape-over-
sustain each fail -- the last proving certify_slice wires realisation through to
the exposed_slice detector.
"""
from fractions import Fraction

from counterpoint.certify_slice import is_clean, seat_faults, slice_faults
from checker.piece_checker_exposed_sustain import KIND

_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"
_E: Fraction = Fraction(1, 8)
_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)


def check_clean_slice_passes() -> None:
    # 3-2-3 over a held tonic (one treated weak passing 2nd), oblique consonance.
    voices = [
        ([3, 2, 3], [_Q, _Q, _H], [0, -1, 0], 4),
        ([1, 1, 1], [_Q, _Q, _H], [0, 0, 0], 3),
    ]
    assert is_clean(voices, _KEY, _METRE), slice_faults(voices, _KEY, _METRE)


def check_parallel_fifths_rejected() -> None:
    # both voices rise a step a fifth apart -> parallel perfect fifths.
    voices = [
        ([5, 6], [_Q, _Q], [0, 1], 4),
        ([1, 2], [_Q, _Q], [0, 1], 4),
    ]
    kinds = {f.kind for f in slice_faults(voices, _KEY, _METRE)}
    assert "parallel_perfect" in kinds, kinds


def check_unprepared_strong_beat_dissonance_rejected() -> None:
    # a strong-beat 2nd (compound) left by LEAP, unapproached -> unprepared.
    voices = [
        ([2, 5], [_Q, _Q], [0, 3], 4),   # D then leaps up to G
        ([1, 1], [_Q, _Q], [0, 0], 3),   # C beneath
    ]
    kinds = {f.kind for f in slice_faults(voices, _KEY, _METRE)}
    assert "unprepared_dissonance" in kinds, kinds


def check_escape_over_sustain_is_caught() -> None:
    # upper D4 -> C4(1/8) -> C5(leap) ; lower C then B3 held under the C4.
    voices = [
        ([2, 1, 1], [_Q, _E, _E], [1, 0, 7], 4),
        ([1, 7], [_Q, _Q], [0, 6], 3),
    ]
    kinds = {f.kind for f in slice_faults(voices, _KEY, _METRE)}
    assert KIND in kinds, kinds


def check_seat_gate_still_refuses_escape_over_sustain() -> None:
    """The episode SEAT gate (seat_faults, _SEAT_HARD_KINDS = TWO_VOICE_HARD_ERROR_KINDS) must
    still refuse an escape-over-sustain slice after masked/exposed became cadence-scoped at the
    PIECE level (operator ruling 2026-08-23): the kind stays hard at this context-free gate (it
    passes no spans). Falsifiable -- drop it from TWO_VOICE_CADENCE_SCOPED_HARD_KINDS and the
    seat gate would admit the clash."""
    voices = [
        ([2, 1, 1], [_Q, _E, _E], [1, 0, 7], 4),
        ([1, 7], [_Q, _Q], [0, 6], 3),
    ]
    ranges = {0: (36, 96), 1: (36, 96)}
    kinds = {f.kind for f in seat_faults(voices, _KEY, _METRE, ranges)}
    assert KIND in kinds, kinds
