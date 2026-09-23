"""Helpers for the certify battery (not collected: no _test suffix).

Some invariants restate a constraint the SCHEMA already enforces -- a duplicate
ordinal, a preferred movement with a NULL reason. SPEC section 11 requires those rejects to be
built against a CONSTRAINT-STRIPPED database: the gate must catch them even where the
belt normally holds, because a real corruption arrives through a path that never met
the constraint (a hand-edited DB, a partial restore, a schema migration).

BUILT BY THE REAL MERGED PASS (E17). This module used to hand-roll a corpus: it called
`load_file` into tSource/tTrack, then INSERTed a tMovement and a tEncoding window itself,
then measured quality and stamped `is_canonical`. None of those tables exist, and the
hand-rolling was the reason it could drift -- it wrote `only_encoding` where the writer
produced `only_file`. It now runs `canonical_fixture.load_into`, the same
parse -> identify -> segment -> elide -> write pass the build runs, so a fixture cannot
describe a corpus the loader would not produce.
"""
from __future__ import annotations

import os
import sqlite3

import mido

from canonical_fixture import RAN_AT, load_into, make_file, off, on, prefer_all
from schema_fixture import stripped_ddl
from corpus.tools.canonical import canonical_views
from corpus.tools.canonical.canonical_certify import certify
from corpus.tools.canonical.canonical_decorate import decorate_all
from corpus.tools.canonical.canonical_interpret import interpret_all
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.canonical_schema import DDL, seed_genres
from corpus.tools.canonical.source_roots import MANIFEST_NAME, SourceRoots

RUN_DATE = "2026-07-30"


def stripped_db(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(stripped_ddl())
    # Seeded even here. tGenre is a REFERENCE table, not corpus content: `create_schema`
    # fills it before anything else is written, so an unseeded one is not a corpus at an
    # earlier stage -- it is one whose genre gates all fire at once and bury whatever the
    # fixture was testing. Stripping CONSTRAINTS is this helper's point; stripping the
    # vocabulary is not.
    seed_genres(conn)
    return conn


def build_valid(tmp_path, *, name: str = "src.mid", tracks=None,
                stripped: bool = False,
                work_key: str | None = None) -> tuple[sqlite3.Connection, str, str]:
    """A minimal VALID corpus: one file, one work, one preferred movement.

    Returns (conn, db_path, sources_dir). The DB is FILE-backed because certify opens it
    read-only by path -- a gate that could write is not a gate.
    """
    sources = str(tmp_path / "sources")
    os.makedirs(sources, exist_ok=True)
    path = make_file(os.path.join(sources, name), tracks=tracks or [[
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60), off(60, t=480), on(62), off(62, t=480)]])
    db_path = str(tmp_path / "canonical.db")
    conn = stripped_db(db_path) if stripped else _plain_db(db_path)
    load_into(conn, path, number="846", title="Prelude", genre="prelude",
              work_key=work_key)
    quantise_all(conn, ran_at=RAN_AT)
    prefer_all(conn)
    # The VIEWS are part of a built corpus, not an extra: canonical_build creates them as
    # the last step of the chain, and certify's own report reads vMovement. A fixture that
    # stopped at the tables would describe a state the build never leaves behind.
    canonical_views.ensure_vmovement(conn)
    conn.commit()
    return conn, db_path, sources


# Two streams a tenth apart, four quarter notes each, 4/4 -- enough that EVERY decoration
# table but tSequenceCand is populated: the pair-wise tables need two simultaneous streams
# and a figure window needs four notes in one. A fixture that left a table empty could not
# host a reject for it.
_DECO_TRACKS = [
    [mido.MetaMessage("time_signature", numerator=4, denominator=4),
     on(60), off(60, t=480), on(62), off(62, t=480),
     on(64), off(64, t=480), on(65), off(65, t=480)],
    [on(48, ch=1), off(48, t=480, ch=1), on(50, ch=1), off(50, t=480, ch=1),
     on(52, ch=1), off(52, t=480, ch=1), on(53, ch=1), off(53, t=480, ch=1)],
]


def _melody(pitches, *, ch: int) -> list:
    """One quarter note per pitch, back to back at ppq 480."""
    out: list = []
    for pitch in pitches:
        out += [on(pitch, ch=ch), off(pitch, t=480, ch=ch)]
    return out


# Three bars of 4/4 in C major, two streams, closing V->I with the tonic on top: enough for
# EVERY Tier-2 layer to fire. 12 notes per stream give the 5-interval head the thematic pass
# needs and the 4-note windows the cell pass needs, the bars give the bar-keyed layers something
# to key on, and the final bass G->C under a soprano C is a textbook PAC -- so a fixture where
# the cadence layer produced nothing could not be mistaken for one where it worked.
_T2_TRACKS = [
    [mido.MetaMessage("time_signature", numerator=4, denominator=4)]
    + _melody([60, 62, 64, 65, 67, 65, 64, 62, 60, 64, 62, 60], ch=0),
    _melody([48, 48, 52, 53, 55, 55, 52, 50, 48, 55, 55, 48], ch=1),
]


def build_interpreted(tmp_path, *, work_key: str | None = "C major"
                      ) -> tuple[sqlite3.Connection, str, str]:
    """A valid corpus carrying both the phase-8 decoration and the phase-9 Tier-2 layers."""
    conn, db_path, sources = build_valid(tmp_path, tracks=_T2_TRACKS, work_key=work_key)
    decorate_all(conn, ran_at=RAN_AT)
    interpret_all(conn, run_date=RUN_DATE)
    conn.commit()
    return conn, db_path, sources


def build_decorated(tmp_path, *, work_key: str | None = "G major"
                    ) -> tuple[sqlite3.Connection, str, str]:
    """A valid corpus carrying the phase-8 decoration layer.

    Decoration reads its movement roster and catalogue key through `vMovement`, which
    `build_valid` now creates -- an undecorated corpus legitimately lacks the decoration
    TABLES, but never the views.
    """
    conn, db_path, sources = build_valid(tmp_path, tracks=_DECO_TRACKS,
                                         work_key=work_key)
    decorate_all(conn, ran_at=RAN_AT)
    conn.commit()
    return conn, db_path, sources


def _plain_db(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(DDL)
    seed_genres(conn)
    return conn


def empty_exclusions(tmp_path) -> str:
    path = str(tmp_path / "exclusions.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("exclusions: []\n")
    return path


def catalogue_path(tmp_path) -> str:
    """A two-movement BWV 781 record set, written where certify invariant 15 reads it.

    TWO movements rather than one, and that is the fixture's point rather than a detail:
    `is_complete` requires n > 1 (a lone `ordinal: 1` names a position, not a count --
    #0252's argument moved to the catalogue side), so a one-record catalogue would make
    invariant 15d unreachable and its reject fixture would pass vacuously.
    """
    path = str(tmp_path / "catalogue.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("- catalog: BWV\n  number: '781'\n  title: Invention\n"
                     "  section: keyboard\n  movements:\n"
                     "  - ordinal: 1\n    title: Invention\n"
                     "  - ordinal: 2\n    title: Second\n")
    return path


def played_roots(tmp_path, sources: str) -> SourceRoots:
    """A fixture corpus's two roots: its played sources and an EMPTY committed root.

    Empty rather than absent: the build and the gate read both roots (violin_prelude.md
    S5.4), and a manifest of no movements superseding nothing is a legal committed root -- the
    gate then holds the corpus to nothing, as a corpus that commits nothing should be."""
    committed = tmp_path / "committed"
    committed.mkdir(exist_ok=True)
    (committed / MANIFEST_NAME).write_text("movements: []\nsupersedes: []\n",
                                           encoding="ascii")
    return SourceRoots(sources_dir=sources, committed_dir=str(committed))


def run_certify(tmp_path, conn, db_path, sources):
    """Commit, close and certify a fixture corpus (shared by the certify test batteries)."""
    conn.commit()
    conn.close()
    return certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                   exclusions_path=empty_exclusions(tmp_path),
                   catalogue_path=catalogue_path(tmp_path))


def rejects(tmp_path, statements: tuple[str, ...], *, phrase: str,
            invariant: int = 14) -> None:
    """Build an interpreted corpus, tamper it, and assert certify names the invariant AND the
    phrase -- the one reject harness for every certify battery (moved here from
    `certify_interpret_test` when the span battery split out under M008)."""
    conn, db_path, sources = build_interpreted(tmp_path)
    for statement in statements:
        conn.execute(statement)
    result = run_certify(tmp_path, conn, db_path, sources)
    named = [v for v in result.violations if v.invariant == invariant]
    assert named, ("invariant %d stayed silent; violations were %s"
                   % (invariant, [(v.invariant, v.message) for v in result.violations]))
    assert any(phrase in v.message or phrase in v.subject for v in named), \
        [(v.subject, v.message) for v in named]
