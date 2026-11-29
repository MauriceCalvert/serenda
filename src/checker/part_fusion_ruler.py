"""FUSION between two parts on different bodies, bar by bar: the census's definition on the census's clock.

A pair is FUSED in a bar (docs/Tier4_Specs/nvoice_parts_census.md S4; docs/Tier3_Design/nvoice_parts.md S5.3) when
all four hold, tested in this order on the slice table (`checker.part_slices`):

1. coverage: both parts sound for at least `fused_coverage_min` of the bar (else NOT ELIGIBLE);
2. (a bar where both sound one pitch class for at least `doubling_pc_share` of their both-sounding time is DOUBLED:
   one line on two instruments, never fused);
3. proximity: they stay within `proximity_semitones` in every slice where both sound (else APART);
4. synchrony: at least `fused_sync_min` of the union of their in-bar onsets are common. Each onset of the LOWER-index
   part is matched to the EARLIEST onset of the other within `coincidence_tolerance`, inclusive, many-to-one, and
   the union is |A| + |B| - common (the census's pairing, `tools/research/nvoice_parts_fusion`, verbatim);
5. semblant motion: at each common onset each part's move is its top attacked there minus its top at its OWN
   previous attack (common or not, across rests and bar lines; a first attack has no move); where both move, at
   least `fused_semblant_min` of such pairs share a sign, and none at all is not fused.

A run of fused bars LONGER than the formation's `fusion_max_bars` is one `part_fusion` hit, at its first bar.
Thresholds are compared exactly, as the decimals the file writes (`pair_relations_load.exact`).
"""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.pair_relations_load import PairRelations, exact

from checker.part_slices import SliceTable, TopLine

FUSION_NOT_ELIGIBLE: str = "not eligible"
FUSION_APART: str = "apart"
FUSION_FUSED: str = "fused"
FUSION_DOUBLED: str = "doubled"


@dataclass(frozen=True)
class FusionHit:
    """A sustained fused span of the pair (a, b): its first and last bar (0-based, on the table's bar lines)."""
    pair: tuple[int, int]
    first_bar: int
    last_bar: int
    start: Fraction
    end: Fraction


def _in_bar(line: TopLine, start: Fraction, end: Fraction) -> list[Fraction]:
    return list(line.onsets[bisect_left(line.onsets, start):bisect_left(line.onsets, end)])


def _semblant(la: TopLine, lb: TopLine, matches: list[tuple[Fraction, Fraction]], share: Fraction) -> bool:
    """Where both parts move at a common onset, do they move the same way often enough (none: not fused)?"""
    same = moves = 0
    for t, u in matches:
        ia, ib = bisect_left(la.onsets, t), bisect_left(lb.onsets, u)
        if ia == 0 or ib == 0:
            continue
        da, db = la.tops[ia] - la.tops[ia - 1], lb.tops[ib] - lb.tops[ib - 1]
        if da and db:
            moves += 1
            same += (da > 0) == (db > 0)
    return moves > 0 and same >= share * moves


def _synchronous(table: SliceTable, a: int, b: int, bar: int, r: PairRelations) -> bool:
    """Synchrony, then semblant motion, of the pair in *bar* (conditions 4 and 5)."""
    start, end = table.bar_lines[bar], table.bar_lines[bar + 1]
    la, lb = table.line(a), table.line(b)
    on_a, on_b = _in_bar(la, start, end), _in_bar(lb, start, end)
    tol = exact(r.coincidence_tolerance)
    matches = [(t, u) for t in on_a for u in [next((u for u in on_b if abs(t - u) <= tol), None)] if u is not None]
    union = len(on_a) + len(on_b) - len(matches)
    if not union or len(matches) < exact(r.fused_sync_min) * union:
        return False
    return _semblant(la, lb, matches, exact(r.fused_semblant_min))


def fusion_class(table: SliceTable, a: int, b: int, bar: int, r: PairRelations) -> str:
    """What *bar* is for the pair (a, b), a the lower index: not eligible, doubled, apart or fused."""
    ks = range(bisect_left(table.bars, bar), bisect_right(table.bars, bar))
    length = table.bar_lines[bar + 1] - table.bar_lines[bar]
    cover = [sum((table.weights[k] for k in ks if table.top(k, x) is not None), Fraction(0)) / length for x in (a, b)]
    if min(cover) < exact(r.fused_coverage_min):
        return FUSION_NOT_ELIGIBLE
    both = [k for k in ks if table.top(k, a) is not None and table.top(k, b) is not None]
    both_time = sum((table.weights[k] for k in both), Fraction(0))
    same = sum((table.weights[k] for k in both if (table.top(k, a) - table.top(k, b)) % PIECE_OCTAVE_SEMITONES == 0),
               Fraction(0))
    if both_time and same >= exact(r.doubling_pc_share) * both_time:
        return FUSION_DOUBLED
    if any(abs(table.top(k, a) - table.top(k, b)) > r.proximity_semitones for k in both):
        return FUSION_APART
    return FUSION_FUSED if _synchronous(table, a, b, bar, r) else FUSION_APART


def fusion_rows(table: SliceTable, a: int, b: int, r: PairRelations) -> tuple[str, ...]:
    """The pair's class in every bar of the table."""
    return tuple(fusion_class(table, a, b, bar, r) for bar in range(len(table.bar_lines) - 1))


def fusion_hits(table: SliceTable, pairs: list[tuple[int, int]], r: PairRelations,
                fusion_max_bars: int) -> tuple[FusionHit, ...]:
    """Every run of fused bars LONGER than *fusion_max_bars*, per pair, one hit at the run's first bar."""
    hits: list[FusionHit] = []
    for a, b in pairs:
        rows = fusion_rows(table, a, b, r) + (FUSION_NOT_ELIGIBLE,)
        first = None
        for bar, kind in enumerate(rows):
            if kind == FUSION_FUSED:
                first = bar if first is None else first
                continue
            if first is not None and bar - first > fusion_max_bars:
                hits.append(FusionHit(pair=(a, b), first_bar=first, last_bar=bar - 1, start=table.bar_lines[first],
                                      end=table.bar_lines[bar]))
            first = None
    return tuple(hits)
