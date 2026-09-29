"""FUSION between two parts: two lines collapsing into one sound, bar by bar, told apart from crossing.

A pair is FUSED in a bar (`docs/Tier4_Specs/nvoice_parts_census.md` S4) when all four hold: both sound for
>= `fused_coverage_min` of the bar; >= `fused_sync_min` of the union of their in-bar onsets are common;
they stay within `proximity_semitones` throughout the time both sound; and where both move at a common
onset they move the same way in >= `fused_semblant_min` of cases (no common move fails it). These are
the note-level conditions under which two same-timbre lines stop being two: synchrony, proximity and
semblant motion. A FUSED SPAN is a run of fused bars; a span of >= `sustained_fusion_bars` is the
"bars on end" the ruling forbids.

Proximity alone is NOT fusion: two trebles an octave apart or less, in independent rhythm, are the
trio sonata's ordinary state, and `recorder_trio`'s refused 0.875 within-octave share is measured
beside this, in `nvoice_parts_pairs`, so the two can be read against each other.

A DOUBLED bar is not a fused one (definitions S9, revised after the first census run): where both parts
cover the bar and sound the same pitch class for >= `doubling_pc_share` of the time both sound, the two
are one line on two instruments -- a colla-parte unison or octave, orchestration -- not two lines
collapsing into one. It is counted apart, and never enters a fused span.
"""
from __future__ import annotations

import bisect
from dataclasses import dataclass

from nvoice_formation import CensusParams
from nvoice_parts_piece import PartsPiece
from nvoice_settings import EPS, PITCH_CLASSES
from nvoice_voice_bar import Stream


@dataclass(frozen=True)
class FusionStats:
    eligible_bars: int           # bars in which both parts sound for the coverage minimum
    fused_bars: int
    doubled_bars: int            # eligible bars in which the two sound one pitch class: one line, not fused
    spans: tuple[int, ...]       # lengths of runs of consecutive fused bars


def _tops(stream: Stream) -> dict[float, int]:
    out: dict[float, int] = {}
    for n in stream.notes:
        out[n.off] = max(out.get(n.off, -1), n.pitch)
    return out


def _semblant(on_a: list[float], on_b: list[float], tops: tuple[dict[float, int], dict[float, int]],
              streams: tuple[Stream, Stream], p: CensusParams) -> bool:
    same = moves = 0
    for t in on_a:
        match = next((u for u in on_b if abs(t - u) <= p.coincidence_tolerance), None)
        if match is None:
            continue
        ia = bisect.bisect_left(streams[0].onsets, t - EPS)
        ib = bisect.bisect_left(streams[1].onsets, match - EPS)
        if ia == 0 or ib == 0:
            continue
        da = tops[0][t] - tops[0][streams[0].onsets[ia - 1]]
        db = tops[1][match] - tops[1][streams[1].onsets[ib - 1]]
        if da and db:
            moves += 1
            same += (da > 0) == (db > 0)
    return moves > 0 and same >= p.fused_semblant_min * moves


_NOT_ELIGIBLE, _APART, _FUSED, _DOUBLED = "not eligible", "apart", "fused", "doubled"


def _fused(piece: PartsPiece, a: int, b: int, bar: int, tops: tuple[dict[float, int], dict[float, int]],
           p: CensusParams) -> str:
    """What one bar is for the pair: not eligible, apart, fused, or doubled."""
    lo, hi = bisect.bisect_left(piece.bars, bar), bisect.bisect_right(piece.bars, bar)
    cover = [sum(piece.weights[k] for k in range(lo, hi) if piece.pitch[k][x] is not None) / piece.bar_len(bar)
             for x in (a, b)]
    if min(cover) < p.fused_coverage_min - EPS:
        return _NOT_ELIGIBLE
    both = [k for k in range(lo, hi) if piece.pitch[k][a] is not None and piece.pitch[k][b] is not None]
    both_time = sum(piece.weights[k] for k in both)
    same_class = sum(piece.weights[k] for k in both if (piece.pitch[k][a] - piece.pitch[k][b]) % PITCH_CLASSES == 0)
    if both_time and same_class / both_time >= p.doubling_pc_share - EPS:
        return _DOUBLED
    if any(abs(piece.pitch[k][a] - piece.pitch[k][b]) > p.proximity_semitones for k in both):
        return _APART
    start, end = piece.bar_start(bar), piece.bar_start(bar + 1)
    streams = (piece.streams[a], piece.streams[b])
    on = [[t for t in s.onsets if start - EPS <= t < end - EPS] for s in streams]
    common = sum(1 for t in on[0] if any(abs(t - u) <= p.coincidence_tolerance for u in on[1]))
    union = len(on[0]) + len(on[1]) - common
    if not union or common < p.fused_sync_min * union:
        return _APART
    return _FUSED if _semblant(on[0], on[1], tops, streams, p) else _APART


def fusion_rows(piece: PartsPiece, a: int, b: int, p: CensusParams) -> tuple[str, ...]:
    """What every bar is for the pair (a, b): not eligible, apart, fused, or doubled -- the per-bar classification
    `fusion_stats` counts, and the one the part-kinds calibration compares the checker's ruler with."""
    tops = (_tops(piece.streams[a]), _tops(piece.streams[b]))
    return tuple(_fused(piece, a, b, bar, tops, p) for bar in range(piece.n_bars))


def fusion_stats(piece: PartsPiece, a: int, b: int, p: CensusParams) -> FusionStats:
    rows = list(fusion_rows(piece, a, b, p))
    spans, run = [], 0
    for kind in rows + [_NOT_ELIGIBLE]:
        if kind == _FUSED:
            run += 1
            continue
        spans, run = (spans + [run], 0) if run else (spans, 0)
    return FusionStats(sum(1 for k in rows if k != _NOT_ELIGIBLE), rows.count(_FUSED), rows.count(_DOUBLED), tuple(spans))
