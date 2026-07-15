"""Bar-span helpers for the device-analyser Part-3 relations.

`parse_bars` turns a free-form discovered 'bars' string into a set of bar numbers;
`span` is its (min, max); `total_bars` is the piece's real bar count from offset + metre
(tNote.bar is unreliable, #0155). Split out of `device_relations` to keep it within the
M008 size cap; imported by `device_relations` and `extract_type_grammars`.
"""
from __future__ import annotations

import re
import sqlite3


def parse_bars(s: object) -> set[int]:
    """The set of bar numbers a 'bars' string references (ranges a-b, lists, voice-prefixed)."""
    if not s:
        return set()
    out: set[int] = set()
    clean = re.sub(r"[A-Za-z]+\s*:", "", str(s))
    for tok in re.split(r"[;,]", clean):
        m = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s*$", tok)
        if m:
            out.update(range(int(m.group(1)), int(m.group(2)) + 1))
        elif tok.strip().isdigit():
            out.add(int(tok.strip()))
    return out


def span(item: dict) -> "tuple[int, int] | None":
    """The (min, max) bar of a discovered item, or None if it parses to no bars."""
    bs = parse_bars(item.get("bars", ""))
    return (min(bs), max(bs)) if bs else None


def total_bars(conn: sqlite3.Connection, pid: int) -> int:
    """The piece's real bar count. tNote.bar is unreliable (#0155 -- e.g. BWV846 stores
    145 for a ~35-bar piece), so derive the last onset's bar from the quantised Offset +
    the initial metre, the SAME formula the decorate/rebar pass uses
    (bar = floor(offset / bar_len) + 1), so chronology stays consistent with the
    discovered bar numbers."""
    hdr = conn.execute("SELECT TimeNum, TimeDen FROM vPiece WHERE ID=:p", {"p": pid}).fetchone()
    assert hdr and int(hdr[0]) > 0 and int(hdr[1]) > 0, f"piece {pid}: missing/bad metre"
    bar_len = int(hdr[0]) / int(hdr[1])
    r = conn.execute("SELECT MAX(n.Offset) FROM tNote n JOIN tTrack t ON n.track=t.ID "
                     "WHERE t.piece=:p", {"p": pid}).fetchone()
    return int((r[0] or 0.0) // bar_len) + 1
