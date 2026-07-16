"""Bar-span helpers for the device-analyser Part-3 relations.

`parse_bars` turns a free-form discovered 'bars' string into a set of bar numbers;
`span` is its (min, max); `total_bars` is the piece's real bar count from offset + metre
(tNote.bar is unreliable, #0155). Split out of `device_relations` to keep it within the
M008 size cap; imported by `device_relations` and `extract_type_grammars`.
"""
from __future__ import annotations

import re
import sqlite3


def parse_voice_bars(s: object) -> list[tuple[str | None, int]]:
    """The (voice, bar) cells a 'bars' string references, in order. Voice is 'S'/'A'/'T'/'B'/'Bn'
    or None (voiceless). Tolerates the model's messy formats: 'S:1,17 A:3' (space-separated voice
    switch), 'B2:4-6' (digit-suffixed voice), '17 A:3' (a bare bar then a voice switch). A voice
    prefix applies to every following bar-term until the next prefix. This is the single source of
    truth for the 'bars' grammar; `parse_bars` is its voice-agnostic projection (L017)."""
    if not s:
        return []
    text = re.sub(r"\s+([SATB]\d?\s*:)", r";\1", str(s))     # a space before a voice token -> ';'
    out: list[tuple[str | None, int]] = []
    cur: str | None = None
    for tok in re.split(r"[;,]", text):
        tok = tok.strip()
        m = re.match(r"^([SATB]\d?)\s*:\s*(.*)$", tok)
        if m:
            cur, tok = m.group(1), m.group(2).strip()
        rng = re.match(r"^(\d+)\s*-\s*(\d+)$", tok)
        if rng:
            out.extend((cur, b) for b in range(int(rng.group(1)), int(rng.group(2)) + 1))
        elif tok.isdigit():
            out.append((cur, int(tok)))
    return out


def parse_bars(s: object) -> set[int]:
    """The set of bar numbers a 'bars' string references -- the voice-agnostic projection of
    `parse_voice_bars` (L017: one parser, one grammar)."""
    return {b for _voice, b in parse_voice_bars(s)}


def _compress(bars: list[int]) -> str:
    """Sorted bar list -> compact ranges, e.g. [1,2,3,5] -> '1-3,5'."""
    out: list[str] = []
    i = 0
    while i < len(bars):
        j = i
        while j + 1 < len(bars) and bars[j + 1] == bars[j] + 1:
            j += 1
        out.append(f"{bars[i]}-{bars[j]}" if j > i else str(bars[i]))
        i = j + 1
    return ",".join(out)


_VOICE_RANK: dict = {None: -1, "S": 0, "A": 1, "T": 2, "B": 3, "B2": 4, "B3": 5}


def format_voice_bars(cells: list) -> str:
    """The inverse of `parse_voice_bars`: (voice|None, bar) cells -> a compact 'bars' string
    ('S:1-3,5;A:7', or '1-34' voiceless), voices in high->low decoration order. The DETECT pass
    emits the discovery schema with this."""
    by_voice: dict = {}
    for voice, bar in cells:
        by_voice.setdefault(voice, set()).add(bar)
    parts: list[str] = []
    for voice in sorted(by_voice, key=lambda v: _VOICE_RANK.get(v, 99)):
        rng = _compress(sorted(by_voice[voice]))
        parts.append(f"{voice}:{rng}" if voice else rng)
    return ";".join(parts)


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
