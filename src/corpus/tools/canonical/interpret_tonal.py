"""T1 + T2: the tonal spine -- key areas, then the harmonic grid over them.

Replaces the retired `interpret_build.py` and `harmony_build.py`. They are one module because
they are one dependency: the grid labels every chord span with the LOCAL key, which only the
key-area map can supply, and a harmony pass that ran without one would silently label every span
in the home key.

THE HOME KEY IS TAKEN, NOT DETECTED (operator ruling 2026-07-22, implemented once in
`decorate_key.home_key`): a named work's home key comes from the catalogue, and the detector
supplies only the modulation map away and back. Where the catalogue states no one clean
major/minor key -- 207 of 1,226 movements -- the opening area keeps its DETECTED label and the
`method` says `detected`, never `anchored`. That is the whole reason the anchoring is worth
having: it is the one place the tonal spine touches an external fact.

BOTH LAYERS ARE WITHHELD FOR A MOVEMENT WITH NO BARS. Key areas are bar-keyed, and 24 movements
carry no bar because the corpus refused their metre rather than defaulting it to 4/4. Withholding
cascades: no key area means no local key, which means no harmonic grid, which means no roles and
no cadences. The counts are reported at every step so the cascade is visible rather than looking
like a corpus with no harmony.
"""
from __future__ import annotations

import bisect
import logging
import sqlite3

from corpus.tools.canonical import interpret_harmony, interpret_read
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_keyarea import KeyArea, anchor_home, key_areas
from corpus.tools.canonical.interpret_keyprofiles import key_name

logger = logging.getLogger("interpret_tonal")

KEYAREA_METHOD = "profile-window"
HARMONY_METHOD = "template+keyarea"

_KEYAREA_INSERT = ("INSERT INTO tKeyArea (movement, bar_lo, bar_hi, key, mode, method, "
                   "confidence, run_date) VALUES (?,?,?,?,?,?,?,?)")
_HARMONY_INSERT = ("INSERT INTO tHarmony (movement, onset, span, local_key, root_pc, quality, "
                   "inversion, bass_pc, function, method, confidence, run_date) "
                   "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)")


def build_key_areas(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tKeyArea`; returns {'movements','areas','anchored','no_bars','no_key'}."""
    report = {"movements": 0, "areas": 0, "anchored": 0, "no_bars": 0, "no_key": 0}
    for ref in interpret_read.movements(conn):
        rows = interpret_read.notes(conn, ref.movement)
        if interpret_read.bar_range(rows) is None:
            report["no_bars"] += 1
            continue
        home = home_key(conn, ref.movement)
        report["no_key"] += int(home is None)
        areas = _areas_for(rows, home)
        if not areas:
            continue
        conn.executemany(_KEYAREA_INSERT, [
            (ref.movement, a.bar_lo, a.bar_hi, a.key, a.mode, a.method, a.confidence,
             run_date) for a in areas])
        report["movements"] += 1
        report["areas"] += len(areas)
        report["anchored"] += sum(1 for a in areas if a.method == "anchored")
    conn.commit()
    logger.info("T1 key areas: %s", report)
    return report


def _areas_for(rows: list[DecoNote], home: tuple[int, str] | None) -> list[KeyArea]:
    detected = key_areas(rows)
    if home is None:
        return detected
    tonic, mode = home
    return anchor_home(detected, tonic, mode, key_name(tonic, mode))


def build_harmony(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tHarmony` from Tier-1 `tSlice` + T1 `tKeyArea`; returns counts."""
    report = {"movements": 0, "spans": 0, "no_keyarea": 0, "unplaced": 0}
    for ref in interpret_read.movements(conn):
        areas = _stored_areas(conn, ref.movement)
        if not areas:
            report["no_keyarea"] += 1
            continue
        rows = _harmonise(conn, ref.movement, areas, run_date)
        report["spans"] += rows[0]
        report["unplaced"] += rows[1]
        report["movements"] += int(rows[0] > 0)
    conn.commit()
    logger.info("T2 harmony: %s", report)
    return report


def _harmonise(conn: sqlite3.Connection, movement: int, areas: list[tuple],
               run_date: str) -> tuple[int, int]:
    """Returns (spans written, spans dropped for sitting in no key area)."""
    slices = [(float(o), frozenset(int(x) for x in ps.split(",") if x != ""), int(b))
              for o, ps, b in conn.execute(
                  "SELECT offset, pitchset, bass_pc FROM tSlice WHERE movement = ? "
                  "ORDER BY offset", (movement,))]
    if not slices:
        return 0, 0
    offsets, bars = _bar_map(interpret_read.notes(conn, movement))
    written: list[tuple] = []
    unplaced = 0
    for span in interpret_harmony.segment(slices):
        area = _area_at(_bar_at(span.onset, offsets, bars), areas)
        if area is None:
            unplaced += 1
            continue
        key, mode = area
        tonic = name_to_pc(key.split()[0])
        written.append((
            movement, span.onset, span.span, key, span.root_pc, span.quality,
            interpret_harmony.inversion(span.root_pc, span.bass_pc), span.bass_pc,
            interpret_harmony.function(span.root_pc, span.quality, tonic, mode),
            HARMONY_METHOD, span.confidence, run_date))
    conn.executemany(_HARMONY_INSERT, written)
    return len(written), unplaced


def _stored_areas(conn: sqlite3.Connection, movement: int) -> list[tuple]:
    return [(int(lo), int(hi), str(key), str(mode)) for lo, hi, key, mode in conn.execute(
        "SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo",
        (movement,))]


def _bar_map(rows: list[DecoNote]) -> tuple[list[float], list[int]]:
    """(offsets, bars) as two sorted parallel lists, for the offset -> bar lookup.

    A slice carries an offset; a key area is keyed by bar. Only notes that HAVE a bar go in --
    a movement with none never reaches here, because it got no key areas.
    """
    pairs = sorted({(n.offset, n.bar) for n in rows if n.bar is not None})
    return [p[0] for p in pairs], [p[1] for p in pairs]


def _bar_at(onset: float, offsets: list[float], bars: list[int]) -> int | None:
    if not offsets:
        return None
    i = bisect.bisect_right(offsets, onset + 1e-9) - 1
    return bars[max(i, 0)]


def _area_at(bar: int | None, areas: list[tuple]) -> tuple[str, str] | None:
    """The key area covering ``bar``.

    Falls through to the LAST area for a bar past the final one -- the windowed detector labels
    only bars that carry notes, so a slice sounding in a trailing rest bar belongs to the area
    that was in force. A bar BEFORE the first area, or no bar at all, gets nothing: there is no
    key in force yet, and inventing one would put a chord in a key the detector never saw.
    """
    if bar is None:
        return None
    for lo, hi, key, mode in areas:
        if lo <= bar <= hi:
            return key, mode
    last = areas[-1]
    return (last[2], last[3]) if bar > last[1] else None
