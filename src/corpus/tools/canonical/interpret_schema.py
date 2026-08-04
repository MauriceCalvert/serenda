"""Tier-2 tables + views, keyed to movements and ACTUATORS (phase 9).

Replaces the seven per-layer `*_schema.py` modules of the retired `analysis/interpret/`,
which keyed on `piece` and `voice` -- both gone (SPEC sections 4a and 13). One module
because the layer is one schema: seven files each holding one CREATE TABLE made the
parallel-table design look like seven designs, and `decorate_schema` already sets the
precedent of one home per tier.

TIER 2 IS A DATED SNAPSHOT, NOT A DERIVATION. Every row carries `method` + `confidence` +
`run_date` instead of a `tDerivation` stamp, and that is deliberate (E008): a derivation id
is minted once per (pass, version), so re-running at an unchanged version reuses it -- which
is exactly right for Tier 1, whose contract is that a re-run reproduces the rows, and
exactly wrong for Tier 2, whose labels MAY move between runs because they are calibrated.
`run_date` is the marker that says which run a label came from; `confidence` is what a
consumer thresholds; `method` is what it blames.

THE LAYER ITSELF IS STAMPED ANYWAY -- one `tDerivation` row (pass 'interpret'), replaced on
every run by `interpret_all`, that no Tier-2 ROW references. That does not contradict the
paragraph above: the rows stay dated because their labels move; the stamp names which
VERSION of the interpret code last wrote the snapshot, so certify and the analysis engine
can refuse a layer the code has moved past instead of silently consuming it.

`rebuild` DROPs then CREATEs, so the pass is idempotent and separately re-runnable against an
existing corpus -- the same property decoration has, for the same reason.

BARS RESTART AT 1 FOR EACH MOVEMENT (E2/E13), and every bar-keyed table here shares that
axis. They used to be file-absolute -- a movement cut from a combined source started at bar
137 -- because the bar axis belonged to the source and a movement-relative bar was a consumer
derivation. There is no window to rebase from any more: a movement's notes are exactly the
notes under its actuators (E3), so `canonical_quantise` numbers from the movement's own first
onset.

THE STREAM IS `actuator`, a foreign key to `tActuator(ID)`, not a `'<track>:<channel>'`
label. The pair is elided at load and dropped (E5/E6); `decorate_schema` records the same
move and the reasoning for it.
"""
from __future__ import annotations

import sqlite3

# Order matters: drop views before their tables, create tables before views.
_TABLES: tuple[tuple[str, str], ...] = (
    # T1 -- the tonal spine. `method` is 'anchored' when the home area was forced to the
    # catalogue key, 'detected' when the detector agreed with it unprompted.
    ("tKeyArea",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "bar_lo INTEGER NOT NULL, bar_hi INTEGER NOT NULL, key TEXT NOT NULL, "
     "mode TEXT NOT NULL, method TEXT NOT NULL, confidence REAL NOT NULL, "
     "run_date TEXT NOT NULL"),
    # T2 -- the harmonic grid over Tier-1 slices.
    ("tHarmony",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "onset REAL NOT NULL, span REAL NOT NULL, local_key TEXT NOT NULL, "
     "root_pc INTEGER NOT NULL, quality TEXT NOT NULL, inversion INTEGER NOT NULL, "
     "bass_pc INTEGER NOT NULL, function TEXT NOT NULL, method TEXT NOT NULL, "
     "confidence REAL NOT NULL, run_date TEXT NOT NULL"),
    # T3 -- one role per decorated note. Keyed to tNote.ID and never mutating it.
    ("tNoteRole",
     "note_id INTEGER PRIMARY KEY REFERENCES tNote(ID) ON DELETE CASCADE, "
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), role TEXT NOT NULL, "
     "confidence REAL NOT NULL, flagged INTEGER NOT NULL, local_key TEXT, "
     "local_degree INTEGER, local_inflection INTEGER, method TEXT NOT NULL, "
     "run_date TEXT NOT NULL"),
    # T4 -- cadences + the coarse rhetorical phase map.
    ("tCadence",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "bar INTEGER NOT NULL, onset REAL NOT NULL, type TEXT NOT NULL, "
     "strength INTEGER NOT NULL, is_final INTEGER NOT NULL, key TEXT NOT NULL, "
     "method TEXT NOT NULL, confidence REAL NOT NULL, run_date TEXT NOT NULL"),
    ("tSection",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "phase TEXT NOT NULL, bar_lo INTEGER NOT NULL, bar_hi INTEGER NOT NULL, "
     "kind TEXT NOT NULL, method TEXT NOT NULL, confidence REAL NOT NULL, "
     "run_date TEXT NOT NULL"),
    # T5 -- the mined interval-cell vocabulary. tCell is a CORPUS-WIDE aggregate (df/idf
    # over movements), so it carries no movement key; tCellOccurrence locates each cell.
    ("tCell",
     "ID INTEGER PRIMARY KEY, n INTEGER NOT NULL, intervals TEXT NOT NULL, "
     "df INTEGER NOT NULL, tf INTEGER NOT NULL, idf REAL NOT NULL, label TEXT NOT NULL, "
     "method TEXT NOT NULL, run_date TEXT NOT NULL"),
    ("tCellOccurrence",
     "ID INTEGER PRIMARY KEY, cell INTEGER NOT NULL REFERENCES tCell(ID), "
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "actuator INTEGER NOT NULL REFERENCES tActuator(ID), "
     "off_lo REAL NOT NULL, off_hi REAL NOT NULL, method TEXT NOT NULL, "
     "run_date TEXT NOT NULL"),
    # T5 themes -- six roles over one head. `actuator` is NULL for exactly the MOVEMENT_ROLES
    # roles (`episode`), and that NULL is DECLARED rather than incidental: an episode is the
    # absence of the head from the WHOLE texture, so naming one stream for it would be a
    # location the label does not have. Invariant 11's licence permits the NULL only where the
    # role is episode and invariant 14 requires it there, so nothing rides on an unnamed absence
    # (the #0203 lesson). `ref_lo`/`ref_hi` is the head span on EVERY non-head row, episodes
    # included -- an episode's content is which material is missing.
    ("tTheme",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "actuator INTEGER REFERENCES tActuator(ID), "
     "off_lo REAL NOT NULL, off_hi REAL NOT NULL, role TEXT NOT NULL, "
     "ref_lo REAL NOT NULL, ref_hi REAL NOT NULL, "
     "method TEXT NOT NULL, confidence REAL NOT NULL, run_date TEXT NOT NULL"),
    # T6 -- one classification row per movement. Named tMovementClass, not tPieceClass:
    # the word `piece` is poisoned in this corpus (SPEC section 12) so a stale reader fails
    # loudly instead of misjoining ids.
    ("tMovementClass",
     "movement INTEGER PRIMARY KEY REFERENCES tMovement(ID), form_type TEXT NOT NULL, "
     "form_conf REAL NOT NULL, idiom TEXT NOT NULL, idiom_conf REAL NOT NULL, "
     "texture TEXT NOT NULL, texture_conf REAL NOT NULL, confidence REAL NOT NULL, "
     "occasion TEXT, method TEXT NOT NULL, run_date TEXT NOT NULL"),
)
# The header columns every Tier-2 view carries, so a reader never has to join vMovement to
# find out WHICH movement a label is about.
# No `m.variant`: a work's key is catalog + catalog_number and nothing else (E1), and
# `m.section` is the catalogue's section label, a different fact, not a stand-in for it.
_HEADER = ("m.catalog, m.catalog_number, m.work_title, m.work_genre, m.ordinal, "
           "m.movement_title, m.sourceFile")
_VIEWS: tuple[tuple[str, str], ...] = tuple(
    (f"v{table[1:]}", f"SELECT x.*, {_HEADER} FROM {table} x "
                      f"JOIN vMovement m ON m.ID = x.movement")
    for table in ("tKeyArea", "tHarmony", "tCadence", "tSection", "tTheme",
                  "tMovementClass")) + (
    ("vNoteRole",
     "SELECT r.*, n.midiNote, n.bar, n.beat, d.actuator, d.degree AS home_degree, "
     "d.mel_doubt, " + _HEADER + " FROM tNoteRole r JOIN tNote n ON n.ID = r.note_id "
     "JOIN vMovement m ON m.ID = r.movement "
     "LEFT JOIN tNoteDeco d ON d.note_id = r.note_id"),
    ("vCell",
     "SELECT o.movement, o.actuator, o.off_lo, o.off_hi, c.intervals, c.df, c.idf, c.label, "
     + _HEADER + " FROM tCellOccurrence o JOIN tCell c ON c.ID = o.cell "
     "JOIN vMovement m ON m.ID = o.movement"),
)
INTERPRET_TABLES: tuple[str, ...] = tuple(name for name, _ in _TABLES)
INTERPRET_VIEWS: tuple[str, ...] = tuple(name for name, _ in _VIEWS)
# Every movement-keyed table gets an index on `movement`: the Tier-2 builds and every
# consumer read one movement at a time, and without it each read scans the whole table (the
# same lesson decorate_schema records). tMovementClass leads its PK with movement already.
_MOVEMENT_INDEXED: tuple[str, ...] = ("tKeyArea", "tHarmony", "tNoteRole", "tCadence",
                                      "tSection", "tCellOccurrence", "tTheme")


def rebuild(conn: sqlite3.Connection) -> None:
    """Drop and recreate every Tier-2 table, index + view (idempotent, re-runnable)."""
    for name in INTERPRET_VIEWS:
        conn.execute(f"DROP VIEW IF EXISTS {name}")
    for name in reversed(INTERPRET_TABLES):
        conn.execute(f"DROP TABLE IF EXISTS {name}")
    for name, cols in _TABLES:
        conn.execute(f"CREATE TABLE {name} ({cols}) STRICT")
    for name in _MOVEMENT_INDEXED:
        conn.execute(f"CREATE INDEX i{name}_movement ON {name} (movement)")
    conn.execute("CREATE INDEX itCellOccurrence_cell ON tCellOccurrence (cell)")
    for name, body in _VIEWS:
        conn.execute(f"CREATE VIEW {name} AS {body}")
    conn.commit()


def present_tables(conn: sqlite3.Connection) -> frozenset[str]:
    """Which Tier-2 tables this DB carries (see `decorate_schema.present_tables`)."""
    live = {str(name) for (name,) in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'")}
    return frozenset(live & set(INTERPRET_TABLES))
