"""Invariant 16 -- GENRE VOCABULARY: both genre columns gated against tGenre.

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
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.certify_types import GENRE_INVARIANT, Violation
from corpus.tools.canonical.genre_vocabulary import VOCABULARY, compound_parts

_SAMPLE = 5   # offending rows named in a message; the count carries the rest


def check_genre(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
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
    return found, [_report(conn)]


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
