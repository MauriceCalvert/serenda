"""Shared decoration CONTEXT -- the structured intermediate `decorate()` and the DB-structured
path both need (item 3 / finding #0166).

The one place that computes the rebar + high->low voice ordering + half-bar harmony for a piece.
`device_probe.decorate` serialises this to the `.txt` (byte-identical -- this is a pure extraction,
its output is unchanged); `db_structured` attaches per-note offsets to it for beat-span. Pure over
an open corpus connection.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from analysis.device.device_labels import _PC, bar_bounds, harm_label
from analysis.form.form_windows import rebar
from analysis.io.corpus_reader import voices
# Through the DISPATCH, not the legacy reader. This module called `load_piece` directly, whose SQL
# joins `tTrack.piece` -- a column `canonical.db` does not have -- so the WHOLE device leg crashed
# on the live Bach corpus. Found by `tools/analyse.py`, which is what a driver is for: the module
# was in spec S13's repoint list only via its callers, and nothing exercised it end to end.
from analysis.io.reader import load_any

# The 88-key piano range (A0..C8); stray out-of-range markers are excluded (device_probe #0155).
MIDI_LO, MIDI_HI = 21, 108
_VLABELS = ("S", "A", "T", "B", "B2", "B3")


@dataclass(frozen=True)
class DecoContext:
    tonic:   int
    lines:   tuple           # voices high->low; each a tuple[Row]
    bounds:  dict
    harm_by: dict
    nbars:   int
    vlabel:  tuple

    @property
    def bass(self) -> tuple:
        return self.lines[-1]

    @property
    def nv(self) -> int:
        return len(self.lines)


def build(conn: sqlite3.Connection, piece_id: int, tonic_name: str, mode: str) -> DecoContext:
    """The decoration context for one piece (the same rebar/voices/harmony decorate() serialises)."""
    tonic = _PC.index(tonic_name)
    piece = load_any(conn, piece_id)
    tn, td = int(piece.header["timenum"]), int(piece.header["timeden"])
    assert tn > 0 and td > 0, f"piece {piece_id}: bad metre {tn}/{td}; cannot re-bar"
    rows = [r for r in rebar(piece.rows, tn / td) if MIDI_LO <= r.midi <= MIDI_HI]
    assert rows, f"piece {piece_id}: no notes in the piano range after re-bar"
    vs = voices(rows)
    order = sorted(vs, key=lambda k: -sum(r.midi for r in vs[k]) / len(vs[k]))
    lines = tuple(tuple(vs[k]) for k in order)
    bounds = bar_bounds(rows)
    nbars = max(r.bar for r in rows)
    vlabel = _VLABELS[:len(lines)] if len(lines) <= 6 else tuple(f"v{i}" for i in range(len(lines)))
    harm_by = {(b, h): harm_label(rows, bounds, tonic, b, h) for b in bounds for h in (0, 1)}
    return DecoContext(tonic=tonic, lines=lines, bounds=bounds, harm_by=harm_by,
                       nbars=nbars, vlabel=vlabel)
