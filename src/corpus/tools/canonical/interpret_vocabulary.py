"""T5: the mined interval-cell vocabulary and the thematic layer (`tCell`, `tCellOccurrence`,
`tTheme`).

Replaces the retired `cells_build.py` and `theme_build.py`. One module because both read exactly
the same thing -- each stream's `mel_interval` sequence with its onsets and its doubt flags -- and
having read it twice was how their two `_voice_streams` helpers could drift apart on ordering
(A007). `streams_of` is that read, once.

NEITHER LAYER IS BAR-KEYED, so both run for all 1,226 movements, including the 24 whose metre the
corpus refused. Offsets are enough.

`tCell.df` counts MOVEMENTS and is a corpus-wide aggregate, so this pass is all-or-nothing: it
cannot be built for a subset and then extended, because every idf would then be computed against a
different N.
"""
from __future__ import annotations

import logging
import sqlite3

from corpus.tools.canonical import interpret_cells, interpret_read, interpret_theme
from corpus.tools.canonical.decorate_read import DecoNote

logger = logging.getLogger("interpret_vocabulary")

CELL_METHOD = "interval-ngram"
THEME_METHOD = "head-restatement"
_THEME_CONF = {"exact": 0.85, "contour": 0.5}
_EPS = 1e-9


def streams_of(rows: list[DecoNote]) -> list[tuple[int, list[int | None], list[float],
                                                   list[int]]]:
    """(actuator, intervals, offsets, doubts) per stream, in the Tier-1 (offset, midi) order.

    The three parallel lists share one axis by construction: they are read off the same ordered
    rows. The last note of a stream carries `mel_interval` None, which both consumers read as the
    line's end.
    """
    return [(actuator, [n.mel_interval for n in notes], [n.offset for n in notes],
             [n.mel_doubt for n in notes])
            for actuator, notes in sorted(interpret_read.by_stream(rows).items())]


def build_cells(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tCell` + `tCellOccurrence`; returns counts.

    TWO PASSES over the movements, deliberately. `idf` needs `df` over the WHOLE corpus before any
    cell row can be written, so the aggregate has to complete first -- but holding every movement's
    notes to avoid the second read would mean 2.1M note objects resident at once. Re-reading is
    cheap (the `movement` index makes each read a range scan) and bounded; the resident set is one
    movement plus the cell table.
    """
    aggregate, witnesses = _aggregate(conn)
    cell_id = _insert_cells(conn, aggregate, witnesses, run_date)
    written = 0
    for ref in interpret_read.movements(conn):
        rows = [(cell_id[o.intervals], ref.movement, actuator, o.off_lo, o.off_hi,
                 CELL_METHOD, run_date)
                for actuator, ivs, offs, doubts in streams_of(
                    interpret_read.notes(conn, ref.movement))
                for o in interpret_cells.cells(ivs, offs, doubts)]
        conn.executemany(
            "INSERT INTO tCellOccurrence (cell, movement, actuator, off_lo, off_hi, method, "
            "run_date) VALUES (?,?,?,?,?,?,?)", rows)
        written += len(rows)
    conn.commit()
    report = {"movements": witnesses, "cells": len(aggregate), "occurrences": written}
    logger.info("T5 cells: %s", report)
    return report


def _aggregate(conn: sqlite3.Connection) -> tuple[dict[tuple[int, ...], tuple[int, int]], int]:
    """(intervals -> (term frequency, document frequency), witness movement count).

    `df` counts DISTINCT movements, so it is accumulated as the last-seen movement per cell rather
    than as a set of them: the cells are mined movement by movement in id order, so a cell's
    movement count increments exactly when the current movement differs from the one that last
    incremented it. A set per cell would be correct too and cost a set of ints for each of ~1M
    cells.
    """
    counts: dict[tuple[int, ...], list[int]] = {}
    witnesses = 0
    for ref in interpret_read.movements(conn):
        seen_here = False
        for _stream, ivs, offs, doubts in streams_of(interpret_read.notes(conn, ref.movement)):
            for occurrence in interpret_cells.cells(ivs, offs, doubts):
                entry = counts.setdefault(occurrence.intervals, [0, 0, -1])
                entry[0] += 1                                   # term frequency
                if entry[2] != ref.movement:
                    entry[1] += 1                               # document frequency
                    entry[2] = ref.movement
                seen_here = True
        witnesses += int(seen_here)
    return {ivs: (tf, df) for ivs, (tf, df, _last) in counts.items()}, witnesses


def _insert_cells(conn: sqlite3.Connection, aggregate: dict, n_movements: int,
                  run_date: str) -> dict[tuple[int, ...], int]:
    assert n_movements > 0 or not aggregate, (
        "cells were mined but no movement was counted as a witness -- idf would divide by zero. "
        "Both counts come from the same walk, so this means one of them was filtered afterwards.")
    out: dict[tuple[int, ...], int] = {}
    for intervals, (tf, df) in sorted(aggregate.items()):
        out[intervals] = int(conn.execute(
            "INSERT INTO tCell (n, intervals, df, tf, idf, label, method, run_date) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (len(intervals), ",".join(map(str, intervals)), df, tf,
             interpret_cells.idf(df, n_movements),
             interpret_cells.label(df, n_movements), CELL_METHOD, run_date)).lastrowid)
    return out


def build_themes(conn: sqlite3.Connection, *, run_date: str) -> dict[str, int]:
    """Populate `tTheme`; returns counts by role."""
    report = {"movements": 0, "head": 0, "subject": 0, "answer": 0, "no_head": 0}
    for ref in interpret_read.movements(conn):
        streams = [s for s in streams_of(interpret_read.notes(conn, ref.movement))
                   if len(s[2]) > interpret_theme.HEAD]
        if not streams:
            report["no_head"] += 1
            continue
        rows = _theme_rows(ref.movement, streams, run_date, report)
        if rows is None:
            report["no_head"] += 1
            continue
        conn.executemany(
            "INSERT INTO tTheme (movement, actuator, off_lo, off_hi, role, ref_lo, ref_hi, "
            "method, confidence, run_date) VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
        report["movements"] += 1
    conn.commit()
    logger.info("T5 themes: %s", report)
    return report


def _theme_rows(movement: int, streams: list[tuple], run_date: str,
                report: dict) -> list[tuple] | None:
    head_actuator, ivs, offs, doubts = min(streams, key=lambda s: (s[2][0], s[0]))
    head = interpret_theme.head_ivs(ivs, doubts)
    if head is None:
        return None
    head_lo, head_hi = offs[0], offs[interpret_theme.HEAD]
    allow_contour = interpret_theme.is_shapely(head)
    matches = [m for actuator, s_ivs, s_offs, s_doubts in streams
               for m in interpret_theme.restatements(head, actuator, s_ivs, s_offs,
                                                     s_doubts, allow_contour)
               if not (actuator == head_actuator and abs(m.off_lo - head_lo) < _EPS)]
    report["head"] += 1
    rows = [(movement, head_actuator, head_lo, head_hi, "head", head_lo, head_hi,
             THEME_METHOD, 0.9, run_date)]
    answered = False
    for m in sorted(matches, key=lambda x: (x.off_lo, x.actuator)):
        role, conf = "subject", _THEME_CONF[m.quality]
        if not answered and m.actuator != head_actuator:
            role, conf, answered = "answer", 0.5, True
        report[role] += 1
        rows.append((movement, m.actuator, m.off_lo, m.off_hi, role, head_lo, head_hi,
                     THEME_METHOD, conf, run_date))
    return rows
