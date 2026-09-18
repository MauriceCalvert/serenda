"""Merging organ REGISTRATION doublings: one line sounded at 16'/8'/4' on several actuators.

This collapses copies of one line; it never divides one (selection, never separation). Two actuators
are one line when they agree on almost every onset tick at a single multiple-of-12 offset.

Monophony is judged over the BODY: the last two bars are left out, because a final chord is not
evidence that a line is polyphonic.
"""
from __future__ import annotations

import collections
import statistics

from dataclasses import dataclass
from typing import Mapping, Sequence

from nvoice_stream_read import TickNote
from nvoice_settings import LINES, OCTAVE


# --- LINES family gates (N=4 today; the count comes from the population, never from here) -----------
DOUBLING_COUNT_SLACK = LINES.gate("doubling_count_slack")
DOUBLING_ONSET_MATCH_MIN = LINES.gate("doubling_onset_match_min")
DOUBLING_INTERVAL_MATCH_MIN = LINES.gate("doubling_interval_match_min")
LINE_OVERLAP_SLACK_DIVISOR = LINES.gate("line_overlap_slack_divisor")
LINE_BODY_TAIL = LINES.gate("line_body_tail")


def doubling_groups(actuators: Mapping[int, Sequence[TickNote]]) -> list[list[int]]:
    """Actuators that are ONE line at octave registrations: same onset ticks (>= 98%), one multiple-of-12 offset (>= 95%)."""
    ids = list(actuators)
    parent = {a: a for a in ids}

    def root(a: int) -> int:
        while parent[a] != a:
            a = parent[a]
        return a

    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if not _same_line(actuators[a], actuators[b]):
                continue
            parent[root(b)] = root(a)
    groups: dict[int, list[int]] = collections.defaultdict(list)
    for a in ids:
        groups[root(a)].append(a)
    return list(groups.values())

def _same_line(na: Sequence[TickNote], nb: Sequence[TickNote]) -> bool:
    longest = max(len(na), len(nb))
    if abs(len(na) - len(nb)) > DOUBLING_COUNT_SLACK * longest:
        return False
    first: dict[int, int] = {}
    for n in na:
        first.setdefault(n.onset_tick, n.pitch)
    matched = [(first[n.onset_tick], n.pitch) for n in nb if n.onset_tick in first]
    if not matched or len(matched) < DOUBLING_ONSET_MATCH_MIN * longest:
        return False
    interval, count = collections.Counter(a - b for a, b in matched).most_common(1)[0]
    return interval % OCTAVE == 0 and count >= DOUBLING_INTERVAL_MATCH_MIN * len(matched)

def line_monophony(rows: Sequence[TickNote], ppq: int, last_bar: int) -> tuple[float, float]:
    """(chord share, overlap share) over the body (the last two bars left out when any body remains)."""
    body = [r for r in rows if r.bar is not None and r.bar < last_bar - LINE_BODY_TAIL] or list(rows)
    releases: dict[int, list[int]] = collections.defaultdict(list)
    for r in body:
        releases[r.onset_tick].append(r.release_tick)
    chord = sum(len(v) for v in releases.values() if len(v) > 1) / len(body)
    onsets = list(releases)
    slack = ppq / LINE_OVERLAP_SLACK_DIVISOR
    over = sum(1 for a, b in zip(onsets, onsets[1:]) if max(releases[a]) > b + slack) / max(1, len(onsets) - 1)
    return chord, over

@dataclass(frozen=True)
class _Line:
    source: int
    copies: int
    rows: tuple[TickNote, ...]
    median: float
    chord: float
    over: float

def _lines(actuators: Sequence[tuple[int, list[TickNote]]], ppq: int, last_bar: int) -> list[_Line]:
    by_source = {o: rows for o, rows in actuators}
    medians = {o: statistics.median(r.pitch for r in rows) for o, rows in actuators}
    groups = doubling_groups(by_source)
    singles = [medians[g[0]] for g in groups if len(g) == 1] or list(medians.values())
    reference = statistics.median(singles)
    out = []
    for g in groups:
        pick = min(g, key=lambda o: abs(medians[o] - reference))
        chord, over = line_monophony(by_source[pick], ppq, last_bar)
        out.append(_Line(pick, len(g), tuple(by_source[pick]), medians[pick], chord, over))
    return out





