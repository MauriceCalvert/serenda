"""End-to-end checks for the Tier-2 PASS (phase 9): every layer fires, and each withholds.

The fixture is three bars of 4/4 in C major, two streams, closing V->I with the tonic on top --
chosen so a layer that produced nothing could not be mistaken for a layer that worked. What is
asserted is what the pass must never do, which for Tier 2 is not "produce this label" (labels may
move between runs, E008) but: cover what it can, withhold what the corpus does not support, and
never substitute a default for either.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from certify_fixture import RUN_DATE, build_decorated, build_interpreted
from corpus.tools.canonical.canonical_interpret import interpret_all
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES


def check_every_layer_is_populated(tmp_path: Path) -> None:
    """A Tier-2 run must fill the whole layer. An empty table reads downstream as 'this movement
    has none of those' rather than 'that layer did not run'."""
    conn, _db, _sources = build_interpreted(tmp_path)
    for table in INTERPRET_TABLES:
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        assert count > 0, f"{table} is empty after a Tier-2 pass"


def check_the_home_key_is_taken_from_the_catalogue(tmp_path: Path) -> None:
    """Operator ruling 2026-07-22. The detector supplies the modulation map; the CATALOGUE
    supplies the home. `method` stays 'detected' when the detector agreed unprompted."""
    conn, _db, _sources = build_interpreted(tmp_path)
    key, mode, method = conn.execute(
        "SELECT key, mode, method FROM tKeyArea ORDER BY bar_lo LIMIT 1").fetchone()
    assert (key, mode) == ("C major", "major"), (key, mode)
    assert method in ("detected", "anchored")


def check_the_final_cadence_is_recognised(tmp_path: Path) -> None:
    """The fixture closes bass G->C under a soprano C: a PAC, and exactly one is_final row."""
    conn, _db, _sources = build_interpreted(tmp_path)
    rows = conn.execute("SELECT type, strength, is_final, key FROM tCadence").fetchall()
    finals = [r for r in rows if r[2] == 1]
    assert len(finals) == 1, rows
    assert finals[0][0] == "PAC" and finals[0][1] == 5, finals


def check_sections_stay_inside_the_movements_own_bars(tmp_path: Path) -> None:
    """Bars are FILE-ABSOLUTE, so a section must never run outside the movement's own span. The
    retired code split 1..max_bar, which for a movement cut from a combined source put its
    exordium in a different movement entirely."""
    conn, _db, _sources = build_interpreted(tmp_path)
    lo, hi = conn.execute("SELECT MIN(bar), MAX(bar) FROM tNote").fetchone()
    for phase, bar_lo, bar_hi in conn.execute(
            "SELECT phase, bar_lo, bar_hi FROM tSection"):
        assert lo <= bar_lo <= bar_hi <= hi, (phase, bar_lo, bar_hi, lo, hi)


def check_roles_cover_every_decorated_note(tmp_path: Path) -> None:
    """A movement with harmony gets a role for every note. A partial role layer is
    indistinguishable from a corpus whose notes are all chord tones."""
    conn, _db, _sources = build_interpreted(tmp_path)
    notes = conn.execute("SELECT COUNT(*) FROM tNoteDeco").fetchone()[0]
    roles = conn.execute("SELECT COUNT(*) FROM tNoteRole").fetchone()[0]
    assert roles == notes, f"{roles} roles for {notes} decorated notes"


def check_the_occasion_is_read_not_guessed(tmp_path: Path) -> None:
    """The fixture's WORK carries genre 'prelude', so the occasion is stated. A movement
    whose title and work genre name no form gets NULL -- never a default.

    This reads the genre off `tWork.genre` through `vMovement.work_genre` (E16). It used to
    come from a `work_genres()` lookup that re-opened `bach_catalogue.yaml` during phase 9,
    which E11 forbids: after the build the DB is authoritative. The fixture's movement has
    no title of its own (its filename states no form), so this exercises the work-genre
    fallback specifically -- the half that moved."""
    conn, _db, _sources = build_interpreted(tmp_path)
    assert conn.execute("SELECT occasion FROM tMovementClass").fetchone()[0] == "prelude"


def check_every_movement_is_classified(tmp_path: Path) -> None:
    conn, _db, _sources = build_interpreted(tmp_path)
    movements = conn.execute("SELECT COUNT(*) FROM vMovement").fetchone()[0]
    classified = conn.execute("SELECT COUNT(*) FROM tMovementClass").fetchone()[0]
    assert classified == movements


def check_the_pass_is_re_runnable(tmp_path: Path) -> None:
    """Re-running must rebuild, not double. Tier 2's labels MAY move between runs (E008), but its
    CARDINALITY must not grow -- a pass that appended would silently mix two calibrations."""
    conn, _db, _sources = build_interpreted(tmp_path)
    before = [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in INTERPRET_TABLES]
    interpret_all(conn, run_date=RUN_DATE)
    after = [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
             for t in INTERPRET_TABLES]
    assert before == after, f"re-running changed the row counts: {before} -> {after}"


def check_a_movement_with_no_metre_withholds_the_bar_keyed_layers(tmp_path: Path) -> None:
    """The withholding cascade, which is the whole design: no trusted metre -> no bars -> no key
    areas -> no harmony -> no roles. The offset-based layers still run.

    24 of the built corpus's 1,226 movements are in this state. Blanking `bar` is exactly what
    phase 4 does for them, so this fixture reproduces the real condition rather than mocking it.
    """
    conn, _db, _sources = build_decorated(tmp_path, work_key="C major")
    conn.execute("UPDATE tNote SET bar = NULL, beat = NULL")
    conn.execute("UPDATE tNoteDeco SET beat_strength = NULL, on_beat = NULL")
    conn.execute("UPDATE tMovementMetric SET span_bars = NULL")
    reports = interpret_all(conn, run_date=RUN_DATE)
    assert reports["T1_keyareas"]["no_bars"] == 1
    assert reports["T2_harmony"]["no_keyarea"] == 1
    assert reports["T3_roles"]["no_harmony"] == 1
    assert reports["T4_cadences"]["no_bars"] == 1
    for table in ("tKeyArea", "tHarmony", "tNoteRole", "tCadence", "tSection"):
        assert conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0, table
    # ... and the offset-based layers are unaffected: a movement without a metre still has lines.
    assert conn.execute("SELECT COUNT(*) FROM tCellOccurrence").fetchone()[0] > 0
    assert conn.execute("SELECT COUNT(*) FROM tMovementClass").fetchone()[0] == 1


def check_an_undecorated_corpus_is_rejected(tmp_path: Path) -> None:
    """REJECT: Tier 2 over a corpus with no Tier 1. Every interval, weight and degree it reads
    comes from decoration, so interpreting without it would label nothing and report success."""
    conn, _db, _sources = build_decorated(tmp_path)
    conn.execute("DROP TABLE tNoteDeco")
    with pytest.raises(AssertionError, match="no complete decoration layer"):
        interpret_all(conn, run_date=RUN_DATE)


def check_an_empty_corpus_is_rejected(tmp_path: Path) -> None:
    """REJECT: a DB with no canonical movements.

    Unpreferring the movement is how that state is now reached: the verdict moved from
    `tEncoding.is_canonical` onto `tMovement.preferred` (E14), and vMovement filters on it."""
    conn, _db, _sources = build_decorated(tmp_path)
    conn.execute("UPDATE tMovement SET preferred = 0, preference_reason = NULL")
    with pytest.raises(AssertionError, match="no canonical movements"):
        interpret_all(conn, run_date=RUN_DATE)
