"""Invariants 16 and 18 -- is `tMovement.genre` what it should be? Two questions, two gates.

Invariant 16 asks whether the VALUE is a declared genre; invariant 18 (#0390) asks whether
it is the value the BUILD would write. They are independent, and #0383 is the proof: 21
preferred sections of BWV 910-916 carried `toccata`, written into `canonical.db` outside
`build_canonical`, against the catalogue header's ruled refusal of that whole family.
`toccata` is a perfectly legal movement form, so invariant 16 passed every one of them and
the mandatory gate certified GREEN over a column the build had never written.

--- Invariant 16 -- GENRE VOCABULARY: both genre columns gated against tGenre.

Until 2026-08-03 nothing checked either. `certify_fields` declared `tMovement.genre` and
`tWork.genre` with no domain, so any string passed: a typo, a tempo mark, a container name
written where a movement's form belongs. The vocabulary existed only as two Python constants
and the de-facto set of values in the column, and the three did not agree -- the spelling
table normalised `duet` to `duetto`, which the corpus stores nowhere.

Three checks, and the first is the one that keeps the other two honest:

  SEED       tGenre must BE genre_vocabulary.yaml, exactly. A DB whose seed drifted from
             the file is a DB whose gate is checking a vocabulary nobody edited -- the same
             failure mode `_check_coverage` exists to catch in invariant 11.
  MOVEMENT   every non-blank tMovement.genre is a tGenre row with `container = 0`. The
             container half is the substantive one: 'sonata' passes a bare membership test
             and is still wrong on a movement, because it names the WORK.
  WORK       every non-blank tWork.genre is a tGenre row, OR a compound whose every part
             is one. Compounds are gated PART-BY-PART rather than enumerated (#0261).

`''` is legal everywhere and is the withheld marker -- 318 movements of the BWV slice state
no genre, and that is a real answer, not a gap. A gate that forbade it would force the
corpus to invent a form for every Allegro.

Not a LAYER gate: tGenre is seeded by `create_schema`, so it is never legitimately absent.
A DB without it predates the vocabulary and cannot be gated at all, which is a violation
rather than an ABSENT report -- the corpus must be rebuilt, and saying so is the point.

--- Invariant 18 -- CATALOGUE AGREEMENT: every movement genre is the one the build wrote.

Re-derived, not trusted. `catalogue_coverage.project` applies `file_plan._catalogue_genre`'s
own rule to the movements in front of it, and `catalogue_coverage_test` holds the two equal
over every combination of their gates -- so the projection is the build's rule, not a second
statement of it. The gate demands the empty set in all three directions: no movement GAINS a
genre at the next rebuild, none LOSES one, none CHANGES.

It reads the catalogue certify was given, the same one invariant 15 reads; since #0473
invariant 17 proves that file is the one the build hashed. The catalogue is a SUPERSET of
the corpus by design (E11), so a record the corpus does not encode is not this gate's
business -- `catalogue_agreement` owns that asymmetry and the authoring workflow runs it.

Scoped to `tMovement.genre` and no further. The finding asks whether the same re-derivation
should cover title, key and metre; it should not be bolted on here without the measurement,
because each has its own authority column (`title_authority`, `key_authority`,
`metre_authority`) recording which of several sources won, and a projection that ignored
those would report every MIDI-derived metre as a disagreement.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.catalogue_coverage import project
from corpus.tools.canonical.catalogue_read import catalogue_genres, corpus_movements
from corpus.tools.canonical.certify_types import (CATALOGUE_INVARIANT, GENRE_INVARIANT,
                                                  Violation)
from corpus.tools.canonical.genre_vocabulary import VOCABULARY, compound_parts

_SAMPLE = 5   # offending rows named in a message; the count carries the rest


def check_genre(conn: sqlite3.Connection, *,
                catalogue_path: str) -> tuple[list[Violation], list[str]]:
    if not _has_tgenre(conn):
        return ([Violation(
            invariant=GENRE_INVARIANT, subject="tGenre",
            message="the DB has no tGenre table, so neither genre column can be gated "
                    "against a declared vocabulary. It was built before "
                    "genre_vocabulary.yaml existed -- rebuild with "
                    "tools\\corpus\\build_canonical.cmd.")], [])
    found = _check_seed(conn)
    found += _check_movements(conn)
    found += _check_works(conn)
    coverage = project(movements=corpus_movements(conn),
                       catalogue=catalogue_genres(catalogue_path))
    return found + _check_catalogue(coverage), [_report(conn), coverage.line()]


def _check_catalogue(coverage) -> list[Violation]:
    """Invariant 18 -- the genre every movement carries is the one the build wrote.

    Three directions, named rather than counted, because they need opposite responses and
    #0383 had to tell them apart by hand. LOST is the out-of-band write this invariant
    exists for: a value in the column that the join does not produce. GAINED and CHANGED
    say the corpus was built against a catalogue that has since been edited, which is a
    rebuild owed rather than a corruption -- both are violations all the same, because a
    corpus stating a genre its own catalogue contradicts is one whose genre slices are
    wrong whichever of the two moved.
    """
    directions = (("carry a genre the catalogue join does not produce, so it was written "
                   "outside build_canonical (#0383)", coverage.lost),
                  ("would GAIN a genre at the next rebuild", coverage.gained),
                  ("would CHANGE genre at the next rebuild", coverage.changed))
    return [Violation(
        invariant=CATALOGUE_INVARIANT, subject="tMovement.genre",
        message=f"{len(names)} movement(s) {sentence}: {names[:_SAMPLE]}"
                + ("" if len(names) <= _SAMPLE else f", and {len(names) - _SAMPLE} more"))
        for sentence, names in directions if names]


def _has_tgenre(conn: sqlite3.Connection) -> bool:
    return bool(conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'tGenre'").fetchone())


def _check_seed(conn: sqlite3.Connection) -> list[Violation]:
    """tGenre must equal the YAML -- same genres, same container flags."""
    stored = {str(g): int(c) for g, c in conn.execute("SELECT genre, container FROM tGenre")}
    declared = {g: int(g in VOCABULARY.containers) for g in VOCABULARY.genres}
    missing = sorted(set(declared) - set(stored))
    extra = sorted(set(stored) - set(declared))
    disagree = sorted(g for g in set(stored) & set(declared) if stored[g] != declared[g])
    found: list[Violation] = []
    if missing or extra:
        found.append(Violation(
            invariant=GENRE_INVARIANT, subject="tGenre",
            message=f"the seeded vocabulary differs from genre_vocabulary.yaml: "
                    f"{len(missing)} declared but absent {missing[:_SAMPLE]}, "
                    f"{len(extra)} present but undeclared {extra[:_SAMPLE]}. The gate would "
                    f"check a vocabulary nobody edited -- re-run the build so create_schema "
                    f"re-seeds it."))
    if disagree:
        found.append(Violation(
            invariant=GENRE_INVARIANT, subject="tGenre",
            message=f"{len(disagree)} genre(s) carry a container flag the YAML contradicts: "
                    f"{disagree[:_SAMPLE]}. The flag decides whether a genre may sit on a "
                    f"MOVEMENT, so a stale one admits exactly the values this gate exists "
                    f"to refuse."))
    return found


def _check_movements(conn: sqlite3.Connection) -> list[Violation]:
    movement_legal = VOCABULARY.forms
    rows = conn.execute(
        "SELECT genre, COUNT(*) FROM tMovement WHERE genre <> '' GROUP BY genre").fetchall()
    unknown = sorted((str(g), int(n)) for g, n in rows
                     if str(g) not in movement_legal and str(g) not in VOCABULARY.containers)
    container = sorted((str(g), int(n)) for g, n in rows if str(g) in VOCABULARY.containers)
    found: list[Violation] = []
    if unknown:
        found.append(Violation(
            invariant=GENRE_INVARIANT, subject="tMovement.genre",
            message=f"{sum(n for _, n in unknown)} movement(s) carry a genre no vocabulary "
                    f"declares: {unknown[:_SAMPLE]}. Add it to genre_vocabulary.yaml if it "
                    f"is a genre, or fix the catalogue record that asserts it -- '' is the "
                    f"legal way to say nothing is known."))
    if container:
        found.append(Violation(
            invariant=GENRE_INVARIANT, subject="tMovement.genre",
            message=f"{sum(n for _, n in container)} movement(s) carry a CONTAINER genre: "
                    f"{container[:_SAMPLE]}. A container names an ordered assembly of "
                    f"movements, not one movement's form -- a sonata's movements run "
                    f"slow-fast-slow-fast and span the axes rather than sharing a "
                    f"signature. The work's genre is where this belongs."))
    return found


def _check_works(conn: sqlite3.Connection) -> list[Violation]:
    known = VOCABULARY.containers | VOCABULARY.forms
    rows = conn.execute(
        "SELECT genre, COUNT(*) FROM tWork WHERE genre <> '' GROUP BY genre").fetchall()
    bad = sorted((str(g), int(n), sorted(set(compound_parts(str(g))) - known))
                 for g, n in rows if not set(compound_parts(str(g))) <= known)
    if not bad:
        return []
    return [Violation(
        invariant=GENRE_INVARIANT, subject="tWork.genre",
        message=f"{sum(n for _, n, _ in bad)} work(s) carry a genre whose parts are not all "
                f"declared: {[(g, parts) for g, _, parts in bad[:_SAMPLE]]}. A compound is "
                f"gated part by part, so 'prelude-and-fugue' needs both halves in "
                f"genre_vocabulary.yaml.")]


def _report(conn: sqlite3.Connection) -> str:
    seeded = int(conn.execute("SELECT COUNT(*) FROM tGenre").fetchone()[0])
    containers = int(conn.execute(
        "SELECT COUNT(*) FROM tGenre WHERE container = 1").fetchone()[0])
    withheld = int(conn.execute(
        "SELECT COUNT(*) FROM tMovement WHERE genre = ''").fetchone()[0])
    stated = int(conn.execute(
        "SELECT COUNT(*) FROM tMovement WHERE genre <> ''").fetchone()[0])
    return (f"genre vocabulary: {seeded} declared ({containers} containers, "
            f"{seeded - containers} forms); movements {stated} stated, {withheld} withheld "
            f"(legal -- a movement whose sources name no form states none)")
