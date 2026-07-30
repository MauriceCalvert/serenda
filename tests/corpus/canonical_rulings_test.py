"""The operator rulings of 2026-07-28 (D1, D2, D10 views) as falsifiable checks.

D5, D6, D11 and M17 are pinned where they live -- selection reasons in
canonical_select_test, the gate model in canonical_quantise_test, the window-provenance
gate in canonical_certify_test, the 2026-07-29 voice excision in
canonical_excision_test. What is left here is what those files have no home for:
identity under a foreign catalogue, the variant-family work, and the strict views that
make D10's deviation safe.
"""
from __future__ import annotations

import os

from canonical_fixture import RAN_AT, fresh_db, make_file, off, on
from corpus.tools.canonical import canonical_views
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.midi_load.load_source import load_file
from corpus.tools.canonical.movement_segment import segment_all
from corpus.tools.canonical.source_names import load_movement_rules, parse_source_name
from corpus.tools.canonical.work_identify import resolve_work

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES_PATH = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "movement_rules.yaml"))


def _rules():
    return load_movement_rules(_RULES_PATH)


def _load(conn, tmp_path, *, name: str, tracks) -> None:
    path = make_file(str(tmp_path / name), tracks=tracks)
    derivation = mint_derivation(conn, pass_name="load", version="test", ran_at=RAN_AT)
    load_file(conn, path=path, derivation=derivation, imported=RAN_AT)


# ---------------------------------------------------------------- D1: foreign works

def check_foreign_catalogues_are_identified_not_discarded() -> None:
    """Wq / H / F / BWV Anh get their own catalogue so "JSB only" stays a QUERY."""
    # The Anh case claims NO ordinal on purpose: its final segment carries its own
    # catalogue number, which makes the leading '2.' the notebook's collection
    # position, not a movement -- the same trap the BWV rule already refuses.
    cases = (("18 Probestucke_Wq.63, No.1-12 - No.6 in F, H.75 - 1.Allegro.mid",
              "H", "75", 1),
             ("3 Fantasias_Wq.117, Nos.11-13 - 2.Fantasia in D, Wq.117, No.12.mid",
              "Wq", "117", 2),
             ("Anna Magdalena Notebook_BWV Anh.113-32 - 2.Menuet in G, "
              "BWV Anh.114.mid", "BWV Anh", "114", None))
    for filename, catalog, number, ordinal in cases:
        name = parse_source_name("X/" + filename, rules=_rules())
        assert (name.catalog, name.number, name.ordinal) == (catalog, number, ordinal)


def check_a_key_letter_is_never_read_as_a_catalogue_number() -> None:
    """REJECT: 'in F-' and 'No.6 in F' are KEYS. Only 'F.' plus digits is the W.F.
    Bach catalogue, or every F major piece in the corpus becomes a W.F. Bach work."""
    name = parse_source_name("X/Prelude in F- (no catalogue).mid", rules=_rules())
    assert name.catalog == "" and name.number == ""


def check_a_shared_foreign_number_splits_on_its_collection_position() -> None:
    """The twelve W.F. Bach polonaises all cite F.12 and differ only by 'No.N'.
    Without absorbing that number they would claim ordinal 1 of ONE work and merge
    into a single movement -- the 223-piece failure mode in miniature."""
    two = parse_source_name(
        "X/12 Polonaises for keyboard_F.12 - Polonaise No.2 in G.mid", rules=_rules())
    ten = parse_source_name(
        "X/12 Polonaises for keyboard_F.12 - Polonaise No.10 in F-.mid", rules=_rules())
    assert two.catalog == ten.catalog == "F"
    assert two.number == "12 No.2" and ten.number == "12 No.10"


def check_a_head_ordinal_keeps_the_collection_number_out_of_the_work_key() -> None:
    """The mirror case: where the filename already claims a movement, 'No.6' is the
    work's position in its collection and absorbing it would split one work in two."""
    name = parse_source_name(
        "X/18 Probestucke_Wq.63 - No.6 in F, H.75 - 1.Allegro di molto.mid",
        rules=_rules())
    assert name.number == "75" and name.ordinal == 1


def check_foreign_source_yields_a_work_and_a_movement(tmp_path) -> None:
    conn = fresh_db()
    _load(conn, tmp_path, name="12 Polonaises for keyboard_F.12 - Polonaise No.2.mid",
          tracks=[[on(60), off(60, t=480)]])
    report = segment_all(conn, rules_path=_RULES_PATH, ran_at=RAN_AT)
    assert report.unidentified == () and report.movements == 1
    row = conn.execute(
        "SELECT catalog, catalog_number, catalog_row FROM tWork").fetchone()
    # catalog_row NULL: bach_catalogue.yaml holds BWV only, so the filename is this
    # work's whole provenance and the schema must say so rather than invent a row.
    assert row[0] == "F" and row[1] == "12 No.2" and row[2] is None


# ------------------------------------------------------------ D2: variant families

def check_a_versioned_only_key_gets_a_family_work() -> None:
    """BWV4 exists in the catalogue only as 4.1 and 4.2. The filename says BWV4, so
    the work is represented at THAT level; picking a version would be defaulting."""
    conn = fresh_db()
    for variant, row in ((".1", 10), (".2", 20)):
        conn.execute(
            "INSERT INTO tWork (catalog, catalog_number, variant, title, catalog_row) "
            "VALUES ('BWV', '4', ?, 'Christ lag in Todes Banden', ?)", (variant, row))
    match = resolve_work(conn, number="4", letter="")
    assert match.kind == "variant_family" and "family work" in match.note
    family = conn.execute(
        "SELECT variant, catalog_row, title FROM tWork WHERE ID = ?",
        (match.work_id,)).fetchone()
    assert family[0] == "" and family[1] is None
    assert family[2] == "Christ lag in Todes Banden"


def check_the_family_work_is_minted_once_for_many_sources() -> None:
    """REJECT of a per-source mint: two files of BWV4 must land on ONE work, or the
    movement identity (work, ordinal) splits and the duplicates stop being duplicates."""
    conn = fresh_db()
    conn.execute("INSERT INTO tWork (catalog, catalog_number, variant, title, "
                 "catalog_row) VALUES ('BWV', '4', '.1', 'Cantata', 10)")
    first = resolve_work(conn, number="4", letter="")
    second = resolve_work(conn, number="4", letter="")
    assert first.work_id == second.work_id
    assert conn.execute("SELECT COUNT(*) FROM tWork").fetchone()[0] == 2


def check_an_unversioned_key_is_untouched() -> None:
    """The common case must not acquire a family row: BWV846 has one catalogue row
    and that row IS the work, provenance included."""
    conn = fresh_db()
    conn.execute("INSERT INTO tWork (catalog, catalog_number, variant, title, "
                 "catalog_row) VALUES ('BWV', '846', '', 'Prelude and Fugue', 5)")
    match = resolve_work(conn, number="846", letter="")
    assert match.kind == "exact" and match.note == ""
    assert conn.execute("SELECT COUNT(*) FROM tWork").fetchone()[0] == 1


# ------------------------------------------------- D10: the strict views (deviation)

def _corpus_with_doubt(tmp_path, *, doubt: int, notes: int):
    conn = fresh_db()
    _load(conn, tmp_path, name="bwv0846_01.mid",
          tracks=[[on(60), off(60, t=480), on(62), off(62, t=480)]])
    stamp = mint_derivation(conn, pass_name="movement_segment", version="test",
                            ran_at=RAN_AT)
    conn.execute("INSERT INTO tWork (catalog, catalog_number, variant, title) "
                 "VALUES ('BWV', '846', '', 'Prelude')")
    conn.execute(
        "INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
        "boundary_confidence, derivation) VALUES (1, 1, '', 'filename', 0.95, ?)",
        (stamp,))
    conn.execute(
        "INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, channels, "
        "notes, duration_doubt, is_canonical, canonical_reason) "
        "VALUES (1, 1, 0, 100000, 1, 1, ?, ?, 1, 'only_encoding')", (notes, doubt))
    conn.execute("UPDATE tNote SET Duration = 0.25")
    canonical_views.ensure_vmovement(conn)
    return conn


def check_vmovement_exposes_the_doubt_ratio(tmp_path) -> None:
    """D10's deviation is only safe if the danger is visible: no consumer may read a
    movement without seeing how much of its duration data is a guess."""
    conn = _corpus_with_doubt(tmp_path, doubt=50, notes=100)
    row = conn.execute("SELECT duration_doubt, duration_doubt_ratio, "
                       "duration_over_budget FROM vMovement").fetchone()
    assert row[0] == 50 and abs(row[1] - 0.5) < 1e-9 and row[2] == 1


def check_each_strict_view_withholds_at_its_own_level(tmp_path) -> None:
    """D10 as a QUERY (S1.1: clean is a named selection, not a smaller copy) -- but
    aggregate and per-note are DIFFERENT questions.

    An over-budget encoding drops out of vMovementStrict, because the movement is the
    unit there. Its individual notes keep the durations the corpus stamped EXACT:
    withholding those would discard a measurement on the strength of other notes'
    doubt (703,233 of them, corpus-wide). The encoding-level verdict stays reachable
    as a column, so the doubly-strict reading is a WHERE clause.
    """
    conn = _corpus_with_doubt(tmp_path, doubt=50, notes=100)
    conn.execute("UPDATE tNote SET durationDoubt = 0")
    assert conn.execute("SELECT COUNT(*) FROM vMovementStrict").fetchone()[0] == 0
    kept = conn.execute("SELECT COUNT(*) FROM vNoteStrict "
                        "WHERE Duration IS NOT NULL").fetchone()[0]
    assert kept == 2
    assert conn.execute("SELECT DISTINCT duration_over_budget "
                        "FROM vNoteStrict").fetchall() == [(1,)]


def check_a_doubtful_note_is_withheld_even_inside_the_budget(tmp_path) -> None:
    """REJECT fixture for the leak the encoding-level rule had.

    Gating on the aggregate served every doubtful duration that happened to sit in a
    within-budget encoding -- 8,193 corpus-wide. The per-note flag exists precisely to
    say THIS value is a guess; a strict reading may not hand it over because its
    neighbours are clean. The base table still keeps both measurements.
    """
    conn = _corpus_with_doubt(tmp_path, doubt=1, notes=100)
    conn.execute("UPDATE tNote SET durationDoubt = 1 "
                 "WHERE ID = (SELECT MIN(ID) FROM tNote)")
    assert conn.execute("SELECT COUNT(*) FROM vMovementStrict").fetchone()[0] == 1
    kept = conn.execute("SELECT COUNT(*) FROM vNoteStrict "
                        "WHERE Duration IS NOT NULL").fetchone()[0]
    assert kept == 1
    assert conn.execute("SELECT COUNT(*) FROM tNote "
                        "WHERE Duration IS NOT NULL").fetchone()[0] == 2


# The 2026-07-29 voice excision lives in canonical_excision_test.py -- its own module
# because it is its own ruling, and because M008 says so.
