"""Sequence-cell construction and detection for the pinned `sequence` archetype.

_sequence_seeds constructs the restated-cell interval tuples the diatonic
enumerator never builds; _sequence_coverage measures how strongly a head reads
as a real (transposed-cell) sequence and _has_transposed_cell_repeat is its
boolean face. Split out of kopfmotiv.py for M008; behaviour unchanged.
_has_transposed_cell_repeat is re-exported by the kopfmotiv facade for external
callers.
"""

from fractions import Fraction

from common.domain import ResolvedBrief
from theory.sg_constants import (
    KM_ARCHETYPE_THIRD_INTERVAL,
    KM_SEQUENCE_CELL_INTERVALS,
    KM_SEQUENCE_CELL_NOTES,
    KM_SEQUENCE_STEPWISE_FACTOR,
    KM_SEQUENCE_TRANSPOSE_INTERVALS,
)


def _sequence_seeds(
    brief: ResolvedBrief,
    rhythm_patterns: list[list[Fraction]],
) -> list[tuple[int, ...]]:
    """Signed interval tuples for the pinned `sequence` archetype (#0101).

    A real-sequence head is a short cell restated at a fixed diatonic
    transposition: `cell`, then `cell + t`, then `cell + 2t`, ... so the SAME
    shape recurs a step/third higher (or lower) each time. The cell has
    KM_SEQUENCE_CELL_NOTES notes whose internal interval is `internal`; the
    restatement transposes by `transpose`. We enumerate every (internal,
    transpose) pair from the constant vocabularies with internal != transpose
    (the asymmetry that makes the repeat audible rather than a bland scale,
    D006), restated to fill each distinct note-count the rhythm enumeration
    offers. Returning a SPREAD of shapes lets the e/f/g legality gates
    downstream keep the ones that land chord tones on strong beats -- a single
    fixed shape would usually be rejected from a degree-1 opening, leaving the
    family unhonourable.

    Deterministic (the vocabularies are ordered). Returns interval tuples only;
    _evaluate_candidate derives degrees/levels and applies the gates, so an
    illegal restatement falls out of the pool, the brute floor remaining."""
    cell_len: int = KM_SEQUENCE_CELL_NOTES
    note_counts: set[int] = {len(p) for p in rhythm_patterns}
    seeds: list[tuple[int, ...]] = []
    seen: set[tuple[int, ...]] = set()
    for n_notes in sorted(note_counts):
        if n_notes < 2 * cell_len:
            continue
        repeats: int = n_notes // cell_len
        for transpose in KM_SEQUENCE_TRANSPOSE_INTERVALS:
            for internal in KM_SEQUENCE_CELL_INTERVALS:
                if internal == transpose:
                    continue  # a scale, not a restatement (D006 asymmetry)
                levels: list[int] = []
                for r in range(repeats):
                    base: int = r * transpose
                    for j in range(cell_len):
                        levels.append(base + j * internal)
                # Tail notes (n_notes not a clean cell multiple) continue the
                # last cell so the rhythm is fully covered.
                while len(levels) < n_notes:
                    levels.append(levels[-1] + internal)
                intervals: tuple[int, ...] = tuple(
                    levels[i + 1] - levels[i] for i in range(n_notes - 1)
                )
                if intervals in seen:
                    continue
                seen.add(intervals)
                seeds.append(intervals)
    return seeds


def _has_transposed_cell_repeat(pitch_levels: tuple[int, ...]) -> bool:
    """True iff the head contains a cell RESTATED at a fixed transposition.

    A real sequence head is `cell` then `cell + k` for some non-zero diatonic
    k: the SAME interval shape recurring a step/third up or down. Detect it by
    taking the first cell and the next cell-length window and checking the
    second is the first shifted by a single constant offset.

    A plain scale is a degenerate case (cell [0,1] "restated" up a third gives
    [2,3]), so the bare offset test is not enough: the head must read as a
    RESTART, not a continued run. We require the boundary jump (cell's last note
    to the restatement's first note) to DIFFER from the cell's own internal
    interval -- the asymmetry that makes a sequence audible as repetition rather
    than a scale (D006). The constructor builds exactly this asymmetric shape;
    an enumerated scale does not, which is why the pinned-sequence fixture can
    tell them apart."""
    return _sequence_coverage(pitch_levels=pitch_levels) > 0.0


def _sequence_coverage(pitch_levels: tuple[int, ...]) -> float:
    """How strongly the head reads as a real sequence, in [0, 1].

    Walks consecutive cell-length windows from the front and counts how many
    form a consistent transposed chain: each window must equal the FIRST cell
    shifted by a constant multiple of one transposition step, and the chain's
    boundary jump must differ from the cell's internal interval (the D006
    asymmetry that distinguishes a restatement from a continued scale). The
    coverage is the fraction of the head's notes inside that chain, so a genuine
    multi-restatement sequence scores higher than a 4-note incidental coincidence
    -- letting the constructed sequence heads outrank a stepwise figure that only
    accidentally restates a two-note cell. 0.0 = no restatement at all."""
    n: int = len(pitch_levels)
    cell_len: int = KM_SEQUENCE_CELL_NOTES
    if n < 2 * cell_len or cell_len < 2:
        return 0.0
    first: tuple[int, ...] = pitch_levels[:cell_len]
    internal: int = first[1] - first[0]
    second_start: int = pitch_levels[cell_len]
    step: int = second_start - first[0]
    if step == 0:
        return 0.0
    boundary: int = second_start - first[cell_len - 1]
    if boundary == internal:
        return 0.0  # a continued scale, not a restatement
    # Count consecutive cells that continue the transposed chain.
    cells_in_chain: int = 1
    while (cells_in_chain + 1) * cell_len <= n:
        base: int = pitch_levels[cells_in_chain * cell_len]
        expected_base: int = first[0] + cells_in_chain * step
        if base != expected_base:
            break
        if not all(
            pitch_levels[cells_in_chain * cell_len + j] - first[j]
            == cells_in_chain * step
            for j in range(cell_len)
        ):
            break
        cells_in_chain += 1
    coverage: float = (cells_in_chain * cell_len) / n
    # Distinctiveness tie-break: a sequence whose cell OR transposition involves
    # a skip/leap (not a plain step) reads MORE audibly as a sequence than a
    # stepwise neighbour figure that only incidentally restates a two-note cell.
    # Scale the coverage by this so the constructed (leapier) sequence outranks
    # the step coincidence -- separating the pinned-sequence head from the
    # pinned-scalar head. Bounded in (0, 1]; a pure-step sequence keeps the
    # floor factor, a leapy one reaches 1.0.
    distinctive: bool = abs(internal) >= KM_ARCHETYPE_THIRD_INTERVAL or (
        abs(step) >= KM_ARCHETYPE_THIRD_INTERVAL
    )
    return coverage * (1.0 if distinctive else KM_SEQUENCE_STEPWISE_FACTOR)
