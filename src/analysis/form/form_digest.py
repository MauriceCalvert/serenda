"""Whole-piece FORM digest for a work-set (analysis_harness.md move B).

The generic successor to the Telemann pass's form_digest.py: reads the FULL piece
through corpus_reader and emits, per piece, a legible structural digest the form
agents interpret -- a windowed texture timeline and the bass-root tonal path. One
<index>.txt per piece.

WHAT IT NO LONGER CLAIMS. The thematic-return markers and the cadence-arrest windows were
uncalibrated heuristics rendered as named structural layers, and both were deleted
(#0259, #0257 -- `form_windows` carries the measurements). The corpus states both, so the
questions are answered by `analysis.form.tier2_report` with a method and a confidence
beside each value rather than re-derived here and presented as ground truth.

    PYTHONPATH=src python -m analysis.form.form_digest --workset X --out <dir>

`src` must be on the path: since the import-root collapse the harness lives under
src/ and only pytest.ini's `pythonpath` puts it there, so a bare `python -m` fails.
"""
from __future__ import annotations

import sqlite3

from analysis.io.corpus_key import StatedKey, stated_key
from analysis.io.corpus_reader import open_ro, voices
from analysis.io.reader import load_any
from analysis.form.form_windows import (WIN_BARS, bar_length, rebar, window_rows,
                                        window_stat)


def _key_line(stated: StatedKey | None, header: dict) -> tuple[str, str]:
    """`(key text, the sentence about it)` -- what the corpus STATES, or an honest gap.

    Before #0255 this read `header['inferpitch']`, a LEGACY `vPiece` column the canonical
    path can never carry, so every one of 1,230 movements printed `? ?` under the sentence
    "the inferred key is NOISE -- read the tonic from the bass path". The corpus states a
    key for 1,178 of them. The sentence was true of the field it named and the field was
    the wrong one, so both halves are replaced together: withholding an authoritative fact
    and then instructing the reader to distrust the gap is worse than either alone.

    The authority travels with the key because the two tiers are not the same kind of
    answer, and a digest that prints a Tier-2 reading as though the catalogue said it is
    #0257's defect one layer down.
    """
    if stated is not None:
        return stated.name, (
            f"  (home key STATED by the corpus on {stated.authority} authority -- read it "
            f"as given, not inferred from the bass path)")
    inferred = str(header.get("inferpitch", "")).strip()
    if inferred:
        return f'{inferred} {str(header.get("infermode", "?"))[:3]}', (
            "  (LEGACY corpus: this is `vPiece.InferPitch`, a statistical guess that was "
            "measured unreliable and retired -- treat it as a hint and read the tonic from "
            "the bass path)")
    return "?", (
        "  (the corpus states NO home key for this movement -- read the tonic from the "
        "bass path, and say that you did)")


def _header_lines(num: int, pid: int, header: dict, rows: list, max_bar: int,
                  stated: StatedKey | None) -> list[str]:
    key, sentence = _key_line(stated, header)
    metre = f'{header.get("timenum", "?")}/{header.get("timeden", "?")}'
    return [
        f"### Piece {num}  (piece_id {pid})",
        f"key {key} | metre {metre} | {max_bar} bars | {len(rows)} notes "
        f"| {len(voices(rows))} voices",
        sentence,
        # Tempo is DROPPED ENTIRE from the canonical corpus (E13), so the old `tempo ?`
        # column reported a hole as a measurement. Said once, here, rather than printed
        # as an empty field on every movement (#0255's "adjacent" note).
        "  (no tempo: the corpus drops it entire -- 111,497 events changing inside 82% of "
        "movements is a sequencer's rubato, not a fact about the piece)",
        "  (metre is the INITIAL signature, changes are unrecorded -- watch for a "
        "currency/feel/register shift)",
        "",
        # `treble:bass` by MEAN PITCH, not `RH:LH` by busyness (#0256), and no `return`
        # column: the `~bX` marker was deleted as uncalibrated (#0259, form_windows).
        "window        curr    n/bar  treb:bass  homo  reg(lo-hi)  bassPC",
    ]


def _footer(path: list[str]) -> list[str]:
    """The tonal path, and a pointer to what used to be asserted beside it.

    The CADENCE/ARREST line and the RETURNS line are GONE (#0257, #0259) -- both were
    uncalibrated heuristics presented as structural layers, one firing on 55.56% of windows
    and one inventing a da-capo in 21 of 77 preludes. The questions they answered badly are
    answered by the corpus, and the pointer is here rather than in a comment because the
    agent reading this file is the one who needs to know where they went.
    """
    return [
        "",
        f"TONAL PATH (bass-root per {WIN_BARS}-bar window): " + " ".join(path),
        "CADENCES and THEMATIC RETURNS are NOT in this digest: the heuristics that used to "
        "assert them here were measured uncalibrated and deleted (#0257, #0259). Read "
        "`tier2/<id>.txt` instead -- the corpus states both, with the method and confidence "
        "behind each.",
        "",
    ]


def digest(conn: sqlite3.Connection, num: int, pid: int) -> str:
    piece = load_any(conn, pid, limit=None)
    rows = rebar(piece.rows, bar_length(piece.header))  # tNote.bar is unreliable (#0155)
    max_bar = max(r.bar for r in rows)
    lines = _header_lines(num, pid, piece.header, rows, max_bar,
                          stated_key(conn, pid))
    path: list[str] = []
    for w0 in range(1, max_bar + 1, WIN_BARS):
        win = window_rows(rows, w0, w0 + WIN_BARS)
        if not win:
            continue
        stat = window_stat(w0, w0 + WIN_BARS, win, max_bar)
        path.append(stat.bass)
        lines.append(stat.line)
    return "\n".join(lines + _footer(path))
