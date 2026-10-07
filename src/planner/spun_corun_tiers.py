"""The co-run's JUDGEMENT over one turn (stage A3b, `output/nvoice_parts/a3b/design.md` S3.4, S3.7), on the two
parts as they sound over the turn with the bar before it (the entry and every barline counted).

- The one HARD rule (`judge`): H2's ORDER -- the co-runner never sounds above its runner (his ruling 3, design S9).
- The COSTS, reported and traced, never refusing (out of the rut, 2026-10-07: each is a checker WARNING kind): H3 the
  checker's own D013 (`find_pair_parallels`), H2's unison (the two parts on one pitch, `voice_unison`), H4 fusion
  (`part_fusion_ruler`, a run of fused bars longer than the formation's `fusion_max_bars`). The solve already pays
  `d013` on every move it chooses (`spun_line_moves`); these are the turn's own reads of what it chose.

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


@dataclass(frozen=True)
class Judgement:
    """A solved turn judged: its one hard rule broken (`order`) or None, and its costs (`d013`, `unison`, `fusion`)."""
    hard: str | None
    costs: tuple[str, ...]


def judge(*, surface: TurnSurface, relations: PairRelations, fusion_max_bars: int) -> Judgement:
    """The turn's hard rule and its costs (module docstring)."""
    co, run = list(surface.corun), list(surface.runner)
    table: SliceTable = slice_table(notes=co + run, bar_lines=surface.bar_lines)
    gaps = [table.top(k, run[0].voice) - table.top(k, co[0].voice) for k in range(len(table.starts))
            if table.top(k, run[0].voice) is not None and table.top(k, co[0].voice) is not None]
    pair = tuple(sorted((co[0].voice, run[0].voice)))
    costs = tuple(name for name, hit in (
        ("d013", bool(find_pair_parallels(run, co, va=run[0].voice, vb=co[0].voice))), ("unison", 0 in gaps),
        ("fusion", bool(fusion_hits(table, [pair], relations, fusion_max_bars)))) if hit)
    return Judgement(hard="order" if any(g < 0 for g in gaps) else None, costs=costs)
