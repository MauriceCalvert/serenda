"""ONE GEOMETRY: a note, a stream of them, and one voice's reading of one bar.

Onsets come from `tNote.Offset`; a note's sounding end is min(onset + gate, the stream's next onset),
so a gate that runs past the next onset is truncated rather than overlapping. A bar is
floor(Offset / bar length), 0-based, so `bars[i]` is bar i+1.

`duration` is the inter-onset interval and `release_tick` is a MIDI gate time, never notation
(CLAUDE.md): a held note in a polyphonic stream gets a truncated IOI, which is what `MIN_GATE` floors.
"""
from __future__ import annotations

import bisect
import collections
import math
from dataclasses import dataclass
from typing import Sequence

from nvoice_bar_role import CURRENCY_IOI_MAX, bar_role, onset_role, runner_r1
from nvoice_settings import EPS, ONSET_DECIMALS


@dataclass(frozen=True)
class Note:
    off: float     # whole notes from the movement start (tNote.Offset)
    end: float     # sounding end: min(onset + gate, next onset of the stream)
    pitch: int

@dataclass(frozen=True)
class Stream:
    """One voice: an actuator (STREAMS) or a merged line (LINES). `source` is the actuator ORDINAL (MIDI order, not register)."""
    source: int
    notes: tuple[Note, ...]         # sorted (off, -pitch)
    onsets: tuple[float, ...]       # distinct onsets, ascending
    chord_share: float
    overlap_share: float
    copies: int = 1                 # doubling actuators merged into this line (LINES4)

@dataclass(frozen=True)
class VoiceBar:
    onsets: tuple[float, ...]       # onsets inside the bar (absolute whole notes)
    pitches: tuple[int, ...]        # the highest pitch at each onset
    coverage: float                 # share of the bar in which the voice sounds
    median: float | None            # duration-weighted median of what sounds in the bar
    lo: int | None                  # lowest pitch sounding in the bar
    hi: int | None                  # highest pitch sounding in the bar
    unit_share: float               # share of in-bar IOIs at the movement's currency unit
    onset_role: str                 # revision-2 onset role: R / C / H / T
    runner: bool                    # R1: 16th time-coverage >= half the bar
    role: str                       # R (R1) / R' / C / H / T

def _weighted_median(pairs: Sequence[tuple[int, float]]) -> float:
    ordered = sorted(pairs)
    total = sum(w for _, w in ordered)
    acc = 0.0
    for value, weight in ordered:
        acc += weight
        if acc >= total / 2 - EPS:
            return value
    return ordered[-1][0]

def _voice_bar(notes: Sequence[Note], start: float, end: float, unit: float, slots: float) -> VoiceBar:
    sounding = [n for n in notes if n.end > start + EPS and n.off < end - EPS]
    top: dict[float, int] = {}
    for n in (n for n in sounding if n.off >= start - EPS):
        top[round(n.off, ONSET_DECIMALS)] = max(top.get(round(n.off, ONSET_DECIMALS), -1), n.pitch)
    onsets = sorted(top)
    covered, cursor = 0.0, start
    for a, z in sorted((max(n.off, start), min(n.end, end)) for n in sounding):
        a = max(a, cursor)
        covered, cursor = (covered + z - a, z) if z > a else (covered, cursor)
    coverage = covered / (end - start)
    weights = [(n.pitch, min(n.end, end) - max(n.off, start)) for n in sounding]
    median = _weighted_median([p for p in weights if p[1] > 0]) if sounding else None
    iois = [b - a for a, b in zip(onsets, onsets[1:])]
    unit_share = sum(1 for x in iois if x <= unit + EPS) / len(iois) if len(onsets) >= 2 else 0.0
    role0 = onset_role(len(onsets), coverage, unit_share, slots)
    runner = runner_r1(onsets, start, end)
    return VoiceBar(onsets=tuple(onsets), pitches=tuple(top[o] for o in onsets), coverage=coverage, median=median,
                    lo=min(n.pitch for n in sounding) if sounding else None,
                    hi=max(n.pitch for n in sounding) if sounding else None,
                    unit_share=unit_share, onset_role=role0, runner=runner, role=bar_role(role0, runner))

def voice_bars(stream: Stream, bar_len: float, n_bars: int, unit: float) -> list[VoiceBar]:
    by_bar: dict[int, list[Note]] = collections.defaultdict(list)
    for n in stream.notes:
        first = int(math.floor(n.off / bar_len + EPS))
        last = int(math.floor((n.end - EPS) / bar_len + EPS))
        for b in range(first, last + 1):
            by_bar[b].append(n)
    slots = bar_len / unit
    return [_voice_bar(by_bar.get(b, []), b * bar_len, (b + 1) * bar_len, unit, slots) for b in range(n_bars)]

def sounding(stream: Stream, t: float) -> Note | None:
    """The highest note of the latest onset at or before t, if it still sounds at t."""
    j = bisect.bisect_right(stream.notes, t + EPS, key=lambda n: n.off) - 1
    group = []
    while j >= 0 and (not group or abs(stream.notes[j].off - group[0].off) < EPS):
        group.append(stream.notes[j])
        j -= 1
    live = [n for n in group if n.end > t + EPS]
    return max(live, key=lambda n: n.pitch) if live else None


def currency_unit(streams: Sequence[Stream]) -> float:
    """The modal inter-onset interval no longer than a quarter, pooled over the streams (count, then length)."""
    iois = collections.Counter(round(b - a, ONSET_DECIMALS) for s in streams for a, b in zip(s.onsets, s.onsets[1:]))
    candidates = [(count, ioi) for ioi, count in iois.items() if 0 < ioi <= CURRENCY_IOI_MAX + EPS]
    assert candidates, "currency_unit: no inter-onset interval <= a quarter in any stream; not a figural texture"
    return max(candidates)[1]
