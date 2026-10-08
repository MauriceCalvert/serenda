"""End-to-end checks for the decoration PASS (E007): schema, population, idempotence.

The pass was validated by hand over a 343 MB clone of the built corpus (1,226 movements,
2.1M decorated notes). These checks guard the same behaviour on a corpus small enough to
build in-test, so a regression fails here rather than only on a full run.

The fixture is a two-stream movement in G major, 4/4, with one note deliberately carrying
`durationDoubt` so the doubt path is populated rather than merely available.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from corpus.tools.canonical.canonical_decorate import (DECORATE_VERSION,
                                                       decorate_all)
from corpus.tools.canonical.decorate_read import read_movement

# (id, actuator, midi, onset_tick, release_tick, rawOffset, Duration, bar, beat, doubt).
# Two ACTUATORS, which is what the loader elides the file's two (track, channel) pairs
# into (E5/E6): the transport coordinates are dropped, the distinction they carried is
# kept. Bars start at 1 for the MOVEMENT (E2), which is where they start here.
_NOTES = (
    (1, 1, 67, 0,   240, 0.00, 0.25, 1, 1.0, 0),
    (2, 1, 71, 240, 480, 0.25, 0.25, 1, 2.0, 1),   # doubtful gate
    (3, 1, 74, 480, 720, 0.50, 0.25, 1, 3.0, 0),
    (4, 1, 67, 720, 960, 0.75, 0.25, 1, 4.0, 0),
    (5, 2, 55, 0,   960, 0.00, 1.00, 1, 1.0, 0),   # a second stream, sustained
)
_PPQ = 240


def _corpus(path: Path, work_key: str | None = "G major") -> str:
    conn = sqlite3.connect(str(path))
    conn.executescript("""
        CREATE TABLE tDerivation (ID INTEGER PRIMARY KEY, pass TEXT NOT NULL,
            version TEXT NOT NULL, ran_at TEXT NOT NULL, UNIQUE (pass, version));
        CREATE TABLE tWork (ID INTEGER PRIMARY KEY, work_key TEXT);
        CREATE TABLE tFile (ID INTEGER PRIMARY KEY, work INT, ppq INT);
        CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, file INT, ordinal INT,
            time_num INT, time_den INT, origin_tick INT NOT NULL DEFAULT 0,
            key TEXT, key_authority TEXT NOT NULL DEFAULT 'none');
        CREATE TABLE tMovementMetre (movement INT, at_tick INT, num INT, den INT);
        CREATE TABLE tActuator (ID INTEGER PRIMARY KEY, movement INT, ordinal INT);
        CREATE TABLE tNote (ID INTEGER PRIMARY KEY, actuator INT, midiNote INT,
            onset_tick INT, release_tick INT, rawOffset REAL, Offset REAL, Duration REAL,
            bar INT, beat REAL, durationDoubt INT);
        CREATE TABLE tNoteJunk (note INTEGER PRIMARY KEY, reason TEXT);
        INSERT INTO tFile VALUES (7, 1, 240);
        INSERT INTO tMovement (ID, file, ordinal, time_num, time_den)
            VALUES (1, 7, 1, 4, 4);
        INSERT INTO tActuator VALUES (1, 1, 1), (2, 1, 2);
        CREATE VIEW vMovement AS SELECT m.ID AS ID, f.work AS work, m.key AS key,
            m.key_authority AS key_authority FROM tMovement m JOIN tFile f ON f.ID = m.file;
    """)
    conn.execute("INSERT INTO tWork VALUES (1, ?)", (work_key,))
    # Offset mirrors rawOffset here: these fixtures are already on the grid, so the
    # quantised and un-quantised positions coincide.
    conn.executemany(
        "INSERT INTO tNote (ID, actuator, midiNote, onset_tick, release_tick, "
        "rawOffset, Offset, Duration, bar, beat, durationDoubt) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [(*n[:6], n[5], *n[6:]) for n in _NOTES])
    conn.commit()
    conn.close()
    return str(path)


def check_pass_populates_every_table(tmp_path: Path) -> None:
    """A decoration run must fill the whole layer, not a subset. A table left empty would
    read downstream as 'this movement has none of those' rather than 'the pass skipped'."""
    conn = sqlite3.connect(_corpus(tmp_path / "c.db"))
    decorate_all(conn, ran_at="2026-07-30T00:00:00")
    for table in ("tNoteDeco", "tSlice", "tVertical", "tMotion", "tStreamSpan",
                  "tMovementMetric", "tDurHist", "tFigureShape"):
        n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        assert n > 0, f"{table} is empty after a decoration pass"
    assert conn.execute("SELECT COUNT(*) FROM tNoteDeco").fetchone()[0] == len(_NOTES)


def check_every_row_carries_the_derivation_stamp(tmp_path: Path) -> None:
    """Spec principle 3: a judgement carries a stamp, so the pass that made it is
    nameable and the provenance gate can see it."""
    conn = sqlite3.connect(_corpus(tmp_path / "c.db"))
    derivation = decorate_all(conn, ran_at="2026-07-30T00:00:00")
    unstamped = conn.execute(
        "SELECT COUNT(*) FROM tNoteDeco WHERE derivation IS NOT ?", (derivation,)).fetchone()[0]
    assert unstamped == 0
    row = conn.execute("SELECT pass, version FROM tDerivation WHERE ID = ?",
                       (derivation,)).fetchone()
    assert row == ("decorate", DECORATE_VERSION)


def check_pass_is_idempotent(tmp_path: Path) -> None:
    """Re-running must reproduce the rows, not double them -- the pass rebuilds its own
    tables so a decoration change costs one pass, never a corpus re-import."""
    conn = sqlite3.connect(_corpus(tmp_path / "c.db"))
    first = decorate_all(conn, ran_at="2026-07-30T00:00:00")
    counts = [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("tNoteDeco", "tVertical", "tMotion")]
    second = decorate_all(conn, ran_at="2026-07-30T00:00:00")
    again = [conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
             for t in ("tNoteDeco", "tVertical", "tMotion")]
    assert first == second, "a re-run at the same version minted a second derivation"
    assert counts == again, f"re-running changed the row counts: {counts} -> {again}"


def check_the_doubt_survives_to_the_read_edge(tmp_path: Path) -> None:
    """The whole chain: a note whose gate overran is written with mel_doubt, and the two
    read policies then differ on it. This is what makes the forcing function meaningful
    on real data rather than only on a hand-built decoration table."""
    conn = sqlite3.connect(_corpus(tmp_path / "c.db"))
    decorate_all(conn, ran_at="2026-07-30T00:00:00")
    strict = {n.note_id: n for n in read_movement(conn, 1, policy="strict")}
    flagged = {n.note_id: n for n in read_movement(conn, 1, policy="flagged")}
    assert flagged[2].mel_doubt == 1, "the doubtful note lost its flag through the pass"
    assert flagged[2].mel_interval is not None
    assert strict[2].mel_interval is None, "strict served a doubtful interval"


def check_absent_catalogue_key_withholds_degree(tmp_path: Path) -> None:
    """200 movements carry no catalogue key. Degree is withheld for them; everything else
    still lands. Defaulting to C major would mislabel every degree in the movement."""
    conn = sqlite3.connect(_corpus(tmp_path / "c.db", work_key=None))
    decorate_all(conn, ran_at="2026-07-30T00:00:00")
    rows = conn.execute("SELECT degree, inflection, pitch_class, beat_strength "
                        "FROM tNoteDeco").fetchall()
    assert all(d is None and i is None for d, i, _, _ in rows), "a tonic was guessed"
    assert all(p is not None and b is not None for _, _, p, b in rows), "too much withheld"


def check_empty_corpus_is_rejected(tmp_path: Path) -> None:
    """REJECT: a DB with no canonical movements. Decorating nothing and reporting success
    is how an unfinished corpus passes for a decorated one."""
    conn = sqlite3.connect(_corpus(tmp_path / "c.db"))
    conn.execute("DELETE FROM tMovement")
    with pytest.raises(AssertionError, match="no canonical movements"):
        decorate_all(conn, ran_at="2026-07-30T00:00:00")
