"""Section 9 assembly: clean vertical cell pairs for the subject-writer demo.

Split out of subject_writer_events.py under M008 (module-size). The cell-pair
ranking (_score_cell_pairs) and rendering (_emit_cell_pairs) move here verbatim;
_build_events calls _emit_cell_pairs for the final demo span.
"""
from fractions import Fraction
from itertools import accumulate
from typing import TYPE_CHECKING

from common.domain import CellTables, GeneratedSubjectPair, ResolvedBrief
from midi.subject_writer_shared import (
    _Event,
    _add_voice,
    CS1_OCTAVE_OFFSET,
)

if TYPE_CHECKING:
    # ``Cell`` is used only in local-variable annotations below (never evaluated
    # at runtime), so the import is TYPE_CHECKING-only -- the shared writer must
    # not pull the OLD cell catalogue (retirement Phase 2).
    from subject_generator.cells import Cell

# Section 9 velocities: a bright lead over a softer follower, louder than the
# demo's humanisation anchor (VOICE_VELOCITIES) to set the clean cell pairs apart.
_CELL_PAIR_LEAD_VELOCITY: int = 84
_CELL_PAIR_FOLLOW_VELOCITY: int = 72
# Cap on rendered clean vertical cell pairs (section 9).
_MAX_CELL_PAIRS: int = 20


def _score_cell_pairs(*, tables: CellTables) -> list[tuple[int, int, int, Fraction]]:
    """Rank clean vertical cell pairs by total clean count (section 9 candidates)."""
    scored: list[tuple[int, int, int, Fraction]] = []
    for (ci, cj), elist in tables.vertical.items():
        if tables.cells[ci].intervals == tables.cells[cj].intervals:
            continue
        total_clean: int = sum(len(e.clean_offsets) for e in elist)
        best_off: Fraction | None = None
        for e in elist:
            if e.transposition == 0 and e.clean_offsets:
                best_off = sorted(e.clean_offsets)[0]
                break
        if best_off is None:
            for e in elist:
                if e.clean_offsets:
                    best_off = sorted(e.clean_offsets)[0]
                    break
        if best_off is None:
            continue
        shorter: Fraction = min(
            sum(tables.cells[ci].durations),
            sum(tables.cells[cj].durations),
        )
        if best_off > shorter / 2:
            continue
        scored.append((ci, cj, total_clean, best_off))
    scored.sort(key=lambda x: x[2], reverse=True)
    return scored


def _emit_cell_pairs(
    *,
    events: list[_Event], pair: GeneratedSubjectPair, brief: ResolvedBrief, key: str,
    pos: Fraction, gap: Fraction,
) -> Fraction:
    """Section 9: render the top clean vertical cell pairs, two voices each."""
    if (pair.cell_tables is not None
            and hasattr(pair.cell_tables, 'vertical')
            and len(pair.cell_tables.vertical) > 0):
        tables: CellTables = pair.cell_tables  # type: ignore[assignment]
        scored: list[tuple[int, int, int, Fraction]] = _score_cell_pairs(tables=tables)

        rendered: int = 0
        used_cells: set[int] = set()
        for ci, cj, _, best_offset in scored:
            if rendered >= _MAX_CELL_PAIRS:
                break
            if ci in used_cells and cj in used_cells:
                continue
            cell_a: Cell = tables.cells[ci]
            cell_b: Cell = tables.cells[cj]
            a_pls: list[int] = [0] + list(accumulate(cell_a.intervals))
            b_pls: list[int] = [0] + list(accumulate(cell_b.intervals))
            e0 = _add_voice(
                events=events, degrees=list(cell_a.degrees),
                durations=list(cell_a.durations), pitch_levels=a_pls,
                home_key=key, opening_degree=cell_a.degrees[0],
                opening_octave=brief.opening_octave,
                start=pos, channel=0, velocity=_CELL_PAIR_LEAD_VELOCITY,
            )
            e1 = _add_voice(
                events=events, degrees=list(cell_b.degrees),
                durations=list(cell_b.durations), pitch_levels=b_pls,
                home_key=key, opening_degree=cell_b.degrees[0],
                opening_octave=brief.opening_octave + CS1_OCTAVE_OFFSET,
                start=pos + best_offset, channel=1, velocity=_CELL_PAIR_FOLLOW_VELOCITY,
            )
            pos = max(e0, e1) + gap
            used_cells.add(ci)
            used_cells.add(cj)
            rendered += 1
    return pos
