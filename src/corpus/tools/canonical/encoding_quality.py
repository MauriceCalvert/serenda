"""Phase 5 (spec S6/S8): the per-encoding quality vector, stamped.

Every column is measured over the encoding's window; `gate_constant` is the one
per-SOURCE fact, written identically onto each of that source's encodings (invariant
S10.6 gates the agreement). `nonbinary_durations` is a diagnostic and is never
ranked: a movement legitimately written in even values scores 0, so ranking on it
would prefer the wrong encoding of simple movements (spec S6).
"""
from __future__ import annotations

import logging
import sqlite3
import statistics

from corpus.tools.canonical.canonical_constants import JUNK_MAX
from corpus.tools.canonical.canonical_dbio import mint_derivation, window_notes
from corpus.tools.canonical.quantise_gate import gate_model
from corpus.tools.canonical.quantise_grid import (COARSE, FINE, OFF,
                                           distance_to_fine_grid, onset_grid_fit)
from corpus.tools.canonical.quantise_streams import source_shortfalls

logger = logging.getLogger("encoding_quality")

QUALITY_PASS = "quality"
QUALITY_VERSION = "1.0.0"

_UPDATE = ("UPDATE tEncoding SET junk_notes = ?, is_junk = ?, onsets_displaced = ?, "
           "duration_doubt = ?, grid_class = ?, gate_constant = ?, tempo_events = ?, "
           "onset_dispersion = ?, metre_reliable = ?, nonbinary_durations = ?, "
           "quality_stamp = ? WHERE ID = ?")


def measure_quality(conn: sqlite3.Connection, *, ran_at: str) -> int:
    """Fill the quality vector on every encoding; returns the derivation id."""
    derivation = mint_derivation(conn, pass_name=QUALITY_PASS,
                                 version=QUALITY_VERSION, ran_at=ran_at)
    rows = []
    for enc in conn.execute(
            "SELECT e.ID, e.source, e.tick_lo, e.tick_hi, s.ppq FROM tEncoding e "
            "JOIN tSource s ON e.source = s.ID ORDER BY e.ID").fetchall():
        rows.append(_measure_one(conn, enc=enc, derivation=derivation))
    conn.executemany(_UPDATE, rows)
    logger.info("phase 5: quality measured on %d encodings", len(rows))
    return derivation


def _measure_one(conn: sqlite3.Connection, *, enc, derivation: int) -> tuple:
    encoding_id, source_id, tick_lo, tick_hi, ppq = (int(enc[0]), int(enc[1]),
                                                     int(enc[2]), int(enc[3]),
                                                     int(enc[4]))
    notes = window_notes(conn, source_id=source_id, tick_lo=tick_lo, tick_hi=tick_hi)
    assert notes, (
        f"encoding {encoding_id} covers no notes -- phase 2 must not create an empty "
        f"window (spec S10.4); the segmentation wrote one anyway."
    )
    junk = sum(1 for n in notes if n["junk_reason"] is not None)
    fits = [onset_grid_fit(onset_tick=int(n["onset_tick"]), ppq=ppq) for n in notes]
    doubt = sum(1 for n in notes if n["durationDoubt"] == 1)
    dispersion = statistics.pstdev(
        [float(distance_to_fine_grid(onset_tick=int(n["onset_tick"]), ppq=ppq))
         for n in notes]) if len(notes) > 1 else 0.0
    tempos = conn.execute(
        "SELECT COUNT(*) FROM tTempo x JOIN tTrack t ON x.track = t.ID "
        "WHERE t.source = ? AND x.at_tick >= ? AND x.at_tick < ?",
        (source_id, tick_lo, tick_hi)).fetchone()[0]
    reliable = int(all(n["bar"] is not None for n in notes))
    return (junk, int(junk / len(notes) > JUNK_MAX), fits.count(OFF), doubt,
            _grid_class(fits), _gate_constant(conn, source_id=source_id, ppq=ppq),
            int(tempos), dispersion, reliable, _nonbinary(notes), derivation,
            encoding_id)


def _grid_class(fits: list[str]) -> str:
    if OFF in fits:
        return "flagged"
    return FINE if FINE in fits else COARSE


def _gate_constant(conn: sqlite3.Connection, *, source_id: int,
                   ppq: int) -> int | None:
    """The source's gate fingerprint, over the SAME stream partition phase 4 used.

    NULL = nothing measured (no consecutive pair anywhere), -1 = irregular, 0 = no
    shortfall, else the whole-note denominator (D6, quantise_gate).
    """
    return gate_model(shortfalls=source_shortfalls(conn, source_id=source_id),
                      ppq=ppq).constant


def _nonbinary(notes: list) -> int:
    """Durations outside the binary ladder -- a diagnostic, never a rank key."""
    return sum(1 for n in notes
               if n["Duration"] is not None and not _is_binary(float(n["Duration"])))


def _is_binary(value: float) -> bool:
    """Is the duration a plain power of two in whole notes (1/64 ... 2)?

    Scaling by 64 and testing for an integer power of two would call every value
    SHORTER than 1/64 non-binary (they scale below 1), which is wrong for the
    capped-fallback durations the rest branch can emit. Comparing against the
    ladder directly has no such floor.
    """
    return any(abs(value - b) < _BINARY_EPS for b in _BINARY_LADDER)


# Powers of two from 2 whole notes down to 1/1024 -- past the notated table's 1/64
# floor, so a capped fallback shorter than any notated value is still classified.
_BINARY_LADDER = tuple(2.0 ** -k for k in range(-1, 11))
_BINARY_EPS = 1e-9
