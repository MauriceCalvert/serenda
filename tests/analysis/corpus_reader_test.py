"""Falsifiable tests for the corpus reader (analysis_harness.md move A, S3.3):
the reader emits the QUANTISED Offset/Duration values ordered by the
(rawOffset, -midiNote, rawDuration) tuple -- the committed .note convention."""
from __future__ import annotations

import os

from analysis.io.corpus_reader import dur_name, load_piece, open_ro


def _a_piece(db: str) -> int:
    """Any piece of a LEGACY corpus. These checks are about the legacy reader's ordering
    and quantisation contract, so the corpus must stay legacy; which piece is immaterial,
    and picking it straight from vPiece avoids depending on selection machinery."""
    conn = open_ro(db)
    pid = conn.execute("SELECT MIN(ID) FROM vPiece").fetchone()[0]
    conn.close()
    assert pid is not None, f"{db}: vPiece is empty; not a legacy corpus?"
    return int(pid)


def check_reader_values_are_quantised_offset(telemann_db) -> None:
    pid = _a_piece(telemann_db)
    conn = open_ro(telemann_db)
    rows = load_piece(conn, pid).rows                     # whole piece
    ref = conn.execute("SELECT n.Offset, n.rawOffset FROM tNote n JOIN tTrack t "
                       "ON n.track = t.ID WHERE t.piece = ?", (pid,)).fetchall()
    assert len(rows) == len(ref)
    reader_off = sorted(round(r.offset, 6) for r in rows)
    db_off = sorted(round(o, 6) for o, _ in ref)
    db_raw = sorted(round(ro, 6) for _, ro in ref)
    assert reader_off == db_off                           # emits quantised Offset ...
    if db_off != db_raw:
        assert reader_off != db_raw                       # ... NOT rawOffset (off-grid piece)


def check_reader_order_matches_note_convention(telemann_db) -> None:
    pid = _a_piece(telemann_db)
    conn = open_ro(telemann_db)
    rows = load_piece(conn, pid).rows
    ref = [m for (m,) in conn.execute(
        "SELECT midiNote FROM (SELECT n.midiNote, ROW_NUMBER() OVER (PARTITION BY "
        "t.piece ORDER BY n.rawOffset, -n.midiNote, n.rawDuration) rn FROM tNote n "
        "JOIN tTrack t ON n.track = t.ID WHERE t.piece = ?) ORDER BY rn", (pid,))]
    assert [r.midi for r in rows] == ref


def check_limit_caps_window(telemann_db) -> None:
    pid = _a_piece(telemann_db)
    conn = open_ro(telemann_db)
    assert len(load_piece(conn, pid, limit=64).rows) == 64


def check_header_lowercase_keys(telemann_db) -> None:
    pid = _a_piece(telemann_db)
    conn = open_ro(telemann_db)
    header = load_piece(conn, pid).header
    for key in ("sourcefile", "inferpitch", "timenum", "timeden", "tempo", "tracks"):
        assert key in header, f"missing header key {key!r}"


def check_dur_name() -> None:
    assert dur_name(0.0625) == "16th"
    assert dur_name(0.25) == "quarter"
    assert dur_name(1.0) == "whole"
