"""The two gates that DROP a mined final: does it ARRIVE, and is its frame LEGAL?

Split from extract_bach_finals for M008, as bach_finals_features and bach_finals_window were
before it. Pure functions over a gesture dict the miner has already built; no I/O. See
extract_bach_finals.py for how they compose into the vocabulary, and findings #0343 (legality)
and #0347 (arrival) for why each exists.
"""

from fractions import Fraction

from checker.pair_scope import PAIR_DEFAULT
from driver_capability import default_voice_ranges
from checker.piece_checker import check_piece
from common.domain import Note
from cadence.finals_geometry import strata_from_window


def arrives(gesture: dict) -> bool:
    """True when the stored close actually ARRIVES: the frame's bass lands on the movement's tonic.

    The legality gate (#0343) judges counterpoint and says nothing about WHERE the music lands, so a
    mis-keyed or mis-windowed movement entered the vocabulary as a "final" closing somewhere else --
    BWV 528 read [7,7,7], BWV 1000 [2,4,9], BWV 543 [8,2,2] (pitch classes over the stored tonic).
    Every one was then refused at the draw by `_closes_rooted_triad`, invisibly, after being counted
    as vocabulary. D010: the miner PREVENTS, the draw's guard only detects -- so it is refused here,
    counted and named, rather than silently thinning every draw's pool.
    """
    return (gesture["final_pc_lo"] - gesture["tonic_pc"]) % 12 == 0  # lawcheck: L028 pitch-class wrap


_CHECKABLE_DENOM: frozenset[int] = frozenset({2, 4, 8})
# The grid the stored decimals recover their exact musical Fraction on, and the shortest length a
# zero-length stored duration stands in for when the checker is handed the frame.
_STORE_GRID: int = 1024
_MIN_CHECKED_DURATION: Fraction = Fraction(1, 64)


def is_legal(gesture: dict) -> bool:
    """True unless the gesture's two lines carry a checker ERROR. The outer-voice reduction of a
    thick texture plunges a line out of range or into an unplayable internal leap -- an illegal
    2-voice fragment -- so it is dropped. parallel_perfect / voice_crossing / voice_unison are NOT
    errors (Bach-legal warnings, checker_bach_calibration.md), so a REAL 2-voice parallel keeps its
    final. A gesture whose metre the checker cannot take (denominator not 2/4/8) is KEPT unjudged --
    the extraction's own dyadic/distinctness fit filter already vetted its shape.

    The metre it judges against is the gesture's own -- since #0525 the WINDOW's metre, which for a
    movement that changes metre is not the head signature the entry used to carry."""
    num, den = gesture["metre"]
    if den not in _CHECKABLE_DENOM:
        return True
    hi, lo = strata_from_window(
        [(o, d, m) for line in gesture["voices"] for o, d, m in line], 2)
    notes: list[Note] = [
        Note(pitch=int(m), onset=Fraction(o).limit_denominator(_STORE_GRID),
             duration=Fraction(d).limit_denominator(_STORE_GRID) or _MIN_CHECKED_DURATION,
             voice=v, degree=1)
        for v, line in ((0, hi), (1, lo)) for o, d, m in line]
    return not any(f.severity == "error" for f in check_piece(
        notes=notes, metre=(num, den), voice_ranges=default_voice_ranges(notes), pairs=PAIR_DEFAULT))
