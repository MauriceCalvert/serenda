"""The voice EXCISION (operator ruling 2026-07-29, SPEC S4a) as a falsifiable gate.

The ruling is an ABSENCE: no tVoice table, no tNote.voice, no tEncoding.voices, no
voice_stamp, no phase 3. An absence needs a checker more than a presence does --
nothing fails when a column quietly comes back, and finding 0209's own lesson is that
the EMPTY table was already a trap, because it invites an analyst to filter on "proper
lines", which was measured three times to make the answer worse.

So: one check that the schema exposes no voice surface, and one REJECT fixture that
plants a surface and proves the detector fires (E007 -- a validator that has never
failed proves nothing).
"""
from __future__ import annotations

import sqlite3

from canonical_fixture import RAN_AT, fresh_db, make_file, off, on
from corpus.tools.canonical import canonical_views
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.midi_load.load_source import load_file


def _corpus_with_views(tmp_path) -> sqlite3.Connection:
    """A loaded corpus carrying every VIEW as well as every table: the excision has to
    hold on the surfaces consumers actually read, not only on the base schema."""
    conn = fresh_db()
    path = make_file(str(tmp_path / "bwv0846_01.mid"),
                     tracks=[[on(60), off(60, t=480)]])
    derivation = mint_derivation(conn, pass_name="load", version="test", ran_at=RAN_AT)
    load_file(conn, path=path, derivation=derivation, imported=RAN_AT)
    canonical_views.ensure_vmovement(conn)
    return conn


def _voice_surface(conn: sqlite3.Connection) -> list[str]:
    """Every table, view or column whose NAME claims a voice. Substring, not exact:
    `tVoice`, `voice`, `voices` and `voice_stamp` were four separate surfaces, and a
    roster of exact names is a roster someone extends without updating."""
    found = []
    for name, kind in conn.execute(
            "SELECT name, type FROM sqlite_master WHERE type IN ('table', 'view') "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        if "voice" in str(name).lower():
            found.append(f"{kind} {name}")
        found += [f"{name}.{r[1]}" for r in conn.execute(
            f"PRAGMA table_info({name})") if "voice" in str(r[1]).lower()]
    return sorted(found)


def check_the_schema_exposes_no_voice_surface(tmp_path) -> None:
    """The ruling as a gate rather than a memory: absence that nothing checks decays
    back into a socket someone fills."""
    conn = _corpus_with_views(tmp_path)
    assert _voice_surface(conn) == [], (
        "the canonical schema has re-grown a voice surface; SPEC S4 says the corpus "
        "records actuators and streams, and infers no lines")


def check_the_voice_surface_detector_finds_a_planted_one() -> None:
    """REJECT fixture: plant both shapes the excision removed -- the table and the
    column -- and the detector must name both."""
    conn = fresh_db()
    conn.execute("CREATE TABLE tVoice (ID INTEGER PRIMARY KEY, encoding INTEGER)")
    conn.execute("ALTER TABLE tEncoding ADD COLUMN voices INTEGER")
    assert _voice_surface(conn) == ["tEncoding.voices", "table tVoice"]


def check_the_selection_engine_knows_no_voice_criterion() -> None:
    """`most_voices` ranked a count of INFERRED lines and decided 0 of 1,226
    selections. A rule table naming it must now be REFUSED at load, not silently
    ignored -- a criterion that vanishes without a word is how the 223-piece kill
    happened (SPEC S4)."""
    from corpus.tools.canonical.selection_engine import RANKABLE, _KINDS
    assert "most_voices" not in _KINDS
    assert "voices" not in RANKABLE
