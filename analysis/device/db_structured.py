"""DB-structured decoration WITH per-note offsets -- for beat-span (item 3 / finding #0166).

`decorate()` drops offsets (the `.txt` has none); this builds the SAME decorated piece from the DB
but attaches each note's onset + duration. It reuses the shared DecoContext + the exact
`voice_tokens` string + `decorated_read.parse_token`, then zips the parsed Toks with the
offset-bearing Rows (identical order) -- so the structure matches the `.txt` note-for-note, only
carrying timing. Pure over an open connection.
"""
from __future__ import annotations

import sqlite3
from dataclasses import replace

from analysis.device.deco_context import build
from analysis.device.decorated_read import DecoratedPiece, parse_token
from analysis.device.device_labels import voice_tokens


def structured(conn: sqlite3.Connection, piece_id: int, tonic_name: str, mode: str) -> DecoratedPiece:
    """The decorated piece with per-note offset/duration (whole-note units) attached to each Tok."""
    ctx = build(conn, piece_id, tonic_name, mode)
    bars: dict = {}
    harm: dict = {}
    for bar in range(1, ctx.nbars + 1):
        if bar not in ctx.bounds:
            continue
        bars[bar] = {}
        harm[bar] = (ctx.harm_by[(bar, 0)], ctx.harm_by[(bar, 1)])
        for vi, ln in enumerate(ctx.lines):
            tok_str = voice_tokens(ln, vi, ctx.nv, bar, ctx.bounds, ctx.harm_by, ctx.tonic, ctx.bass)
            if tok_str:
                rows = [r for r in ln if r.bar == bar]
                bars[bar][ctx.vlabel[vi]] = tuple(
                    replace(parse_token(t), offset=r.offset, duration=r.duration)
                    for t, r in zip(tok_str.split(), rows))
    return DecoratedPiece(piece_id=piece_id, tonic=tonic_name, mode=mode, n_voices=ctx.nv,
                          bars=bars, harm=harm)
