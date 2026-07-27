"""Faithfulness checks for the Tier-2 decoration (spec T7). Each HARD check returns a
VIOLATION COUNT over the built T1..T6 tables -- 0 means the invariant holds. Checks
recompute independently (they do not trust a stored label) so drift between columns is
caught. Falsifiable (E007): a synthetic row-set that violates the invariant makes the
count nonzero. Keys compare by PITCH CLASS, not string -- the corpus mixes enharmonic
spellings (Ab/G#), so a string compare would false-positive.
"""
from __future__ import annotations

import sqlite3

from analysis.decoration.music import name_to_pc
from analysis.interpret import cells
from analysis.interpret.chords import chord_pcs

_KNOWN = frozenset({"C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#",
                    "Ab", "A", "A#", "Bb", "B"})


def n_pieces(conn: sqlite3.Connection) -> int:
    return conn.execute("SELECT COUNT(*) FROM tPiece").fetchone()[0]


def home_anchor(conn: sqlite3.Connection) -> int:
    """Named pieces whose earliest key area is NOT the catalogue home key (pc + mode)."""
    bad = 0
    for pid, kp, km in conn.execute(
            "SELECT x.piece, x.value, m.value FROM tMeta x JOIN tMeta m ON m.piece = x.piece "
            "AND m.type = 'keymode' WHERE x.type = 'keypitch'"):
        if kp not in _KNOWN or km not in ("major", "minor"):
            continue
        row = conn.execute("SELECT key, mode FROM tKeyArea WHERE piece = ? ORDER BY bar_lo "
                           "LIMIT 1", (pid,)).fetchone()
        if row is None or name_to_pc(row[0].split()[0]) != name_to_pc(kp) or row[1] != km:
            bad += 1
    return bad


def dominant_lt(conn: sqlite3.Connection) -> int:
    """``function='dominant'`` spans whose local leading tone is NOT in the chord."""
    return sum(1 for lk, root, qual in conn.execute(
        "SELECT local_key, root_pc, quality FROM tHarmony WHERE function = 'dominant'")
        if (name_to_pc(lk.split()[0]) - 1) % 12 not in chord_pcs(int(root), qual))


def final_cadence(conn: sqlite3.Connection) -> int:
    """Pieces with notes that do NOT carry exactly one is_final cadence row (D017)."""
    return conn.execute(
        "SELECT COUNT(*) FROM tPiece p WHERE EXISTS (SELECT 1 FROM tNote n JOIN tTrack t "
        "ON n.track = t.ID WHERE t.piece = p.ID) AND (SELECT COUNT(*) FROM tCadence c WHERE "
        "c.piece = p.ID AND c.is_final = 1) != 1").fetchone()[0]


def distinctiveness(conn: sqlite3.Connection) -> int:
    """tCell rows whose label disagrees with the df rule."""
    n = n_pieces(conn)
    return sum(1 for df, lab in conn.execute("SELECT df, label FROM tCell")
               if lab != cells.label(df, n))


def cell_spans(conn: sqlite3.Connection) -> int:
    """tCellOccurrence rows with a backwards span (off_hi < off_lo)."""
    return conn.execute("SELECT COUNT(*) FROM tCellOccurrence WHERE off_hi < off_lo").fetchone()[0]


def head_count(conn: sqlite3.Connection) -> int:
    """Pieces carrying theme rows but not exactly one head."""
    return conn.execute("SELECT COUNT(*) FROM (SELECT piece FROM tTheme GROUP BY piece "
                        "HAVING SUM(role = 'head') != 1)").fetchone()[0]


def class_coverage(conn: sqlite3.Connection) -> int:
    """Pieces without exactly one in-vocab tPieceClass row."""
    dup = conn.execute("SELECT COUNT(*) FROM (SELECT piece FROM tPieceClass GROUP BY piece "
                       "HAVING COUNT(*) != 1)").fetchone()[0]
    voc = conn.execute(
        "SELECT COUNT(*) FROM tPieceClass WHERE form_type NOT IN "
        "('fugue','binary','ritornello','through_composed','ground') OR "
        "texture NOT IN ('imitative','homophonic','fortspinnung')").fetchone()[0]
    return dup + voc


HARD: tuple[tuple[str, object], ...] = (
    ("home_anchor", home_anchor), ("dominant_lt", dominant_lt),
    ("final_cadence", final_cadence), ("distinctiveness", distinctiveness),
    ("cell_spans", cell_spans), ("head_count", head_count),
    ("class_coverage", class_coverage))
