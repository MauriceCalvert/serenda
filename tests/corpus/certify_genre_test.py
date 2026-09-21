"""Invariant 16 -- the genre vocabulary gate, and the rejects it must produce.

(Invariant 18, the catalogue join, is raised by the same module and lives in
`canonical_certify_test` with the other whole-corpus rejects: it needs a corpus with a
PREFERRED movement, which is what `vMovement` surfaces, and these fixtures deliberately
have none.)

Before 2026-08-03 there was nothing to test: `certify_fields` declared both genre columns
with NO domain, so every check below would have passed on a corpus holding 'sonata' as a
movement's form, 'chaccone' as a typo, or a tempo mark. Each check here is therefore a REJECT
fixture in the SPEC section 11 sense -- it builds the defect and demands the gate see it --
and the pair at the end are the MUST-NOT-REJECT half: a legal corpus, and the withheld ''.

The DBs are built from the real DDL plus `seed_genres`, which is what `create_schema` does.
A hand-rolled tGenre would let the fixture describe a vocabulary the build never produces.
"""
from __future__ import annotations

import os
import sqlite3
import tempfile

from corpus.tools.canonical import canonical_views
from corpus.tools.canonical.canonical_schema import DDL, seed_genres
# Aliased: pytest.ini collects `check_` functions as tests, so importing the gate under its
# own name would have pytest try to run it and demand a `conn` fixture.
from corpus.tools.canonical.certify_genre import check_genre as _gate
from corpus.tools.canonical.certify_types import CATALOGUE_INVARIANT, GENRE_INVARIANT
from corpus.tools.canonical.genre_vocabulary import VOCABULARY

# `check_genre` also raises invariant 18 (#0390), which needs a catalogue. This battery is
# about the VOCABULARY, so it hands the gate a catalogue naming a work no fixture here
# encodes -- and every fixture leaves `preferred` at 0, so `vMovement` is empty and the
# join gate has nothing to disagree with. A two-movement record because `is_complete`
# requires n > 1 (#0252), the same reason `certify_fixture.catalogue_path` gives.
_CATALOGUE_YAML = """
- catalog: BWV
  number: '781'
  title: Invention
  section: keyboard
  movements:
  - ordinal: 1
    title: Invention
  - ordinal: 2
    title: Second
"""
_CATALOGUE = os.path.join(tempfile.mkdtemp(prefix="serenda_genre_"), "catalogue.yaml")
with open(_CATALOGUE, "w", encoding="ascii") as _handle:
    _handle.write(_CATALOGUE_YAML)


def _db(*, work_genre: str = "", movement_genre: str = "") -> sqlite3.Connection:
    """One work and one movement, each carrying the genre under test."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(DDL)
    seed_genres(conn)
    conn.execute("INSERT INTO tComposer (ID, name) VALUES (1, 'J. S. Bach')")
    conn.execute("INSERT INTO tCatalog (catalog, composer) VALUES ('BWV', 1)")
    conn.execute("INSERT INTO tWork (ID, catalog, catalog_number, title, genre) "
                 "VALUES (1, 'BWV', '846', 'Prelude and Fugue', ?)", (work_genre,))
    conn.execute("INSERT INTO tDerivation (ID, pass, version, ran_at) "
                 "VALUES (1, 'load', 'test', '2026-08-03T00:00:00')")
    conn.execute(
        "INSERT INTO tFile (ID, path, work, source, sha256, ppq, midi_format, imported, "
        "derivation) VALUES (1, 'a.mid', 1, 'bwv', 'd', 480, 1, '2026-08-03', 1)")
    conn.execute(
        "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
        "title_authority, genre, metre_authority, key_authority, derivation) "
        "VALUES (1, 1, 1, 'single', 'Prelude', 'filename', ?, 'none', 'none', 1)",
        (movement_genre,))
    # A built corpus carries the views, and invariant 18's roster reads vMovement.
    canonical_views.ensure_vmovement(conn)
    return conn


def _messages(conn: sqlite3.Connection) -> str:
    found, _ = _gate(conn, catalogue_path=_CATALOGUE)
    assert all(v.invariant in (GENRE_INVARIANT, CATALOGUE_INVARIANT) for v in found), (
        f"certify_genre raises exactly two numbers -- {GENRE_INVARIANT} for the vocabulary "
        f"and {CATALOGUE_INVARIANT} for the catalogue join -- and each is an identity the "
        f"operator's notes and the messages both cite")
    return " | ".join(v.message for v in found if v.invariant == GENRE_INVARIANT)


def check_a_container_genre_on_a_movement_is_refused() -> None:
    """THE reject this gate exists for. 'sonata' passes any membership test -- it is a real
    genre, on 38 works -- and is still wrong on a movement, because it names an ordered
    assembly rather than one movement's form. This is the shape that would have written
    'sonata' onto the Adagio BWV 968."""
    assert "CONTAINER genre" in _messages(_db(movement_genre="sonata"))
    assert "CONTAINER genre" in _messages(_db(movement_genre="concerto"))
    assert "CONTAINER genre" in _messages(_db(movement_genre="variation"))


def check_an_undeclared_genre_on_a_movement_is_refused() -> None:
    """A typo, a tempo mark, an invented value -- all identical to the gate, and all silent
    before it existed."""
    for genre in ("chaccone", "allegro", "sonata da chiesa"):
        assert "no vocabulary declares" in _messages(_db(movement_genre=genre)), genre


def check_an_alternate_spelling_on_a_movement_is_refused() -> None:
    """`chaconne` is a SPELLING of `ciacona`, not a genre. Both sat in the corpus at once --
    `ciacona` on 4 works, `chaconne` on 1 movement -- so `interpret_class._GROUND`, which
    matches `ciacona`, could not see that movement. Storing either spelling is what put the
    vocabulary in two places; the gate admits only the canonical one."""
    assert "no vocabulary declares" in _messages(_db(movement_genre="chaconne"))
    assert not _messages(_db(movement_genre="ciacona"))


def check_a_compound_genre_on_a_movement_is_refused() -> None:
    """A compound names two forms, so it names the WORK. BWV 817's fused
    'Polonaise and Menuet' window carried one until 2026-08-03."""
    assert "no vocabulary declares" in _messages(_db(movement_genre="polonaise-and-menuet"))


def check_a_compound_work_genre_is_gated_part_by_part() -> None:
    """MUST-NOT-REJECT for the legal halves, REJECT for an undeclared one. Enumerating the
    compounds is what #0261 refused, so the gate splits and checks the parts."""
    assert not _messages(_db(work_genre="prelude-and-fugue"))
    assert not _messages(_db(work_genre="allemande-and-courante"))
    assert "parts are not all" in _messages(_db(work_genre="prelude-and-nonsense"))


def check_a_container_is_legal_on_a_work() -> None:
    """MUST-NOT-REJECT. The container flag restricts the MOVEMENT column only -- a sonata
    work is exactly what `sonata` is for, and a gate that refused it here would have nowhere
    left to put the 38 works that carry it."""
    for genre in ("sonata", "suite", "variation", "cantata"):
        assert not _messages(_db(work_genre=genre)), genre


def check_the_withheld_genre_is_legal_at_both_levels() -> None:
    """MUST-NOT-REJECT, and the one that keeps this gate honest. '' means no source states a
    form -- 318 movements of the BWV slice, and a real answer. A gate that forbade it would
    force the corpus to invent a form for every Allegro."""
    assert not _messages(_db(work_genre="", movement_genre=""))


def check_a_drifted_seed_is_refused() -> None:
    """REJECT fixture for the check that keeps the other two honest. A tGenre that no longer
    matches the YAML means the gate is checking a vocabulary nobody edited -- the same
    failure `_check_coverage` exists to catch in invariant 11."""
    conn = _db()
    conn.execute("DELETE FROM tGenre WHERE genre = 'fugue'")
    assert "differs from genre_vocabulary.yaml" in _messages(conn)
    flipped = _db()
    flipped.execute("UPDATE tGenre SET container = 1 WHERE genre = 'fugue'")
    assert "container flag the YAML contradicts" in _messages(flipped)


def check_a_db_without_tgenre_is_refused_rather_than_skipped() -> None:
    """REJECT fixture, and the reason this is not a LAYER gate. A missing decoration table
    means phase 8 has not run; a missing tGenre means the DB predates the vocabulary and
    NEITHER genre column can be gated. Reporting ABSENT there would read as coverage."""
    conn = _db()
    conn.execute("DROP TABLE tGenre")
    message = _messages(conn)
    assert "no tGenre table" in message and "rebuild" in message


def check_the_seed_carries_every_declared_genre() -> None:
    """MUST-NOT-REJECT: the shipped YAML seeds cleanly and the flags survive the round trip.
    Without this, every reject above could pass against an empty vocabulary."""
    conn = _db()
    stored = {str(g): int(c) for g, c in conn.execute("SELECT genre, container FROM tGenre")}
    assert stored == {g: int(g in VOCABULARY.containers) for g in VOCABULARY.genres}
    assert stored, "the vocabulary is empty, so every membership check below is vacuous"
