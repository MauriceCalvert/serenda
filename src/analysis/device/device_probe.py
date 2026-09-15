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

THE HOME KEY IS READ, NOT GUESSED, WHERE THE CORPUS STATES ONE (`piece_key`, finding #0232).
The guess below is what a piece with no stated key falls through to, and it is the only thing
a legacy DB or the DB-free decorated `.txt` route ever had.

CLI: tools/analysis/device_probe_cli.py (A010 -- src/ carries no entry point).
"""
from __future__ import annotations

import sqlite3

from analysis.device.deco_context import MIDI_HI, MIDI_LO, build
from analysis.device.device_labels import _PC, voice_tokens
from analysis.io.corpus_key import stated_key
from analysis.io.corpus_reader import Row, open_ro
from analysis.io.reader import load_any
from common.constants import KEY_PC
from common.keysignature import infer_key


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


def piece_key(conn: sqlite3.Connection, piece_id: int) -> tuple[str, str]:
    """The piece's HOME key as `(tonic name, mode)`: the key the CORPUS states where it states
    one, and `guess_key` only where it does not (finding #0232).

    Krumhansl-Schmuckler is a good key finder and it is still the wrong authority for a NAMED
    work: measured over the 77 prelude-and-fugue openings it disagreed with the corpus's
    catalogue-anchored key on 17, almost all of them the MODE. Every degree token here is
    spelled against this tonic, so that is not one mislabelled movement -- it moves every
    figure and device label on it, silently, because the labels stay internally consistent.

    The guess is not removed and is not a fallback in the "fixer" sense (D008): a corpus that
    states no key for this piece has not been contradicted, and a piece read from a legacy DB
    has nothing to state. The notes are loaded ONLY on that path, so a stated key also spares
    the read.
    """
    stated = stated_key(conn, piece_id)
    if stated is not None:
        return _PC[stated.tonic], stated.mode
    return guess_key(load_any(conn, piece_id).rows)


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
