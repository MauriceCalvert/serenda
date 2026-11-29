"""The line census: what each merged line does in each bar, on its own slice grid.

Its own reading, deliberately: the LINES family was measured under this per-bar test, so it keeps its
own fast-IOI, held and tacet thresholds rather than borrowing the STREAMS bar-role reading. The trust
gate on top -- rank stability, slice crossing, full bars -- is what makes a movement's line order
worth a table.
"""
from __future__ import annotations

import bisect
import collections
import math
import statistics
from dataclasses import dataclass
from typing import Mapping, Sequence

from nvoice_bar_role import ROLE_COMPANION, ROLE_HELD, ROLE_RUNNER, ROLE_TACET, SIXTEENTH
from nvoice_line_merge import _Line
from nvoice_stream_read import TickNote
from nvoice_settings import EPS, LINES, QUARTERS_PER_WHOLE


CENSUS_SLICE_GRID = LINES.gate("census_slice_grid")
CENSUS_RUNNER_FAST_MIN = LINES.gate("census_runner_fast_min")
CENSUS_HELD_COVERAGE_MIN = LINES.gate("census_held_coverage_min")
CENSUS_TACET_ONE_ONSET_COVERAGE = LINES.gate("census_tacet_one_onset_coverage")
CENSUS_TACET_COVERAGE = LINES.gate("census_tacet_coverage")


@dataclass(frozen=True)
class _CensusNote:
    on: float
    end: float
    pitch: int
    bar: int | None
    ioi: float

def _collapse(line: _Line) -> list[TickNote]:
    """One note per onset tick: the one nearest the line's median (first on a tie)."""
    by_tick: dict[int, list[TickNote]] = collections.defaultdict(list)
    for r in line.rows:
        by_tick[r.onset_tick].append(r)
    return [min(v, key=lambda r: abs(r.pitch - line.median)) for v in by_tick.values()]

def _census_notes(seq: Sequence[TickNote], ppq: int) -> list[_CensusNote]:
    whole = QUARTERS_PER_WHOLE * ppq
    out = []
    for i, r in enumerate(seq):
        following = seq[i + 1].onset_tick if i + 1 < len(seq) else None
        stop = min(r.release_tick, following) if following is not None else r.release_tick
        ioi = ((following if following is not None else r.release_tick) - r.onset_tick) / whole
        out.append(_CensusNote(r.offset, r.offset + max(stop - r.onset_tick, 1) / whole, r.pitch, r.bar, ioi))
    return out

def census_role(fast: float, onset_count: int, coverage: float) -> str:
    """The census trust gate's own per-bar test (v4_permovement.role): a selection statistic, not a texture role."""
    if fast >= CENSUS_RUNNER_FAST_MIN:
        return ROLE_RUNNER
    if onset_count <= 1 and coverage >= CENSUS_HELD_COVERAGE_MIN:
        return ROLE_HELD
    if (onset_count <= 1 and coverage < CENSUS_TACET_ONE_ONSET_COVERAGE) or coverage < CENSUS_TACET_COVERAGE:
        return ROLE_TACET
    return ROLE_COMPANION

@dataclass(frozen=True)
class _CensusBuckets:
    by_bar: Mapping[int, Sequence[_CensusNote]]      # the stored 1-based bar column
    spanning: Mapping[int, Sequence[_CensusNote]]    # every 1-based bar a note may overlap (filtered exactly later)

def _census_buckets(line: Sequence[_CensusNote], bar_len: float) -> _CensusBuckets:
    by_bar: dict[int, list[_CensusNote]] = collections.defaultdict(list)
    spanning: dict[int, list[_CensusNote]] = collections.defaultdict(list)
    for n in line:
        if n.bar is not None:
            by_bar[n.bar].append(n)
        for b in range(int(math.floor(n.on / bar_len - EPS)) + 1, int(math.floor(n.end / bar_len + EPS)) + 2):
            spanning[b].append(n)
    return _CensusBuckets(by_bar=by_bar, spanning=spanning)

def _census_bar(line: _CensusBuckets, b: int, bar_len: float) -> tuple[str, float | None]:
    start, end = (b - 1) * bar_len, b * bar_len
    inside = line.by_bar.get(b, ())
    sounding_ = [n for n in line.spanning.get(b, ()) if n.on < end - EPS and n.end > start + EPS]
    coverage = sum(min(n.end, end) - max(n.on, start) for n in sounding_) / bar_len
    fast = sum(min(n.ioi, end - n.on) for n in inside if n.ioi <= SIXTEENTH + EPS) / bar_len
    median = statistics.median(n.pitch for n in sounding_) if sounding_ else None
    return census_role(fast, len(inside), coverage), median

def _census_crossing(lines: Sequence[Sequence[_CensusNote]]) -> float:
    starts = [[n.on for n in line] for line in lines]
    grid = sorted({round(n.on * CENSUS_SLICE_GRID) for line in lines for n in line})
    slices = crossed = 0
    for g in grid:
        t = g / CENSUS_SLICE_GRID
        found = [bisect.bisect_right(s, t + EPS) - 1 for s in starts]
        pitches = [line[i].pitch if i >= 0 and line[i].end > t + EPS else None for line, i in zip(lines, found)]
        if None in pitches:
            continue
        slices += 1
        crossed += any(pitches[j] < pitches[j + 1] for j in range(len(pitches) - 1))
    return crossed / max(1, slices)

def census_trust(lines: Sequence[Sequence[_CensusNote]], bar_len: float) -> tuple[int, list[float], float, float]:
    """(full bars, rank stability per line, one-runner share of full bars, slice crossing share); lines top first."""
    n_bars = max(n.bar for line in lines for n in line if n.bar is not None)
    buckets = [_census_buckets(line, bar_len) for line in lines]
    cells = [[_census_bar(bucket, b, bar_len) for bucket in buckets] for b in range(1, n_bars + 1)]
    full = [row for row in cells if all(role != ROLE_TACET for role, _ in row)]
    stable = [0] * len(lines)
    for row in full:
        order = sorted(range(len(lines)), key=lambda j: -row[j][1])
        for position, j in enumerate(order):
            stable[j] += position == j
    one = sum(1 for row in full if sum(role == ROLE_RUNNER for role, _ in row) == 1)
    return (len(full), [s / max(1, len(full)) for s in stable], one / max(1, len(full)),
            _census_crossing(lines))





