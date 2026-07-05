"""Report-section emitters for the subject-writer statistics file.

Split out of subject_writer_stats.py under M008 (module-size). Each emitter
APPENDS its lines to the shared list in the original order, so the report bytes
are unchanged; write_stats calls them in sequence.
"""
from fractions import Fraction

from common.domain import CellTables, GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_writer_stats_agg import _StatsAggregates

# Top-clean-pairs list cap (report presentation only; identical to pre-split code).
_TOP_PAIRS: int = 20


def _emit_cells_section(
    *, lines: list[str], tables: CellTables, pair: GeneratedSubjectPair,
    brief: ResolvedBrief, bar: Fraction, agg: _StatsAggregates,
) -> None:
    """Header, subject/CS line, EPISODE CELLS block, and the full cell list."""
    _w = lines.append
    _w(f"Episode Material Statistics -- seed {brief.seed}")
    _w(f"Subject: {list(pair.subject_degrees)}")
    _w(f"CS:      {list(pair.cs1_degrees)}")
    _w("")

    _w("EPISODE CELLS")
    _w("=============")
    _w("Contiguous fragments extracted from the subject, CS, and answer,")
    _w("starting after the first half bar, on strong beats only.")
    _w("Each cell is at least 3 crotchets long. Transforms: original,")
    _w("inversion (intervals reversed), pitch_reversal (degrees reversed).")
    _w("")
    _w(f"  Total cells: {agg.n_cells}")
    _w(f"  By source:    {dict(sorted(agg.by_source.items()))}")
    _w(f"  By transform: {dict(sorted(agg.by_transform.items()))}")
    _w(f"  By zone:      {dict(sorted(agg.by_zone.items()))}")
    if agg.dur_vals:
        _w(f"  Duration:     {min(agg.dur_vals):.1f} - {max(agg.dur_vals):.1f} bars")
    _w("")

    _w("Cell list:")
    for idx, c in enumerate(tables.cells):
        d: float = float(sum(c.durations) / bar)
        deg_str: str = str(list(c.degrees))
        _w(f"  [{idx:2d}] {deg_str:<30s} {d:.1f} bars  {c.source}/{c.transform}  zone={c.source_zone}")
    _w("")


def _emit_vertical_section(*, lines: list[str], tables: CellTables, agg: _StatsAggregates) -> None:
    """VERTICAL TABLE block and the top-N clean pairs."""
    _w = lines.append
    _w("VERTICAL TABLE (compatibility)")
    _w("==============================")
    _w("Can these two cells sound simultaneously in different voices?")
    _w("For each unordered pair (i, j), tested at 11 transposition levels")
    _w("(-5 to +5 diatonic steps on cell j) and at every beat-increment")
    _w("offset (0 to 1 bar). A 'clean' offset means: consonant on strong")
    _w("beats, no parallel fifths/octaves, >= 30% non-coincident attacks.")
    _w("")
    _w(f"  Pairs tested:  {agg.n_cells * (agg.n_cells - 1) // 2}")
    _w(f"  Pairs clean:   {agg.n_vert}")
    _w(f"  Total clean:   {agg.total_clean} (transposition, offset) combinations")
    _w(f"  By transposition: {dict(sorted(agg.t_dist.items()))}")
    _w("")

    # Top 20 pairs
    ranked: list[tuple[tuple[int, int], int]] = []
    for (ci, cj), elist in tables.vertical.items():
        ct: int = sum(len(e.clean_offsets) for e in elist)
        ranked.append(((ci, cj), ct))
    ranked.sort(key=lambda x: x[1], reverse=True)
    _w("  Top 20 pairs (by clean count):")
    for (ci, cj), ct in ranked[:_TOP_PAIRS]:
        ts: list[int] = [e.transposition for e in tables.vertical[(ci, cj)]]
        _w(f"    [{ci:2d}, {cj:2d}]  clean={ct:3d}  transpositions={ts}")
    _w("")
