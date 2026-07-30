"""Device-analyser, Part 1 -- DECORATE a piece for figure / device / rule discovery.

Operator 2026-07-13: the analyser has two parts. (1) THIS module extracts a piece from
a corpus DB to a machine-readable, DECORATED representation -- every note tagged with
objective analytical values (the per-note/per-half-bar labels live in `device_labels`).
(2) The model then PATTERN-MATCHES the output to DISCOVER the three categories -- FIGURES
(short gestures), DEVICES (sequencers), RULES (generative substrate constraints). This
module names none of them; it only supplies labels. Deterministic; no RNG.

Voices are sorted high->low (v0 = soprano ... vN = bass); harmony is inferred per HALF-BAR
from all voices (metre-safe: windows come from the data's own bar onsets, not an assumed
4/4). Bars are re-derived from offset + metre (tNote.bar is unreliable, finding #0155).

Usage: python -m analysis.device.device_probe <piece_id> [<tonic e.g. A> <major|minor>]
                                              [--corpus DIR] [--db NAME]
"""
from __future__ import annotations

import argparse
import os
import sqlite3

from analysis.device.deco_context import MIDI_HI, MIDI_LO, build
from analysis.device.device_labels import _PC, voice_tokens
from analysis.io.corpus_reader import Row, open_ro
from analysis.io.membership import assert_pieces_present
from analysis.io.reader import load_any
from analysis.io.selection import DEFAULT_DB, default_corpus
from common.keysignature import KEY_PC, infer_key


def guess_key(rows: list[Row]) -> tuple[str, str]:
    """Infer (tonic_name, mode) via the shared, canonical key finder
    (common.keysignature -> Krumhansl-Schmuckler tonal profiles + cadence weighting),
    over the piano-range notes. Robust where the naive 'final bass note = tonic' fails
    (an inversion, a coda flourish, or a stray out-of-range marker note). The tonic is
    respelled in the internal sharp default."""
    sane = [r for r in rows if MIDI_LO <= r.midi <= MIDI_HI]
    assert sane, "guess_key: no notes in the piano range; cannot infer the tonic"
    name, mode = infer_key([(r.midi, r.duration) for r in sane])
    return _PC[KEY_PC[name]], mode


def decorate(conn: sqlite3.Connection, piece_id: int, tonic_name: str, mode: str) -> str:
    """DECORATE one piece from an already-open corpus connection (the caller resolves + opens it,
    so any work-set's DB is decoratable). Serialises the shared DecoContext (deco_context.build);
    a pure refactor -- the `.txt` bytes are unchanged."""
    ctx = build(conn, piece_id, tonic_name, mode)
    out = [f"# piece {piece_id}  tonic {tonic_name} {mode}  bars {ctx.nbars}  voices {ctx.nv}"]
    for bar in range(1, ctx.nbars + 1):
        if bar not in ctx.bounds:                        # metre-safe: skip empty bar numbers
            continue
        counts = [sum(1 for r in ln if r.bar == bar) for ln in ctx.lines]
        out.append(f"\n-- bar {bar:2d}  harm {ctx.harm_by[(bar, 0)]}|{ctx.harm_by[(bar, 1)]}  n={counts} --")
        for vi, ln in enumerate(ctx.lines):
            toks = voice_tokens(ln, vi, ctx.nv, bar, ctx.bounds, ctx.harm_by, ctx.tonic, ctx.bass)
            if toks:
                out.append(f"  {ctx.vlabel[vi]}: {toks}")
    out.append("\n# token PITCH:DEG:RHY:FLAGS  RHY=note value (16=16th 8=8th 4=quarter 2=half"
               " 1=whole 32=32nd; '.'=dotted).  FLAGS: '='chordtone 'x'NCT; vs bass"
               " '~'diss 'P'perfect 's'suspension.  DEG vs tonic: 1 b2 2 b3 3 4 #4 5 b6 6 b7 7.")
    return "\n".join(out)


if __name__ == "__main__":                               # CLI entry (L016: print only here)
    _ap = argparse.ArgumentParser(description="Device analyser Part 1: DECORATE one piece.")
    _ap.add_argument("piece_id", type=int)
    _ap.add_argument("tonic", nargs="?", default=None,
                     help="tonic e.g. A ('auto', or omitted, infers it)")
    _ap.add_argument("mode", nargs="?", default=None, help="major|minor (omit to infer)")
    _ap.add_argument("--corpus", default=default_corpus(),
                     help="corpus dir with the (gitignored) DBs; from a worktree point at "
                          "the main checkout's corpus/")
    _ap.add_argument("--db", default=DEFAULT_DB,
                     help=f"corpus DB filename (default: {DEFAULT_DB}). The device catalogue "
                          f"was mined from {DEFAULT_DB}, whose timing is unrepaired (#0201); "
                          f"point this at the clean corpus by NAME, never by renaming it")
    _ns = _ap.parse_args()
    _conn = open_ro(os.path.join(_ns.corpus, _ns.db))
    assert_pieces_present(_conn, [_ns.piece_id], db_label=_ns.db, source=f"--piece {_ns.piece_id}")
    if _ns.mode is None:
        _tonic, _mode = guess_key(load_any(_conn, _ns.piece_id).rows)
    else:
        _tonic, _mode = _ns.tonic, _ns.mode
    print(decorate(_conn, _ns.piece_id, _tonic, _mode))
