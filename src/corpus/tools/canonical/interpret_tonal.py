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

BOTH LAYERS ARE WITHHELD FOR A MOVEMENT WITH NO BARS. Key areas are bar-keyed, and 92 movements
(2026-08-03 corpus: 80 with no stated metre, 12 whose stated metre yields no usable map) carry
no bar because the corpus refused their metre rather than defaulting it to 4/4. Withholding
cascades: no key area means no local key, which means no harmonic grid, which means no roles and
no cadences. The counts are reported at every step so the cascade is visible rather than looking
like a corpus with no harmony.

THE HARMONY LAYER ALSO WITHHOLDS PER WINDOW (harmonic_grammar_campaign.md section 5.7,
element 6): a beat window whose
pitch content names no root confidently gets no chord, and a stretch of them between two
different-root spans stays uncovered. `build_harmony` reports the window arithmetic so the
silence is countable, and certify gates its share per movement.
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical import (interpret_chords, interpret_harmony, interpret_read,
                                    interpret_score_labels)
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_music import name_to_pc
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.decorate_rows import movement_metre
from corpus.tools.canonical.interpret_keyarea import KeyArea, anchor_home, key_areas
from corpus.tools.canonical.interpret_keyprofiles import key_name

logger = logging.getLogger("interpret_tonal")

KEYAREA_METHOD = "profile-window"
HARMONY_METHOD = "beatwindow+keyarea"

_KEYAREA_INSERT = ("INSERT INTO tKeyArea (movement, bar_lo, bar_hi, key, mode, method, "
                   "confidence, run_date) VALUES (?,?,?,?,?,?,?,?)")
_HARMONY_INSERT = ("INSERT INTO tHarmony (movement, onset, span, local_key, root_pc, quality, "
                   "inversion, bass_pc, function, method, confidence, run_date) "
                   "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)")


def build_key_areas(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tKeyArea`; returns {'movements','areas','anchored','no_bars','no_key'}."""
    report = {"movements": 0, "areas": 0, "anchored": 0, "no_bars": 0, "no_key": 0}
    labelled = interpret_score_labels.labelled_movements(conn)
    for ref in interpret_read.movements(conn):
        rows = interpret_read.notes(conn, ref.movement)
        bars = interpret_read.bar_range(rows)
        if bars is None:
            report["no_bars"] += 1
            continue
        home = home_key(conn, ref.movement)
        report["no_key"] += int(home is None)
        areas = (interpret_score_labels.key_areas(
                     interpret_score_labels.labels(conn, ref.movement), last_bar=bars[1])
                 if ref.movement in labelled else _areas_for(rows, home))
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
    """Populate `tHarmony` from the decorated notes + T1 `tKeyArea`; returns counts.

    `windows`/`named`/`absorbed` are the beat-window arithmetic summed over the corpus
    (`interpret_harmony.HarmonyReading`); `windows - named - absorbed` is the withheld
    coverage the certify gate bands per movement. `quality_ties` counts runs whose quality
    fell to declared template order because no window ever stated a third."""
    report = {"movements": 0, "spans": 0, "no_keyarea": 0, "unplaced": 0,
              "windows": 0, "named": 0, "absorbed": 0, "quality_ties": 0, "transcribed": 0}
    labelled = interpret_score_labels.labelled_movements(conn)
    for ref in interpret_read.movements(conn):
        areas = _stored_areas(conn, ref.movement)
        if not areas:
            report["no_keyarea"] += 1
            continue
        if ref.movement in labelled:
            conn.executemany(_HARMONY_INSERT, interpret_score_labels.harmony_inserts(
                conn, ref.movement, run_date))
            report["transcribed"] += 1
            continue
        written, unplaced, reading = _harmonise(conn, ref.movement, areas, run_date)
        report["spans"] += written
        report["unplaced"] += unplaced
        report["movements"] += int(written > 0)
        report["windows"] += reading.windows
        report["named"] += reading.named
        report["absorbed"] += reading.absorbed
        report["quality_ties"] += reading.quality_ties
    conn.commit()
    logger.info("T2 harmony: %s", report)
    return report


def _harmonise(conn: sqlite3.Connection, movement: int, areas: list[tuple],
               run_date: str) -> tuple[int, int, interpret_harmony.HarmonyReading]:
    """Returns (spans written, spans dropped for sitting in no key area, the reading).

    A movement with key areas necessarily carried bars, and bars come from a usable metre
    map, so `read_harmony`'s own assert on the map cannot fire here -- the withholding
    cascade already excluded the movements it would fire on."""
    rows = interpret_read.notes(conn, movement)
    metre = movement_metre(conn, movement)
    reading = interpret_harmony.read_harmony(rows, metre)
    written: list[tuple] = []
    unplaced = 0
    for span in reading.spans:
        area = _area_at(span.bar, areas)
        if area is None:
            unplaced += 1
            continue
        key, mode = area
        tonic = name_to_pc(key.split()[0])
        written.append((
            movement, span.onset, span.span, key, span.root_pc, span.quality,
            interpret_chords.inversion(span.root_pc, span.bass_pc), span.bass_pc,
            interpret_chords.function(span.root_pc, span.quality, tonic, mode),
            HARMONY_METHOD, span.confidence, run_date))
    conn.executemany(_HARMONY_INSERT, written)
    return len(written), unplaced, reading


def _stored_areas(conn: sqlite3.Connection, movement: int) -> list[tuple]:
    return [(int(lo), int(hi), str(key), str(mode)) for lo, hi, key, mode in conn.execute(
        "SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo",
        (movement,))]


def _area_at(bar: int, areas: list[tuple]) -> tuple[str, str] | None:
    """The key area covering ``bar``.

    Falls through to the LAST area for a bar past the final one -- the windowed detector labels
    only bars that carry notes, so a span opening in a trailing rest bar belongs to the area
    that was in force. A bar BEFORE the first area gets nothing: there is no key in force yet,
    and inventing one would put a chord in a key the detector never saw.
    """
    for lo, hi, key, mode in areas:
        if lo <= bar <= hi:
            return key, mode
    last = areas[-1]
    return (last[2], last[3]) if bar > last[1] else None
