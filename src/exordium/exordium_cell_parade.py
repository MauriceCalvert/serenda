"""Cell pair parade: render the top vertical cell pairs as two-voice clips. Split out
of ``exordium_writer`` (M008 size); ``_build_cell_parade_events`` is re-imported back
so the CLI and tests resolve it unchanged. The scoring is a pure pass; each pair is
rendered into a fresh event list and the caller extends the parade with it (byte-
identical to the former in-place append)."""
from __future__ import annotations

import logging
from fractions import Fraction
from itertools import accumulate
from typing import TYPE_CHECKING

from common.domain import CellTables, GeneratedSubjectPair, ResolvedBrief
from common.note_event import NoteEvent as _Event
from midi.subject_writer import _add_voice
from exordium.exordium_safe_octave import _find_safe_octave

if TYPE_CHECKING:
    # ``Cell`` (the OLD cell catalogue type) is used only in the annotations below, which
    # ``from __future__ import annotations`` keeps as strings -- so this demo renderer no longer
    # pulls the retired cell engine at runtime (retirement Phase 5). The parade is dormant: no
    # live path produces the ``cell_tables`` it renders.
    from subject_generator.cells import Cell

logger: logging.Logger = logging.getLogger(__name__)

# Cell parade settings.
CELL_PARADE_MAX_PAIRS: int = 100
CELL_PARADE_GAP: Fraction = Fraction(1)  # one whole-note gap between clips

_VOICE_A_VELOCITY: int = 84
_VOICE_B_VELOCITY: int = 72
_DEGREES_PER_OCTAVE: int = 7


def _score_cell_pairs(
    tables: CellTables,
) -> list[tuple[int, int, int, int, Fraction]]:
    """Rank the vertical cell pairs (highest total clean-offset count first).

    For each distinct-interval pair, prefer an entry that includes offset 0
    (simultaneous entry) and, among those, the one with the most clean offsets;
    fall back to a stretto offset only if no entry enters together. Returns
    ``(ci, cj, total_clean, best_trans, best_off)`` tuples, sorted by
    ``total_clean`` descending. Pure -- no caller state is touched."""
    scored: list[tuple[int, int, int, int, Fraction]] = []
    for (ci, cj), elist in tables.vertical.items():
        if tables.cells[ci].intervals == tables.cells[cj].intervals:
            continue
        total_clean: int = sum(len(e.clean_offsets) for e in elist)
        best_trans: int = 0
        best_off: Fraction = Fraction(0)
        best_count: int = 0
        zero: Fraction = Fraction(0)
        # Prefer entries that include offset 0 (simultaneous entry).
        # Among those, pick the one with the most clean offsets.
        # Fall back to stretto only if no entry has offset 0.
        for e in elist:
            has_zero: bool = zero in e.clean_offsets
            prev_has_zero: bool = best_off == zero and best_count > 0
            better: bool = (
                (has_zero and not prev_has_zero)
                or (has_zero == prev_has_zero and len(e.clean_offsets) > best_count)
            )
            if better:
                best_count = len(e.clean_offsets)
                best_trans = e.transposition
                best_off = zero if has_zero else sorted(e.clean_offsets)[0]
        scored.append((ci, cj, total_clean, best_trans, best_off))
    scored.sort(key=lambda x: x[2], reverse=True)
    return scored


def _render_cell_pair(
    cell_a: Cell,
    cell_b: Cell,
    best_trans: int,
    best_offset: Fraction,
    key: str,
    opening_octave: int,
    pos: Fraction,
) -> tuple[list[_Event], Fraction]:
    """Render one cell pair as a two-voice clip starting at *pos*: voice A at the
    brief's opening octave, voice B an octave down (dodged for collision, kept
    below voice A). Returns the clip's events (a fresh list) and the next clip
    position (last note end + one whole-note gap). Byte-identical to appending
    both voices in place -- ``_add_voice`` appends in the same order."""
    events: list[_Event] = []
    a_pls: list[int] = [0] + list(accumulate(cell_a.intervals))
    b_intervals: tuple[int, ...] = cell_b.intervals
    b_degrees: list[int] = [
        ((d - 1 + best_trans) % _DEGREES_PER_OCTAVE) + 1 for d in cell_b.degrees
    ]
    b_pls: list[int] = [0] + list(accumulate(b_intervals))
    e0: Fraction = _add_voice(
        events=events,
        degrees=list(cell_a.degrees),
        durations=list(cell_a.durations),
        pitch_levels=a_pls,
        home_key=key,
        opening_degree=cell_a.degrees[0],
        opening_octave=opening_octave,
        start=pos,
        channel=0,
        velocity=_VOICE_A_VELOCITY,
    )
    voice_a_events: list[_Event] = list(events)
    b_default_oct: int = opening_octave - 1
    b_oct: int = _find_safe_octave(
        degrees=b_degrees,
        pitch_levels=b_pls,
        durations=list(cell_b.durations),
        other_events=voice_a_events,
        home_key=key,
        default_octave=b_default_oct,
        start=pos + best_offset,
        voice_below=True,
    )
    e1: Fraction = _add_voice(
        events=events,
        degrees=b_degrees,
        durations=list(cell_b.durations),
        pitch_levels=b_pls,
        home_key=key,
        opening_degree=b_degrees[0],
        opening_octave=b_oct,
        start=pos + best_offset,
        channel=1,
        velocity=_VOICE_B_VELOCITY,
    )
    return events, max(e0, e1) + CELL_PARADE_GAP


def _warn_unpaired_cells(tables: CellTables, used_cells: set[int]) -> None:
    """Log a warning naming the cells that never entered a rendered pair."""
    all_ids: set[int] = set(range(len(tables.cells)))
    unpaired: set[int] = all_ids - used_cells
    if unpaired:
        logger.warning(
            "Cell parade: %d/%d cells unpaired: %s",
            len(unpaired), len(tables.cells), sorted(unpaired),
        )


def _build_cell_parade_events(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[_Event]:
    """Build event list for the cell pair parade: top N vertical pairs as two-voice clips."""
    assert pair.cell_tables is not None, "cell_tables required for cell parade"
    tables: CellTables = pair.cell_tables  # type: ignore[assignment]
    assert len(tables.vertical) > 0, "No vertical pairs in cell tables"
    key: str = pair.home_key
    events: list[_Event] = []
    scored: list[tuple[int, int, int, int, Fraction]] = _score_cell_pairs(tables=tables)
    pos: Fraction = Fraction(0)
    rendered: int = 0
    used_cells: set[int] = set()
    for ci, cj, _, best_trans, best_offset in scored:
        if rendered >= CELL_PARADE_MAX_PAIRS:
            break
        if ci in used_cells or cj in used_cells:
            continue
        clip: list[_Event]
        clip, pos = _render_cell_pair(
            cell_a=tables.cells[ci], cell_b=tables.cells[cj],
            best_trans=best_trans, best_offset=best_offset,
            key=key, opening_octave=brief.opening_octave, pos=pos,
        )
        events.extend(clip)
        used_cells.add(ci)
        used_cells.add(cj)
        rendered += 1
        logger.info(
            "Cell parade: pair [%d, %d] trans=%d offset=%s",
            ci, cj, best_trans, best_offset,
        )
    _warn_unpaired_cells(tables=tables, used_cells=used_cells)
    return events
