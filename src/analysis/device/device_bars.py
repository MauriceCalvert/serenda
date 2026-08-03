"""Bar-span helpers for the device-analyser Part-3 relations.

`parse_bars` turns a free-form discovered 'bars' string into a set of bar numbers;
`span` is its (min, max); `total_bars` is the piece's real bar count. Split out of
`device_relations` to keep it within the M008 size cap; imported by `device_relations`
and `extract_type_grammars`.

`total_bars` DISPATCHES ON SCHEMA, the same choice `analysis.io.reader.load_any` makes and
for the same reason -- the two corpora answer "how many bars" from different authorities:

  * LEGACY (`vPiece`): `MAX(Offset) // bar_len + 1` from the piece's ONE stated metre,
    because `tNote.bar` there is unreliable (#0155 -- bach.db stores 145 for a ~35-bar
    BWV846). That is the formula the legacy decorate/rebar pass used, so the derived count
    stays consistent with the discovered bar numbers;
  * CANONICAL: `MAX(tNote.bar)`, because the corpus rebars from a MIDI-authoritative
    per-change metre map and 732 `tMovementMetre` rows make a single-`bar_len` formula
    wrong BY CONSTRUCTION on every movement whose metre changes (#0204). The reliability
    that condemned `tNote.bar` on bach.db is a property of that build, not of the column.

A canonical movement the corpus declined to bar is REFUSED with `barring`'s own diagnosis
rather than counted: `MAX(bar)` over NULLs is NULL, and coercing that to a bar count would
invent exactly the metre `quantise_rebar` withheld.
"""
from __future__ import annotations

import re
import sqlite3

from analysis.io.barring import assert_barrable
from analysis.io.corpus_provenance import is_canonical_schema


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


def maximal_runs(bars: list[int]) -> list[tuple[int, int]]:
    """(first bar, length) of each maximal run of CONSECUTIVE bar numbers, sorted and
    de-duplicated: [1,2,5,6,7] -> [(1,2),(5,3)]. The one scan the two run readings share
    (L017) -- `consecutive_runs` asks which bars are in a long-enough run, `run_lengths` asks
    how long each run is."""
    ordered = sorted(set(bars))
    out: list[tuple[int, int]] = []
    i = 0
    while i < len(ordered):
        j = i
        while j + 1 < len(ordered) and ordered[j + 1] == ordered[j] + 1:
            j += 1
        out.append((ordered[i], j - i + 1))
        i = j + 1
    return out


def consecutive_runs(bars: list[int], minlen: int) -> list[int]:
    """The bars lying in a maximal run of >= `minlen` CONSECUTIVE bar numbers, sorted and
    de-duplicated: [1,2,5,6,7], 3 -> [5,6,7]. The span predicate every held-device detector
    shares (`detect_texture` for the traded texture, `detect_modulate` for a held key area), so
    "how long must it last to count" is asked in one place rather than once per detector."""
    return [b for first, n in maximal_runs(bars) if n >= minlen
            for b in range(first, first + n)]


def run_lengths(s: object) -> list[int]:
    """The LENGTH of every maximal run of consecutive bars a discovered 'bars' string names.

    This, not `span`, is how long a device RUNS. `span` is the (min, max) envelope, so a device
    detected at bars 3-5 and again at 20-22 spans 20 bars and runs two episodes of three; over
    the fifteen inventions the envelope reading reports `D.sequence.down` at up to 45 bars where
    every actual run is 3 to 5. The envelope is the right reading for ORDERING a piece's devices
    (`extract_type_grammars._core_path` sorts on it) and the wrong one for measuring a length."""
    return [n for _first, n in maximal_runs(sorted(parse_bars(s)))]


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


# The canonical count: the corpus's OWN bar numbering, junk notes excluded (a note that
# should not sound must not extend the piece -- the same exclusion `canonical_reader`
# makes). Membership is the foreign key `tNote.actuator -> tActuator.movement` (E3).
_CANONICAL_BARS_SQL = """
    SELECT MAX(n.bar) FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = :m AND j.note IS NULL
"""


def _legacy_total_bars(conn: sqlite3.Connection, pid: int) -> int:
    """Derive the last onset's bar from the quantised Offset + the single stated metre --
    the SAME formula the legacy decorate/rebar pass uses (bar = floor(offset / bar_len) +
    1), so chronology stays consistent with the discovered bar numbers."""
    hdr = conn.execute("SELECT TimeNum, TimeDen FROM vPiece WHERE ID=:p", {"p": pid}).fetchone()
    assert hdr and int(hdr[0]) > 0 and int(hdr[1]) > 0, f"piece {pid}: missing/bad metre"
    bar_len = int(hdr[0]) / int(hdr[1])
    r = conn.execute("SELECT MAX(n.Offset) FROM tNote n JOIN tTrack t ON n.track=t.ID "
                     "WHERE t.piece=:p", {"p": pid}).fetchone()
    return int((r[0] or 0.0) // bar_len) + 1


def _canonical_total_bars(conn: sqlite3.Connection, movement_id: int) -> int:
    """The movement's own last bar number, read rather than re-derived."""
    assert_barrable(conn, movement_id)
    row = conn.execute(_CANONICAL_BARS_SQL, {"m": movement_id}).fetchone()
    assert row and row[0] is not None, (
        f"movement {movement_id}: no sounding notes, so it has no bar count. Every note "
        f"it carries has a tNoteJunk row (the loader marked them non-sounding); a "
        f"movement that sounds nothing cannot contribute a member to a device grammar.")
    return int(row[0])


def total_bars(conn: sqlite3.Connection, pid: int) -> int:
    """The piece's (legacy) or movement's (canonical) real bar count -- see the module
    docstring for why the two are read from different authorities."""
    if is_canonical_schema(conn):
        return _canonical_total_bars(conn, pid)
    return _legacy_total_bars(conn, pid)
