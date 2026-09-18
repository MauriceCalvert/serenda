"""An N-voice movement as the S0 tools read it: voices in RANK order, and a bar table.

Rank is by duration-weighted bar median, recomputed per bar, so `bar_ranks` says who was on top in
each bar and `voices` is the movement's settled order. `tActuator.ordinal` is MIDI order and NOT
register (CLAUDE.md), which is exactly why the rank is measured rather than assumed.
"""
from __future__ import annotations

import bisect
import math
import statistics
from dataclasses import dataclass
from typing import Sequence

from nvoice_bar_role import ROLE_TACET
from nvoice_movement_key import MovementKey
from nvoice_voice_bar import Note, Stream, VoiceBar, currency_unit, sounding, voice_bars
from nvoice_settings import EPS


def _bar_ranks(table: Sequence[Sequence[VoiceBar]]) -> list[list[int]]:
    """[bar][voice] -> rank (0 = top) by weighted bar median; a tacet voice keeps its last, else next, median."""
    voices = len(table[0])
    keys: list[list[float | None]] = [[None] * voices for _ in table]
    for v in range(voices):
        last: float | None = None
        for b, row in enumerate(table):
            last = row[v].median if row[v].median is not None and row[v].onset_role != ROLE_TACET else last
            keys[b][v] = last
        following: float | None = None
        for b in reversed(range(len(table))):
            cell = table[b][v]
            following = cell.median if cell.median is not None and cell.onset_role != ROLE_TACET else following
            keys[b][v] = following if keys[b][v] is None else keys[b][v]
    ranks = []
    for b in range(len(table)):
        order = sorted(range(voices), key=lambda v: (-(keys[b][v] if keys[b][v] is not None else -999), v))
        ranks.append([order.index(v) for v in range(voices)])
    return ranks

@dataclass(frozen=True)
class NVoicePiece:
    """A selected movement in the one geometry. Every per-voice sequence is in RANK order (0 = top)."""
    key: MovementKey
    movement_id: int
    family: str
    time_num: int
    time_den: int
    bar_len: float
    unit: float
    n_bars: int
    voices: tuple[Stream, ...]
    bars: tuple[tuple[VoiceBar, ...], ...]    # [bar index][rank]; bar index i is bar i+1
    bar_ranks: tuple[tuple[int, ...], ...]    # [bar index][rank] -> that voice's rank by bar median

    def bar_span(self, bar_index: int) -> tuple[float, float]:
        assert 0 <= bar_index < self.n_bars, f"{self.key.label}: bar index {bar_index} outside 0..{self.n_bars - 1}"
        return bar_index * self.bar_len, (bar_index + 1) * self.bar_len

    def runners(self, bar_index: int) -> tuple[int, ...]:
        """Ranks carrying an R1 runner in the bar."""
        return tuple(r for r, cell in enumerate(self.bars[bar_index]) if cell.runner)

    def lone_runner(self, bar_index: int) -> int | None:
        found = self.runners(bar_index)
        return found[0] if len(found) == 1 else None

    def sounding_at(self, rank: int, t: float) -> Note | None:
        return sounding(self.voices[rank], t)

    def attack_at(self, rank: int, t: float, late_tolerance: float = 0.0) -> bool:
        """An onset at t, or at most `late_tolerance` whole notes after it (inclusive)."""
        onsets = self.voices[rank].onsets
        i = bisect.bisect_left(onsets, t - EPS)
        return i < len(onsets) and onsets[i] < t + late_tolerance + EPS

def _assemble(key: MovementKey, movement_id: int, family: str, metre: tuple[int, int],
              streams: Sequence[Stream]) -> tuple[NVoicePiece, list[list[VoiceBar]], list[list[int]]]:
    """The piece in rank order, plus its bar table and ranks in STREAM order (the selection reads those)."""
    num, den = metre
    bar_len = num / den
    unit = currency_unit(streams)
    last = max(n.off for s in streams for n in s.notes)
    n_bars = int(math.floor(last / bar_len + EPS)) + 1
    columns = [voice_bars(s, bar_len, n_bars, unit) for s in streams]
    table = [[columns[v][b] for v in range(len(streams))] for b in range(n_bars)]
    ranks = _bar_ranks(table)
    order = sorted(range(len(streams)), key=lambda v: -statistics.median(n.pitch for n in streams[v].notes))
    piece = NVoicePiece(key=key, movement_id=movement_id, family=family, time_num=num, time_den=den,
                        bar_len=bar_len, unit=unit, n_bars=n_bars, voices=tuple(streams[v] for v in order),
                        bars=tuple(tuple(row[v] for v in order) for row in table),
                        bar_ranks=tuple(tuple(row[v] for v in order) for row in ranks))
    return piece, table, ranks
