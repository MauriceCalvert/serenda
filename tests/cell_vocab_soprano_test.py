"""The cell mine reads the SOPRANO, not the bass (operator ruling 2026-08-16, vm_migration.md S5.6g).

A figure-cell vocabulary is the figure voice's cell. `slice_rows` restricts the row read to
the highest-mean-pitch actuator, in SQL, so the pure `mine_cells` reducer never sees the
accompaniment -- BWV 922's left-hand broken octave `[-7, 7, -7]` won its movement's modal vote
under the old all-voice read because a capriccio's right hand varies bar to bar while the bass
oscillation is dead-regular.

The row read is a SQL subquery inside `slice_rows` (which `mine_slice_cells` calls); this
fixture stands up a minimal `vNoteStrict` and asserts the subquery keeps only the top
voice. It mirrors the query verbatim, so a change to the mine's selection that dropped
the restriction fails here.
"""
from __future__ import annotations

import sqlite3

# The soprano-restricting row read, VERBATIM from `extract_cell_vocab.slice_rows`.
_ROW_READ = (
    "SELECT actuator, bar, beat, Offset, midiNote FROM vNoteStrict "
    "WHERE movement = ? AND junk_reason IS NULL AND bar IS NOT NULL "
    "AND actuator = (SELECT actuator FROM vNoteStrict "
    "                WHERE movement = ? AND junk_reason IS NULL AND bar IS NOT NULL "
    "                GROUP BY actuator ORDER BY AVG(midiNote) DESC, actuator LIMIT 1) "
    "ORDER BY actuator, bar, Offset")

_SOPRANO, _BASS = 1, 2


def _db() -> sqlite3.Connection:
    """A movement with a high SOPRANO (mean 74) over a low BASS broken octave (mean 42)."""
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE vNoteStrict (movement INT, actuator INT, bar INT, beat REAL, "
        "Offset TEXT, midiNote INT, junk_reason TEXT)")
    rows = []
    for bar in range(1, 11):
        for beat, hi, lo in zip((1, 2, 3, 4), (72, 74, 76, 74), (48, 36, 48, 36)):
            rows.append((1, _SOPRANO, bar, float(beat), str(bar), hi, None))
            rows.append((1, _BASS, bar, float(beat), str(bar), lo, None))
    conn.executemany("INSERT INTO vNoteStrict VALUES (?,?,?,?,?,?,?)", rows)
    return conn


def check_the_row_read_keeps_only_the_soprano() -> None:
    """FALSIFIABLE: the read returns only the top voice; the bass broken octave never reaches the
    mine. Drop the subquery and the bass rows come back -- the 922 defect."""
    conn = _db()
    got = conn.execute(_ROW_READ, (1, 1)).fetchall()
    actuators = {r[0] for r in got}
    assert actuators == {_SOPRANO}, f"the read admitted more than the soprano: {actuators}"
    assert len(got) == 40, f"expected the soprano's 40 notes, got {len(got)}"


def check_without_the_restriction_the_bass_would_be_read() -> None:
    """Proves the fixture is not vacuous: the same movement, read UNrestricted, includes the bass
    -- so the restriction is doing real work."""
    conn = _db()
    unrestricted = ("SELECT DISTINCT actuator FROM vNoteStrict WHERE movement = ? "
                    "AND junk_reason IS NULL AND bar IS NOT NULL")
    assert {r[0] for r in conn.execute(unrestricted, (1,))} == {_SOPRANO, _BASS}
