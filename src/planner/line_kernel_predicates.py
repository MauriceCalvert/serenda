"""The line plan's NEW predicates: FM S4.3 items 7 and 9-12, written from its definitions, one home each.

docs/Tier3_Design/figure_memory.md S4.3 "The predicates: one home each" (CON-5): D013 and the metric class
are the checker's own predicates over its own walks; c1 and c2 are the family's consonance rank, read
through its adapter; these five are new, and they live here, in the line-plan kernel. The reporter imports
them from here (S7.2). The archive's `broad_pairs`, `hidden_octaves`, `hidden_metric`, `walk_diss_bad` and
`osc_set` are references only, never ported. Every predicate reads natural MIDI pitches.
"""
from collections.abc import Sequence

from common.constants_piece import (PIECE_FOURTH_SEMITONE_CLASS, PIECE_OCTAVE_CLASS, PIECE_OCTAVE_SEMITONES,
                                    PIECE_STEP_MAX_SEMITONES)

# Item 7: a window of one or two strikes has no contour to fall away from.
_APEX_MIN_NOTES: int = 3
# Item 11: the circle's widest span, a major third.
_CIRCLE_SPAN_MAX: int = 4
# Item 11: the circle turns on three distinct pitches.
_CIRCLE_PITCHES: int = 3


def apex(pitches: Sequence[int]) -> tuple[int, int] | None:
    """Item 7 (c10): a window's apex as (the index of the first note sounding it, its pitch), or None
    where the window sounds fewer than three notes."""
    if len(pitches) < _APEX_MIN_NOTES:
        return None
    top: int = max(pitches)
    return list(pitches).index(top), top


def apex_allows(*, peak: tuple[int, int], index: int, pitch: int) -> bool:
    """Item 7: a line keeps G's apex *peak* at the first onset G sounds it, and sounds nothing above it."""
    at, top = peak
    return pitch == top if index == at else pitch <= top


def is_direct_octave(*, a1: int, b1: int, a2: int, b2: int) -> bool:
    """Item 9 (c5): (a1, b1) -> (a2, b2) arrives on an octave class from a non-octave, both voices moving
    the same way, the UPPER one by more than a step. The upper voice is the higher at the arrival, or at
    the departure on a unison arrival. That the arrival is a beat-grid point is the walk's condition."""
    octave: bool = (a2 - b2) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS  # lawcheck: L028 a pitch-class identity
    was_octave: bool = (a1 - b1) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS  # lawcheck: L028 a pitch-class identity
    da: int = a2 - a1
    db: int = b2 - b1
    if not octave or was_octave or da == 0 or db == 0 or (da > 0) != (db > 0):
        return False
    return abs(da if (a2, a1) > (b2, b1) else db) > PIECE_STEP_MAX_SEMITONES


def is_xyxy(*, p0: int, p1: int, p2: int, p3: int) -> bool:
    """Item 10 (c6): four consecutive notes of a part alternating two pitches."""
    return p0 == p2 and p1 == p3 and p0 != p1


def is_circle(*, p0: int, p1: int, p2: int, p3: int) -> bool:
    """Item 11 (Bob, Bb_1021 bars 10 and 15): four consecutive notes of a part returning to the first,
    on three distinct pitches, within a major third."""
    turn: tuple[int, int, int] = (p0, p1, p2)
    return p3 == p0 and len(set(turn)) == _CIRCLE_PITCHES and max(turn) - min(turn) <= _CIRCLE_SPAN_MAX


def leaves_seventh(*, p1: int, p2: int, seventh: int) -> bool:
    """Item 12 (Bob, Bb_1 bar 7, "led upward"): a note on the window chord's seventh (*seventh*, a pitch
    class) left by anything but a step down or a repeat."""
    on_seventh: bool = p1 % PIECE_OCTAVE_SEMITONES == seventh  # lawcheck: L028 midi -> pitch class
    return on_seventh and not 0 <= p1 - p2 <= PIECE_STEP_MAX_SEMITONES


def is_unlicensed(*, p0: int | None, p1: int, p2: int | None, chord: frozenset[int], fig: int) -> bool:
    """`licence` (stage M1w, design B S4.2, R3/W6): a fill note *p1* off its window *chord* that is NOT stepped into
    from *p0* and out to *p2* (a passing or neighbour note), or that forms a bare fourth with the figure note *fig* at
    its attack. A chord tone is always licensed; a fill note at a line's edge (no p0 or no p2) off the chord is not."""
    if p1 % PIECE_OCTAVE_SEMITONES in chord:  # lawcheck: L028 midi -> pitch class
        return False
    stepped: bool = (p0 is not None and p2 is not None and 1 <= abs(p1 - p0) <= PIECE_STEP_MAX_SEMITONES
                     and 1 <= abs(p2 - p1) <= PIECE_STEP_MAX_SEMITONES)
    return not (stepped and abs(fig - p1) % PIECE_OCTAVE_SEMITONES != PIECE_FOURTH_SEMITONE_CLASS)  # lawcheck: L028 interval class


def leaps_from_apex(*, p0: int, p1: int) -> bool:
    """`apex_leap` (stage M1w, design B S4.2, R37's exception): the note after G's window apex *p0* leaves it by a
    fourth or more."""
    return abs(p1 - p0) >= PIECE_FOURTH_SEMITONE_CLASS
