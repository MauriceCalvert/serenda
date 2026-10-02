"""The co-run's VETOES over one turn (stage A3b, `output/nvoice_parts/a3b/design.md` S3.4, S3.7): what vetoes a
candidate derivation, judged on the two parts as they sound over the turn with the bar before it (the entry and every
barline counted). Revision 3's turn PRICES are retired: since A3b.2 the candidates are SOLVED and the cheapest by the
summed solve cost is kept (`planner.spun_corun_plan`, design revision 4.1 F7).

- VETOES, in order (`first_veto`): H3 the checker's own D013 (`find_pair_parallels`); H2 the order row and the unison
  (the co-runner sounds strictly below its runner wherever both sound, L004); H4 fusion (`part_fusion_ruler`, a run of
  fused bars longer than the formation's `fusion_max_bars`).

Pure functions of the notes handed in: the caller builds the surface (the co-run's solved notes, the predecessor's
close first; the runner's planned notes), so nothing here can choose an octave.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from checker.part_fusion_ruler import fusion_hits
from checker.part_slices import SliceTable, slice_table
from checker.piece_checker_parallels import find_pair_parallels
from common.domain import Note
from common.pair_relations_load import PairRelations



@dataclass(frozen=True)
class TurnSurface:
    corun: tuple[Note, ...]          # the co-runner's notes: the predecessor's close (if any), then the turn
    runner: tuple[Note, ...]         # the runner's planned notes over the bar before and the turn
    metre: tuple[int, int]
    bar_lines: tuple[Fraction, ...]  # the bar before's start, each turn bar's start, then the turn's end

    def __post_init__(self) -> None:
        voices = ({n.voice for n in self.corun}, {n.voice for n in self.runner})
        assert len(voices[0]) == len(voices[1]) == 1 and voices[0] != voices[1], (
            f"turn surface: the co-run and the runner are two parts, one voice each (got {voices})")


def first_veto(*, surface: TurnSurface, relations: PairRelations, fusion_max_bars: int) -> str | None:
    """The first veto a candidate's surface meets (H3, H2, H4), or None."""
    co, run = list(surface.corun), list(surface.runner)
    if find_pair_parallels(run, co, va=run[0].voice, vb=co[0].voice):
        return "d013"
    table: SliceTable = slice_table(notes=co + run, bar_lines=surface.bar_lines)
    gaps = [table.top(k, run[0].voice) - table.top(k, co[0].voice) for k in range(len(table.starts))
            if table.top(k, run[0].voice) is not None and table.top(k, co[0].voice) is not None]
    if any(g <= 0 for g in gaps):
        return "unison" if 0 in gaps else "order"
    pair = tuple(sorted((co[0].voice, run[0].voice)))
    return "fusion" if fusion_hits(table, [pair], relations, fusion_max_bars) else None
