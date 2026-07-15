"""Device-analyser, Part 1 -- DECORATE a piece for verb / device / rule discovery.

Operator 2026-07-13: the analyser has two parts. (1) THIS module extracts a piece from
a corpus DB to a machine-readable, DECORATED representation -- every note tagged with
objective analytical values (the per-note/per-half-bar labels live in `device_labels`).
(2) The model then PATTERN-MATCHES the output to DISCOVER the three categories -- VERBS
(short gestures), DEVICES (sequencers), RULES (generative substrate constraints). This
module names none of them; it only supplies labels. Deterministic; no RNG.

Voices are sorted high->low (v0 = soprano ... vN = bass); harmony is inferred per HALF-BAR
from all voices (metre-safe: windows come from the data's own bar onsets, not an assumed
4/4). Bars are re-derived from offset + metre (tNote.bar is unreliable, finding #0155).

Usage: python -m analysis.device.device_probe <piece_id> [<tonic e.g. A> <major|minor>]
"""
from __future__ import annotations

import os
import sqlite3
import sys

from analysis.device.device_labels import _PC, bar_bounds, harm_label, voice_tokens
from analysis.form.form_windows import rebar
from analysis.io.corpus_reader import Row, load_piece, open_ro, voices
from analysis.io.worksets import default_corpus
from common.keysignature import KEY_PC, infer_key

# The device catalogue was mined from bach.db; the DB is resolved via the shared corpus
# resolver (SERENDA_CORPUS or <repo>/gestures/corpus), never a hardcoded path.
_DB = os.path.join(default_corpus(), "bach.db")
# The 88-key piano range (A0..C8). Some corpus files carry stray out-of-range MIDI markers
# (e.g. a G9); they are excluded so a garbage final note cannot hijack the tonic.
_MIDI_LO, _MIDI_HI = 21, 108


def guess_key(rows: list[Row]) -> tuple[str, str]:
    """Infer (tonic_name, mode) via the shared, canonical key finder
    (common.keysignature -> Krumhansl-Schmuckler tonal profiles + cadence weighting),
    over the piano-range notes. Robust where the naive 'final bass note = tonic' fails
    (an inversion, a coda flourish, or a stray out-of-range marker note). The tonic is
    respelled in the internal sharp default."""
    sane = [r for r in rows if _MIDI_LO <= r.midi <= _MIDI_HI]
    assert sane, "guess_key: no notes in the piano range; cannot infer the tonic"
    name, mode = infer_key([(r.midi, r.duration) for r in sane])
    return _PC[KEY_PC[name]], mode


def decorate(conn: sqlite3.Connection, piece_id: int, tonic_name: str, mode: str) -> str:
    """DECORATE one piece from an already-open corpus connection (the caller resolves +
    opens it, so any work-set's DB is decoratable, not just bach.db)."""
    tonic = _PC.index(tonic_name)
    piece = load_piece(conn, piece_id)
    tn, td = int(piece.header["timenum"]), int(piece.header["timeden"])
    assert tn > 0 and td > 0, f"piece {piece_id}: bad metre {tn}/{td}; cannot re-bar"
    rows = [r for r in rebar(piece.rows, tn / td) if _MIDI_LO <= r.midi <= _MIDI_HI]
    assert rows, f"piece {piece_id}: no notes in the piano range after re-bar"
    vs = voices(rows)
    order = sorted(vs, key=lambda k: -sum(r.midi for r in vs[k]) / len(vs[k]))
    lines = [vs[k] for k in order]                       # v0 soprano ... vN bass
    bass = lines[-1]
    bounds = bar_bounds(rows)
    nbars = max(r.bar for r in rows)
    nv = len(lines)
    harm_by = {(b, h): harm_label(rows, bounds, tonic, b, h) for b in bounds for h in (0, 1)}
    out = [f"# piece {piece_id}  tonic {tonic_name} {mode}  bars {nbars}  voices {nv}"]
    vlabel = ["S", "A", "T", "B", "B2", "B3"][:nv] if nv <= 6 else [f"v{i}" for i in range(nv)]
    for bar in range(1, nbars + 1):
        if bar not in bounds:                            # metre-safe: skip empty bar numbers
            continue
        counts = [sum(1 for r in ln if r.bar == bar) for ln in lines]
        out.append(f"\n-- bar {bar:2d}  harm {harm_by[(bar, 0)]}|{harm_by[(bar, 1)]}  n={counts} --")
        for vi, ln in enumerate(lines):
            toks = voice_tokens(ln, vi, nv, bar, bounds, harm_by, tonic, bass)
            if toks:
                out.append(f"  {vlabel[vi]}: {toks}")
    out.append("\n# token PITCH:DEG:RHY:FLAGS  RHY=note value (16=16th 8=8th 4=quarter 2=half"
               " 1=whole 32=32nd; '.'=dotted).  FLAGS: '='chordtone 'x'NCT; vs bass"
               " '~'diss 'P'perfect 's'suspension.  DEG vs tonic: 1 b2 2 b3 3 4 #4 5 b6 6 b7 7.")
    return "\n".join(out)


if __name__ == "__main__":
    assert len(sys.argv) in (2, 3, 4), (
        "usage: python -m analysis.device.device_probe <piece_id> [<tonic> <major|minor> | auto]")
    pid = int(sys.argv[1])
    conn = open_ro(_DB)
    if len(sys.argv) <= 3:
        tonic_name, mode = guess_key(load_piece(conn, pid).rows)
    else:
        tonic_name, mode = sys.argv[2], sys.argv[3]
    print(decorate(conn, pid, tonic_name, mode))
