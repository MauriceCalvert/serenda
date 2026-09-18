"""The STREAMS family: one actuator is one voice.

SELECTION, NEVER SEPARATION (planner_authority_rejected.md sec 4): a movement enters a population only
when each of its streams is already one voice. Nothing here splits a stream.

A movement is read AT a voice count, so one with another live count is refused at this N and is a
candidate at its own. The gates -- chord share, gate overlap, stray share, rank stability, adjacent
median gap, crossing -- are `data/selection/families.yaml`, and so is what makes a SOURCE refused.
"""
from __future__ import annotations

import collections
import sqlite3
import statistics
from typing import Sequence

from nvoice_bar_role import ROLE_TACET, onset16_runner
from nvoice_movement_key import BWV, MovementKey, resolve
from nvoice_bar_clock import REASON_UNBARRED, assert_bar_clock, metre_change_reason
from nvoice_piece import NVoicePiece, _assemble
from nvoice_stream_read import _meta, read_actuators, stream_of
from nvoice_voice_bar import Stream, VoiceBar, sounding
from nvoice_verdict import Verdict, _verdict
from nvoice_settings import DUPLICATE_SOURCES, FAMILY_STREAMS, POPULATION_DATA, STREAMS, numbers_of


# --- STREAMS family gates (N=2, N=3) ---------------------------------------------------------------
LIVE_STREAM_SHARE = STREAMS.gate("live_stream_share")
STREAM_CHORD_MAX = STREAMS.gate("chord_max")
STREAM_OVERLAP_MAX = STREAMS.gate("overlap_max")
STRAY_SHARE_MAX = STREAMS.gate("stray_share_max")
RANK_STABILITY_MIN = STREAMS.gate("rank_stability_min")
ADJACENT_MEDIAN_MIN = STREAMS.gate("adjacent_median_min")
CROSSING_MAX = STREAMS.gate("crossing_max")


def _stability(table: Sequence[Sequence[VoiceBar]], ranks: Sequence[Sequence[int]]) -> tuple[list[float], list[int]]:
    """Per stream: share of full bars at its modal rank, and that modal rank."""
    voices = len(table[0])
    full = [b for b, row in enumerate(table) if all(c.onset_role != ROLE_TACET for c in row)]
    shares, modal = [], []
    for v in range(voices):
        counts = collections.Counter(ranks[b][v] for b in full)
        rank, count = counts.most_common(1)[0] if counts else (v, 0)
        shares.append(count / max(1, len(full)))
        modal.append(rank)
    return shares, modal

def _crossing(upper: Stream, lower: Stream) -> float:
    """Share of the pair's onsets at which the upper stream sounds below the lower one."""
    both = crossed = 0
    for t in sorted(set(upper.onsets) | set(lower.onsets)):
        a, b = sounding(upper, t), sounding(lower, t)
        both += a is not None and b is not None
        crossed += a is not None and b is not None and a.pitch < b.pitch
    return crossed / max(1, both)

def _source_reasons(key: MovementKey, streams: Sequence[Stream], stray: float, overlap_max: float) -> list[str]:
    """Why this movement's SOURCE is refused, before any texture is read. What counts as a refused
    source -- the duplicate encodings and the number sets -- is `data/selection/populations.yaml`."""
    duplicate = STREAMS.reject_duplicate_sources and key in DUPLICATE_SOURCES
    reasons = [DUPLICATE_SOURCES[key]] if duplicate else []
    reasons += [POPULATION_DATA.number_sets[n].reject_reason for n in STREAMS.reject_number_sets
                if key.catalog == BWV and key.number in numbers_of(n)]
    for s in streams:
        reasons += [f"actuator {s.source} chordal {s.chord_share:.2f}"] if s.chord_share > STREAM_CHORD_MAX else []
        reasons += [f"actuator {s.source} overlapping {s.overlap_share:.2f}"] if s.overlap_share > overlap_max else []
    return reasons + ([f"stray share {stray:.2f}"] if stray > STRAY_SHARE_MAX else [])

def _texture_reasons(streams: Sequence[Stream], table: Sequence[Sequence[VoiceBar]],
                     ranks: Sequence[Sequence[int]]) -> list[str]:
    shares, modal = _stability(table, ranks)
    reasons = [f"rank-unstable {[round(s, 2) for s in shares]}"] if min(shares) < RANK_STABILITY_MIN else []
    reasons += [f"modal ranks collide {modal}"] if len(set(modal)) < len(streams) else []
    order = sorted(range(len(streams)), key=lambda v: -statistics.median(n.pitch for n in streams[v].notes))
    medians = [statistics.median(n.pitch for n in streams[v].notes) for v in order]
    reasons += ([f"adjacent medians within {ADJACENT_MEDIAN_MIN} st {medians}"]
                if any(medians[r] - medians[r + 1] < ADJACENT_MEDIAN_MIN for r in range(len(order) - 1)) else [])
    crossing = [_crossing(streams[order[r]], streams[order[r + 1]]) for r in range(len(order) - 1)]
    return reasons + ([f"crossing > {CROSSING_MAX} {[round(x, 3) for x in crossing]}"]
                      if any(x > CROSSING_MAX for x in crossing) else [])

def select_streams(conn: sqlite3.Connection, key: MovementKey, voices: int, *,
                   overlap_max: float = STREAM_OVERLAP_MAX) -> tuple[Verdict, NVoicePiece | None]:
    """STREAMS family (N=2, N=3). The piece is returned only when the movement is accepted."""
    movement_id = resolve(conn, [key])[key]
    num, den, ppq, genre = _meta(conn, movement_id)
    actuators = read_actuators(conn, movement_id)
    total = sum(len(rows) for _, rows in actuators)
    assert total, f"{key.label}: no notes"
    live = [stream_of(o, rows, ppq) for o, rows in actuators if len(rows) >= LIVE_STREAM_SHARE * total]
    stray = sum(len(rows) for _, rows in actuators if len(rows) < LIVE_STREAM_SHARE * total) / total
    metre = f"{num}/{den}"
    if len(live) != voices:
        return _verdict(key, movement_id, FAMILY_STREAMS, len(live), metre, genre, [f"{len(live)} live streams"]), None
    rows = [r for _, actuator_rows in actuators for r in actuator_rows]
    if num is None or any(r.bar is None for r in rows):
        return _verdict(key, movement_id, FAMILY_STREAMS, len(live), metre, genre, [REASON_UNBARRED]), None
    change = metre_change_reason(conn, movement_id)
    if change is not None:
        return _verdict(key, movement_id, FAMILY_STREAMS, len(live), metre, genre, [change]), None
    assert_bar_clock(key, rows, num / den)
    piece, table, ranks = _assemble(key, movement_id, FAMILY_STREAMS, (num, den), live)
    reasons = _source_reasons(key, live, stray, overlap_max) + _texture_reasons(live, table, ranks)
    stats = {"n_bars": piece.n_bars,
             "full_share": sum(1 for row in table if all(c.onset_role != ROLE_TACET for c in row)) / piece.n_bars,
             "runner_share": sum(1 for row in table if any(c.runner for c in row)) / piece.n_bars,
             "onset16_runner_share": sum(1 for row in table if any(onset16_runner(c.onsets, piece.bar_len) for c in row))
             / piece.n_bars}
    verdict = _verdict(key, movement_id, FAMILY_STREAMS, len(live), metre, genre, reasons, **stats)
    return verdict, (piece if verdict.accepted else None)







