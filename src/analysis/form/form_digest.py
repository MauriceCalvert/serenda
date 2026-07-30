"""Whole-piece FORM digest for a work-set (analysis_harness.md move B).

The generic successor to the Telemann pass's form_digest.py: reads the FULL piece
through corpus_reader and emits, per piece, a legible structural digest the form
agents interpret -- a windowed texture/tonal timeline, thematic-return markers
(~b1(OPENING) = ritornello/da-capo), the bass-root tonal path, and cadence-arrest
windows. One <index>.txt per piece.

    PYTHONPATH=src python -m analysis.form.form_digest --workset X --out <dir>

`src` must be on the path: since the import-root collapse the harness lives under
src/ and only pytest.ini's `pythonpath` puts it there, so a bare `python -m` fails.
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys

from analysis.io.corpus_reader import open_ro, voices
from analysis.io.reader import load_any
from analysis.form.form_windows import (WIN_BARS, bar_length, rebar, window_rows,
                                        window_stat)
from analysis.io.selection import (DEFAULT_DB, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)


def _header_lines(num: int, pid: int, header: dict, rows: list, max_bar: int) -> list[str]:
    key = f'{header.get("inferpitch", "?")} {header.get("infermode", "?")[:3]}'
    metre = f'{header.get("timenum", "?")}/{header.get("timeden", "?")}'
    return [
        f"### Piece {num}  (piece_id {pid})",
        f"key(inferred, verify) {key} | metre {metre} | tempo {header.get('tempo', '?')} "
        f"| {max_bar} bars | {len(rows)} notes | {len(voices(rows))} voices",
        "  (inferred key is NOISE -- read the tonic from the bass path; metre is the INITIAL "
        "signature, changes are unrecorded -- watch for a currency/feel/register shift)",
        "",
        "window        curr    n/bar  RH:LH  homo  reg(lo-hi)  bassPC  return",
    ]


def _footer(path: list[str], cadences: list[int]) -> list[str]:
    return [
        "",
        f"TONAL PATH (bass-root per {WIN_BARS}-bar window): " + " ".join(path),
        "CADENCE / ARREST windows (long note or sparse): " + " ".join(f"b{b}" for b in cadences),
        "RETURNS: ~bX = that window recurs earlier material; ~b1(OPENING) = a "
        "ritornello/da-capo of the head.",
        "",
    ]


def digest(conn: sqlite3.Connection, num: int, pid: int) -> str:
    piece = load_any(conn, pid, limit=None)
    rows = rebar(piece.rows, bar_length(piece.header))  # tNote.bar is unreliable (#0155)
    max_bar = max(r.bar for r in rows)
    lines = _header_lines(num, pid, piece.header, rows, max_bar)
    sigs: list[tuple[int, tuple[int, ...]]] = []
    path: list[str] = []
    cadences: list[int] = []
    for w0 in range(1, max_bar + 1, WIN_BARS):
        win = window_rows(rows, w0, w0 + WIN_BARS)
        if not win:
            continue
        stat = window_stat(w0, w0 + WIN_BARS, win, max_bar, sigs)
        sigs.append((w0, stat.sig))
        path.append(stat.bass)
        if stat.cadence:
            cadences.append(w0)
        lines.append(stat.line)
    return "\n".join(lines + _footer(path, cadences))


def main() -> None:
    ap = argparse.ArgumentParser(description="Whole-piece form digests for a corpus slice.")
    ap.add_argument("--name", default="all", help="label for the slice")
    ap.add_argument("--db", default=DEFAULT_DB, help="corpus DB filename")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", required=True, help="output dir; one <index>.txt per piece")
    add_slice_args(ap)
    args = ap.parse_args()
    conn = open_ro(os.path.join(args.corpus, args.db))
    chosen = select_movements(conn, slice_from_ns(args, name=args.name))
    os.makedirs(args.out, exist_ok=True)
    for i, pid in sorted(chosen.items()):
        with open(os.path.join(args.out, f"{i}.txt"), "w", encoding="utf-8") as handle:
            handle.write(digest(conn, i, pid))
    print(f"wrote {len(chosen)} digests to {args.out}", file=sys.stdout)


if __name__ == "__main__":
    main()
