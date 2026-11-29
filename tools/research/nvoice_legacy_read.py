"""Reading a LEGACY corpus piece (tPiece / tTrack / tNote) into the shape `nvoice_stream_read` reads.

The legacy DBs (corelli, handel, pachelbel, purcell, rameau, telemann, vivaldi -- scarlatti.db is canonical-schema since 2026-10-08) hold whole
pieces, one per MIDI file, with no catalogue, no channel and instruments as General MIDI programs only
(CLAUDE.md, Musical Analysis). Three facts shape this reader:

- **Order by `rawOffset`** (CLAUDE.md): `Offset` is the quantised onset. Durations are the quantised
  `Duration`, in whole notes; onset TIMES follow the clock rule below.
- **The stored `bar` column is wrong across tracks** (Purcell 9373: at one Offset, tracks 1-4 say bar 2
  and track 5 says bar 5). It is never read; bars come from the placed onsets and the metre.
- **The raw clock is the file's own, and the quantised one is not trustworthy across tracks.** The quantiser
  removed each track's leading silence separately (Handel Op.3/2: tracks 1 and 3 shifted by 0.75, 2 and 4 by
  0), and inside one track the shift is not even constant (HWV313/1 track 1: 0.75 for 103 notes, 0 for 63;
  its Offset runs backwards against rawOffset). So a track whose every raw onset lies on the `RAW_GRID`
  (a 384th of a whole note: binary and triplet subdivisions down to a 128th, within a quarter of a step,
  after removing the track's own constant offset from it -- HWV313/1's track 6 sits a tick early throughout)
  is placed on its RAW clock, snapped to that grid: almost every track (the 2026-09-28 method verification).
  A track whose raw onsets are off any grid was played in live (Telemann's F-major trio, Vivaldi RV158); its
  raw times jitter, and snapping them would cut the slices into slivers. It is placed at its quantised onset
  plus its modal raw-to-quantised shift, and `clocks` records how far that placement strays from the raw
  clock at worst; the census refuses a movement whose PART strays by more than the coincidence tolerance.

Offsets are laid onto a tick grid of `LEGACY_PPQ` so `stream_of` reads them unchanged; that is a unit
conversion (whole notes to ticks), not a measurement.
"""
from __future__ import annotations

import collections
import sqlite3
import statistics
from dataclasses import dataclass

from nvoice_settings import QUARTERS_PER_WHOLE
from nvoice_stream_read import TickNote

LEGACY_PPQ = 960
SHIFT_DECIMALS = 3
RAW_GRID = 384                # grid points per whole note: 128ths and their triplets (10 ticks at LEGACY_PPQ)
RAW_GRID_SLACK = 0.25         # a raw onset within this share of a grid step is on the grid
CLOCK_RAW, CLOCK_QUANTISED = "raw", "quantised"
_PIECE_SQL = "SELECT ID FROM tPiece WHERE file = ?"
_META_SQL = "SELECT type, value FROM tMeta WHERE piece = ? AND type IN ('timenum', 'timeden')"
_TRACK_SQL = ("SELECT t.number, i.name FROM tTrack t LEFT JOIN tInstrument i ON i.ID = t.instrument "
              "WHERE t.piece = ? ORDER BY t.number")
_NOTE_SQL = ("SELECT n.Offset, n.Duration, n.rawOffset, n.midiNote FROM tNote n JOIN tTrack t ON t.ID = n.track "
             "WHERE t.piece = ? AND t.number = ? ORDER BY n.rawOffset, n.midiNote")


@dataclass(frozen=True)
class LegacyPiece:
    """One legacy piece: its metre, and per track (number = MIDI order, never register) its notes."""
    piece_id: int
    metre: tuple[int, int] | None
    tracks: tuple[tuple[int, tuple[TickNote, ...]], ...]
    programs: tuple[tuple[int, str], ...]      # (track number, GM program name): a HINT, never a selection
    clocks: tuple[tuple[int, str, float], ...]  # (track number, CLOCK_RAW / CLOCK_QUANTISED, worst |raw - placed| in whole notes)


def _metre(conn: sqlite3.Connection, piece_id: int) -> tuple[int, int] | None:
    meta = dict(conn.execute(_META_SQL, (piece_id,)).fetchall())
    if "timenum" not in meta or "timeden" not in meta:
        return None
    return int(meta["timenum"]), int(meta["timeden"])


def _ticks(whole_notes: float) -> int:
    return round(whole_notes * QUARTERS_PER_WHOLE * LEGACY_PPQ)


def _placed(rows: list[tuple[float, float, float, int]]) -> tuple[list[float], str, float]:
    """(each note's onset in whole notes, the clock used, the worst distance from the raw clock)."""
    steps = [raw * RAW_GRID for _, _, raw, _ in rows]
    phase = statistics.median(x - round(x) for x in steps)     # a whole track a tick off the grid is still on it
    if all(abs(x - phase - round(x - phase)) <= RAW_GRID_SLACK for x in steps):
        return [round(x - phase) / RAW_GRID for x in steps], CLOCK_RAW, 0.0
    shift = collections.Counter(round(raw - o, SHIFT_DECIMALS) for o, _, raw, _ in rows).most_common(1)[0][0]
    placed = [o + shift for o, _, _, _ in rows]
    return placed, CLOCK_QUANTISED, max(abs(raw - t) for (_, _, raw, _), t in zip(rows, placed))


def read_legacy(conn: sqlite3.Connection, file: str) -> LegacyPiece:
    """The piece named `file`; a file that names no piece, or two, throws."""
    ids = [int(r[0]) for r in conn.execute(_PIECE_SQL, (file,)).fetchall()]
    assert len(ids) == 1, f"legacy piece {file!r}: {len(ids)} tPiece rows carry that file name; expected exactly one"
    piece_id = ids[0]
    tracks, programs, clocks = [], [], []
    for number, program in conn.execute(_TRACK_SQL, (piece_id,)).fetchall():
        rows = conn.execute(_NOTE_SQL, (piece_id, number)).fetchall()
        if not rows:
            continue
        assert all(None not in r for r in rows), (
            f"legacy piece {file!r} track {number}: Offset/Duration/rawOffset NULL; the quantise pass did not run")
        onsets, clock, stray = _placed(rows)
        notes = tuple(TickNote(float(t), _ticks(t), _ticks(t + d), int(p), None) for t, (_, d, _, p) in zip(onsets, rows))
        tracks.append((int(number), tuple(sorted(notes, key=lambda n: (n.onset_tick, n.pitch)))))
        programs.append((int(number), str(program or "")))
        clocks.append((int(number), clock, float(stray)))
    return LegacyPiece(piece_id, _metre(conn, piece_id), tuple(tracks), tuple(programs), tuple(clocks))
