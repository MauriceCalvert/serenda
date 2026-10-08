"""T4: cadences + the coarse rhetorical phase map (`tCadence`, `tSection`).

Replaces the retired `cadence_build.py`. The final cadence is classified in the HOME key from the
Tier-1 degree; interior cadences in the LOCAL key -- its degrees from T3 and its MODE from the
key area the arrival lands in (dcml_programme.md S4: the home mode called a minor area's
Phrygian close a plain HC and a major area's 6 -> 5 bass Phrygian) -- at a rhythmic arrest OR at
an elided authentic close the arrest arm cannot see (#0326 -- see `interpret_cadence_scan`).

Two things the re-key settles:

  * THE HOME MODE COMES FROM THE CATALOGUE, or from the movement's own opening key area when the
    catalogue states none. The retired version fell back to `"major", "C major"` when both were
    missing -- a default tonic, which mislabels every degree comparison built on it. There is no
    such fallback here: a movement with neither is skipped and counted, because a cadence
    classified against an invented key is not a weaker answer, it is a wrong one.
  * SECTIONS TAKE THE MOVEMENT'S OWN BAR SPAN, not `1..max_bar`. Bars are file-absolute, so a
    movement cut from a combined source runs 137..180 and the old thirds-split would have placed
    its exordium in a different movement (see `interpret_section`).
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical import (interpret_cadence, interpret_cadence_scan,
                                    interpret_read, interpret_score_labels, interpret_section)
from corpus.tools.canonical.decorate_key import home_key
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_keyprofiles import key_name

logger = logging.getLogger("interpret_cadences")

CADENCE_METHOD = "degree-arrival"
_CADENCE_INSERT = ("INSERT INTO tCadence (movement, bar, onset, type, strength, is_final, key, "
                   "method, confidence, run_date) VALUES (?,?,?,?,?,?,?,?,?,?)")
_SECTION_INSERT = ("INSERT INTO tSection (movement, phase, bar_lo, bar_hi, kind, method, "
                   "confidence, run_date) VALUES (?,?,?,?,?,?,?,?)")


def build_cadences(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tCadence` + `tSection`; returns counts including every skip reason."""
    report = {"movements": 0, "cadences": 0, "interior": 0, "final_unknown": 0,
              "sections": 0, "no_bars": 0, "no_key": 0, "no_bass": 0, "transcribed": 0}
    labelled = interpret_score_labels.labelled_movements(conn)
    for ref in interpret_read.movements(conn):
        rows = interpret_read.notes(conn, ref.movement)
        span = interpret_read.bar_range(rows)
        if span is None:
            report["no_bars"] += 1
            continue
        home = _home(conn, ref.movement)
        if home is None:
            report["no_key"] += 1
            continue
        _movement(conn, ref.movement, rows, span, home, run_date, report,
                  transcribed=ref.movement in labelled)
    conn.commit()
    logger.info("T4 cadences: %s", report)
    return report


def _movement(conn: sqlite3.Connection, movement: int, rows: list[DecoNote],
              span: tuple[int, int], home: tuple[str, str], run_date: str,
              report: dict, *, transcribed: bool) -> None:
    mode, home_label = home
    areas = _areas(conn, movement)
    local = _local_degrees(conn, movement)
    cadences, unknown = (_transcribed_rows(conn, movement, run_date) if transcribed else
                         _cadence_rows(rows, mode, home_label, areas, local, movement, run_date))
    report["transcribed"] += int(transcribed)
    if cadences is None:
        report["no_bass"] += 1
        return
    conn.executemany(_CADENCE_INSERT, cadences)
    sections = [(movement, s.phase, s.bar_lo, s.bar_hi, s.kind, CADENCE_METHOD, s.confidence,
                 run_date)
                for s in interpret_section.sections(areas, span[0], span[1])]
    conn.executemany(_SECTION_INSERT, sections)
    report["movements"] += 1
    report["cadences"] += len(cadences)
    report["interior"] += len(cadences) - 1
    report["final_unknown"] += unknown
    report["sections"] += len(sections)


def _cadence_rows(rows: list[DecoNote], mode: str, home_label: str, areas: list[tuple],
                  local: dict[int, int | None], movement: int,
                  run_date: str) -> tuple[list[tuple] | None, int]:
    bass = interpret_read.lowest_stream(rows)
    median = interpret_cadence_scan.median_duration(rows)
    final = interpret_cadence_scan.final_arrival(rows, bass)
    if final is None or final.bar is None:
        return None, 0
    ctype = interpret_cadence.classify(final.approach_deg, final.arrival_deg,
                                       final.soprano_deg, mode)
    out = [_row(movement, interpret_cadence.make(final.bar, final.onset, ctype, True),
                home_label, run_date)]
    for arrival in interpret_cadence_scan.interior_arrivals(rows, bass, median, final.onset,
                                                            local):
        if arrival.bar is None:
            continue
        key = _area_key(arrival.bar, areas, home_label)
        itype = interpret_cadence.classify(arrival.approach_deg, arrival.arrival_deg,
                                           arrival.soprano_deg, key.split()[1])
        if itype == interpret_cadence.UNKNOWN:
            continue
        out.append(_row(movement,
                        interpret_cadence.make(arrival.bar, arrival.onset, itype, False),
                        key, run_date))
    return out, int(ctype == interpret_cadence.UNKNOWN)


def _transcribed_rows(conn: sqlite3.Connection, movement: int,
                      run_date: str) -> tuple[list[tuple], int]:
    """An expert score's cadences (`interpret_score_labels`, dcml_programme.md S2), at the
    strength the type carries and the transcription's confidence."""
    out = []
    for bar, onset, ctype, key, is_final in interpret_score_labels.cadence_rows(
            interpret_score_labels.labels(conn, movement)):
        cadence = interpret_cadence.make(bar, onset, ctype, bool(is_final))
        out.append((movement, bar, onset, ctype, cadence.strength, is_final, key,
                    interpret_score_labels.METHOD, interpret_score_labels.CONFIDENCE, run_date))
    return out, 0


def _row(movement: int, cadence: interpret_cadence.Cadence, key: str,
         run_date: str) -> tuple:
    return (movement, cadence.bar, cadence.onset, cadence.ctype, cadence.strength,
            int(cadence.is_final), key, CADENCE_METHOD, cadence.confidence, run_date)


def _home(conn: sqlite3.Connection, movement: int) -> tuple[str, str] | None:
    """(mode, key label) for the movement: the catalogue's key, else its opening key area.

    None when neither exists. The retired build defaulted to C major here; a default tonic makes
    every degree comparison downstream wrong while looking exactly like a real answer.
    """
    catalogue = home_key(conn, movement)
    if catalogue is not None:
        tonic, mode = catalogue
        return mode, key_name(tonic, mode)
    row = conn.execute("SELECT key, mode FROM tKeyArea WHERE movement = ? ORDER BY bar_lo "
                       "LIMIT 1", (movement,)).fetchone()
    return (str(row[1]), str(row[0])) if row is not None else None


def _areas(conn: sqlite3.Connection, movement: int) -> list[tuple[int, int, str]]:
    return [(int(lo), int(hi), str(key)) for lo, hi, key in conn.execute(
        "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo",
        (movement,))]


def _local_degrees(conn: sqlite3.Connection, movement: int) -> dict[int, int | None]:
    return {int(nid): (None if deg is None else int(deg)) for nid, deg in conn.execute(
        "SELECT note_id, local_degree FROM tNoteRole WHERE movement = ?", (movement,))}


def _area_key(bar: int, areas: list[tuple[int, int, str]], default: str) -> str:
    for lo, hi, key in areas:
        if lo <= bar <= hi:
            return key
    return default
