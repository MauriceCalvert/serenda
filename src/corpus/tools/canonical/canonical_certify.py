"""The MANDATORY certify gate. Never omit it, and never trust a DB whose gate did not run.

Written fresh for the entity model rather than retrofitted. The old battery was organised
around the old shape -- windows, encodings, orthogonal parents -- and a good half of its
checks existed to catch failures the chain now makes structurally IMPOSSIBLE: a note in
two windows, a note in none, an encoding whose movement belongs to another work. Those
are not passing checks now, they are unaskable questions, and keeping them would have
read as coverage.

What remains needs checking precisely because it is NOT structural:

    inv 1  every source is a tFile or a tFileReject -- never both, never neither
    inv 2  no note is both junk and release-doubtful
    inv 3  the elision is faithful: actuators re-counted against a fresh read (E5)
    inv 4  no movement carries a metre whose numerator is 1 (E13, finding 0220)
    inv 5  exactly one preferred movement per (work, ordinal) set (E18)
    inv 6  no preferred movement is junk
    inv 7  no movement without an actuator, no actuator without a note
    inv 8  every derived row names the pass that wrote it
    inv 9  every refusal names a rule and a reason
    inv 10 vPiece does not exist

inv 3 is the one that could not be cheapened. `(track, channel)` is dropped at load and
is not recoverable without a rebuild, so a self-consistency check would prove nothing:
the files are re-read and their distinct pairs counted again. Trusting the loader here
would have the corpus assert something no evidence inside it supports.

THE LAYER GATES RUN HERE TOO, and this is what makes the build chain able to admit
phases 8 and 9. Each is separately invocable, so each reports ABSENT rather than failing
when its layer has not been written -- a canonical DB before decoration is a real state:

    inv 11 field discipline: every column of every table, declared and checked
    inv 13 decoration coherence: the Tier-1 layer agrees with the notes beneath it
    inv 14 interpretation coherence: the Tier-2 layer agrees with Tier 1
    inv 15 ordinal identity: does a movement's ordinal index its work? (0253/0254)
    inv 16 genre vocabulary: both genre columns gated against tGenre
    inv 17 build inputs: the roster, catalogue, rule YAMLs and manifest are the ones built from
    inv 18 catalogue agreement: every movement genre is the one the build would write
    inv 19 committed sources: the committed root is what the corpus holds for its works

inv 1 and inv 19 live in `certify_sources`: both ask what the build was OFFERED, from two
roots since the committed source of truth arrived (violin_prelude.md S5.4-5.5). Inv 3
re-reads a file through `source_roots.on_disk` and inv 17 hashes the roster through
`source_roots.offered_sources`, so a committed source's root token opens the RUNNING
checkout's copy.

inv 17 is the CONTENT half of inv 1 and the reason #0473 was filed. Inv 1 asks whether
every source NAME is accounted for; it opens no file, so a source edited in place, an edit
to `bach_catalogue.yaml` or to a rule YAML, and a re-spelled source path are all invisible
to it. On 2026-09-21 a rebuild launched with a forward-slashed `--sources` stored every
path in a non-canonical form and this gate passed it GREEN. Inv 17 reads `tFile.sha256`
and `tFileReject.sha256` back against the roster on disk, and `tBuildInput` back against
the catalogue and rule files; a corpus with no `tBuildInput` cannot say what it read and is
a violation rather than an ABSENT report, exactly as inv 16 treats a missing tGenre.

inv 15 is the newest and its own existence is the finding. Certify was GREEN with a
foreign work admitted under BWV 988's number, a five-note "Prelude" preferred over a
1,690-note one, and a transcriber's email address standing as a movement -- every one of
them internally consistent, so no other invariant could see them. It needs the CATALOGUE
as well as the DB (one of its four checks compares a file's marker windows against the
movement count the catalogue attests), which is why `certify` takes a catalogue path.

They keep their own numbers rather than being renumbered into a run of 1..13. A number
here is an IDENTITY -- the messages, the tests and the operator's notes all cite it -- and
12 is simply the gap where the retired recount invariant was. Renumbering to close a gap
would silently re-point every existing reference.

Opens the DB strictly read-only: a gate that could write is not a gate.
"""
from __future__ import annotations

import logging
import os
import sqlite3

from corpus.tools.canonical.canonical_constants import (DURATION_DOUBT_MAX, JUNK_MAX,
                                                        METRE_MIN_NUMERATOR)
from corpus.tools.canonical.canonical_dbio import connect_ro
from corpus.tools.canonical.canonical_inputs import check_inputs, excluded_names
from corpus.tools.canonical.certify_decoration import check_decoration
from corpus.tools.canonical.certify_fields import check_fields
from corpus.tools.canonical.certify_genre import check_genre
from corpus.tools.canonical.certify_identity import check_identity
from corpus.tools.canonical.certify_interpret import check_interpretation
from corpus.tools.canonical.certify_register import displaced_readings
from corpus.tools.canonical.certify_sources import check_committed, check_roster
from corpus.tools.canonical.certify_types import CertifyResult, Violation
from corpus.tools.canonical.midi_load.source_reader import read_source
from corpus.tools.canonical.canonical_profile import BACH, CorpusProfile
from corpus.tools.canonical.source_roots import SourceRoots, on_disk

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("canonical_certify")


def certify(*, db_path: str, roots: SourceRoots, exclusions_path: str,
            catalogue_path: str, profile: CorpusProfile = BACH) -> CertifyResult:
    conn = connect_ro(db_path)
    excluded = excluded_names(exclusions_path)
    violations: list[Violation] = []
    for check in (check_roster, _inv2_junk_exclusive, _inv3_actuator_reread,
                  _inv4_no_unit_metre, _inv5_one_preferred_per_set,
                  _inv6_preferred_not_junk, _inv7_no_empty_parents, _inv8_stamped,
                  _inv9_refusals_named, _inv10_no_vpiece, check_inputs):
        violations += check(conn, roots=roots, excluded=excluded, profile=profile)
    # Not in the loop: it reads the exclusion REASONS, not only the names, because the
    # manifest's `supersedes` list must equal the roster's superseded_by_committed set.
    violations += check_committed(conn, roots=roots, exclusions_path=exclusions_path)
    reports = _reports(conn)
    # The LAYER gates. Each takes only the connection and returns its own reports, because
    # each answers a question about a layer that may or may not be there -- so the report
    # is where "ABSENT" gets said out loud, and silence would be indistinguishable from a
    # layer that was checked and found clean.
    for layer in (check_fields, check_decoration, check_interpretation):
        found, said = layer(conn)
        violations += found
        reports += said
    # Shares the layer signature but is NOT a layer gate: tGenre is seeded by create_schema,
    # so a DB without it is not an earlier stage of the build -- it predates the vocabulary
    # and cannot be gated. `check_genre` says so as a violation rather than an ABSENT report.
    # It takes the CATALOGUE as well, for invariant 18 (#0390): a genre written into the DB
    # outside the build is a legal vocabulary word, so only re-deriving the join can see it.
    found, said = check_genre(conn, catalogue_path=catalogue_path)
    violations += found
    reports += said
    # Not in the loop above: it is not a LAYER gate (it needs no absent/present branch --
    # ordinals are written by the load pass, so they are always there) and it takes the
    # catalogue as a second input, so it does not share that signature.
    found, said = check_identity(conn, catalogue_path=catalogue_path)
    violations += found
    reports += said
    conn.close()
    return CertifyResult(violations=tuple(violations), reports=tuple(reports))


def _scalar(conn: sqlite3.Connection, sql: str) -> int:
    return int(conn.execute(sql).fetchone()[0])


def _v(invariant: int, subject: str, message: str) -> Violation:
    return Violation(invariant=invariant, subject=subject, message=message)


def _inv2_junk_exclusive(conn: sqlite3.Connection, **_) -> list[Violation]:
    """A note that should not sound cannot also be a real note read imperfectly. The
    old companion CHECK cannot span two tables, so it is gated here."""
    n = _scalar(conn, "SELECT COUNT(*) FROM tNoteJunk j "
                      "JOIN tNoteReleaseDoubt d ON d.note = j.note")
    return [_v(2, "notes", f"{n} note(s) are both junk and release-doubtful")] if n else []


def _inv3_actuator_reread(conn: sqlite3.Connection, *, roots: SourceRoots,
                          **_) -> list[Violation]:
    """The elision, checked against the files rather than trusted (E5).

    PER MOVEMENT, not per file. An actuator belongs to a movement, so a 46-movement
    Goldberg written on two streams holds 92 actuators while the file has two distinct
    pairs in total; comparing those two numbers says nothing about the elision. The
    movement's own notes give back its tick span, and the pairs are re-counted from the
    FILE inside that span -- which is the only reading that could disagree, because
    `(track, channel)` is not recoverable from the corpus at all.
    """
    out: list[Violation] = []
    for file_id, stored_path in conn.execute(
            "SELECT ID, path FROM tFile ORDER BY ID").fetchall():
        path = on_disk(str(stored_path), committed_dir=roots.committed_dir)
        name = os.path.basename(path)
        if not os.path.isfile(path):
            out.append(_v(3, name, "in tFile but not on disk -- the elision cannot be "
                                   "re-checked, so the corpus asserts what it cannot "
                                   "show"))
            continue
        notes = [(n.number, n.channel, n.onset_tick)
                 for c in read_source(path=path).chunks for n in c.notes]
        for movement, stored, lo, hi in conn.execute("""
                SELECT m.ID, (SELECT COUNT(*) FROM tActuator a WHERE a.movement = m.ID),
                       MIN(n.onset_tick), MAX(n.onset_tick)
                FROM tMovement m JOIN tActuator a ON a.movement = m.ID
                JOIN tNote n ON n.actuator = a.ID
                WHERE m.file = ? GROUP BY m.ID""", (int(file_id),)).fetchall():
            pairs = {(t, c) for t, c, tick in notes if int(lo) <= tick <= int(hi)}
            if int(stored) != len(pairs):
                out.append(_v(3, name, f"movement {movement} holds {stored} actuator(s) "
                                       f"but ticks {lo}..{hi} of the file carry "
                                       f"{len(pairs)} distinct (track, channel) pair(s)"))
    return out


def _inv4_no_unit_metre(conn: sqlite3.Connection, **_) -> list[Violation]:
    """A numerator-1 signature is an anacrusis marker, not a metre (finding 0220)."""
    out = []
    n = _scalar(conn, "SELECT COUNT(*) FROM tMovement WHERE time_num IS NOT NULL AND "
                      f"time_num < {METRE_MIN_NUMERATOR}")
    if n:
        out.append(_v(4, "tMovement", f"{n} movement(s) carry a metre with numerator 1 "
                                      f"-- that is a pickup bar, and it is how an "
                                      f"Allemande came to be served in 1/16"))
    m = _scalar(conn, f"SELECT COUNT(*) FROM tMovementMetre WHERE num < "
                      f"{METRE_MIN_NUMERATOR}")
    if m:
        out.append(_v(4, "tMovementMetre", f"{m} metre change(s) carry numerator 1"))
    return out


def _inv5_one_preferred_per_set(conn: sqlite3.Connection, **_) -> list[Violation]:
    """E18's gate. The competition set is the QUERY (work, ordinal): two preferred
    readings make the corpus ambiguous, none hides its music from every consumer."""
    rows = conn.execute(f"""
        SELECT w.catalog, w.catalog_number, m.ordinal, SUM(m.preferred), SUM(clean)
        FROM (SELECT m.ID, m.file, m.ordinal, m.preferred,
                     CASE WHEN SUM(j.note IS NOT NULL) * 1.0 / COUNT(n.ID) > {JUNK_MAX}
                          THEN 0 ELSE 1 END AS clean
              FROM tMovement m JOIN tActuator a ON a.movement = m.ID
              JOIN tNote n ON n.actuator = a.ID
              LEFT JOIN tNoteJunk j ON j.note = n.ID GROUP BY m.ID) m
        JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
        GROUP BY w.ID, m.ordinal""").fetchall()
    many = [r for r in rows if int(r[3] or 0) > 1]
    # A set whose every reading is JUNK cannot have a preferred one: inv 6 forbids
    # preferring it, and inventing a clean reading is not on offer. That is a legal
    # state, reported below rather than failed -- the alternative is two invariants
    # that contradict each other on the same seven movements.
    none = [r for r in rows if int(r[3] or 0) == 0 and int(r[4] or 0) > 0]
    out = []
    if many:
        out.append(_v(5, "selection", f"{len(many)} (work, ordinal) set(s) carry more "
                                      f"than one preferred movement, e.g. "
                                      f"{[tuple(r[:3]) for r in many[:5]]}"))
    if none:
        out.append(_v(5, "selection", f"{len(none)} set(s) carry no preferred movement, "
                                      f"e.g. {[tuple(r[:3]) for r in none[:5]]} -- music "
                                      f"no consumer reading vMovement can find"))
    return out


def _inv6_preferred_not_junk(conn: sqlite3.Connection, **_) -> list[Violation]:
    rows = conn.execute(f"""
        SELECT m.ID FROM tMovement m JOIN tActuator a ON a.movement = m.ID
        JOIN tNote n ON n.actuator = a.ID LEFT JOIN tNoteJunk j ON j.note = n.ID
        WHERE m.preferred = 1 GROUP BY m.ID
        HAVING SUM(j.note IS NOT NULL) * 1.0 / COUNT(n.ID) > {JUNK_MAX}""").fetchall()
    return [_v(6, "selection", f"{len(rows)} preferred movement(s) are junk, e.g. "
                               f"{[int(r[0]) for r in rows[:5]]}")] if rows else []


def _inv7_no_empty_parents(conn: sqlite3.Connection, **_) -> list[Violation]:
    out = []
    n = _scalar(conn, "SELECT COUNT(*) FROM tMovement m WHERE NOT EXISTS "
                      "(SELECT 1 FROM tActuator a WHERE a.movement = m.ID)")
    if n:
        out.append(_v(7, "tMovement", f"{n} movement(s) hold no actuator"))
    n = _scalar(conn, "SELECT COUNT(*) FROM tActuator a WHERE NOT EXISTS "
                      "(SELECT 1 FROM tNote n WHERE n.actuator = a.ID)")
    if n:
        out.append(_v(7, "tActuator", f"{n} actuator(s) hold no note -- an actuator is "
                                      f"a producer of sound, so one producing none is "
                                      f"not an entity"))
    return out


def _inv8_stamped(conn: sqlite3.Connection, **_) -> list[Violation]:
    out = []
    for table in ("tFile", "tMovement", "tActuator", "tNote"):
        n = _scalar(conn, f"SELECT COUNT(*) FROM {table} t WHERE NOT EXISTS "
                          f"(SELECT 1 FROM tDerivation d WHERE d.ID = t.derivation)")
        if n:
            out.append(_v(8, table, f"{n} row(s) name no derivation"))
    n = _scalar(conn, "SELECT COUNT(*) FROM tNote WHERE Duration IS NOT NULL "
                      "AND quantise_stamp IS NULL")
    if n:
        out.append(_v(8, "tNote", f"{n} note(s) carry a Duration with no quantise stamp "
                                  f"-- a derived value whose pass is unnamed cannot be "
                                  f"re-derived"))
    return out


def _inv9_refusals_named(conn: sqlite3.Connection, **_) -> list[Violation]:
    n = _scalar(conn, "SELECT COUNT(*) FROM tFileReject WHERE TRIM(detail) = ''")
    return [_v(9, "tFileReject", f"{n} refusal(s) name no reason")] if n else []


def _inv10_no_vpiece(conn: sqlite3.Connection, **_) -> list[Violation]:
    n = _scalar(conn, "SELECT COUNT(*) FROM sqlite_master WHERE name = 'vPiece'")
    return [_v(10, "views", "a view named vPiece exists -- that name is POISONED so a "
                            "stale legacy reader fails loudly instead of misjoining "
                            "ids")] if n else []


def _reports(conn: sqlite3.Connection) -> list[str]:
    """LEGAL states that must nevertheless be visible. A total-coverage gate would force
    the loader to invent a work for every file, so these are reported, not failed."""
    out = [f"{t}: {_scalar(conn, f'SELECT COUNT(*) FROM {t}'):,}"
           for t in ("tFile", "tMovement", "tActuator", "tNote", "tWork")]
    for label, column in (("refused", "kind"),):
        for value, count in conn.execute(
                f"SELECT {column}, COUNT(*) FROM tFileReject GROUP BY 1 ORDER BY 2 DESC"):
            out.append(f"{label} {value}: {count}")
    for column in ("metre_authority", "title_authority", "ordinal_authority"):
        for value, count in conn.execute(
                f"SELECT {column}, COUNT(*) FROM tMovement GROUP BY 1 ORDER BY 2 DESC"):
            out.append(f"{column} {value}: {count}")
    over = _scalar(conn, "SELECT COUNT(*) FROM vMovement WHERE duration_over_budget = 1")
    out.append(f"movements over the {DURATION_DOUBT_MAX:.0%} duration-doubt budget: {over}")
    out.append("actuators carrying an instrument: "
               f"{_scalar(conn, 'SELECT COUNT(*) FROM tActuatorInstrument'):,}")
    out.append(f"(work, ordinal) sets whose every reading is junk, so none is preferred: "
               f"{_junk_only_sets(conn)}")
    # Preferred readings sitting a whole octave from a rejected sibling (#0243). NAMED
    # rather than counted, and reported rather than failed: several are a legitimate organ
    # 8'-versus-4' transcription, and only the ear separates those from BWV 847, which is
    # simply wrong. A count would say "there are 10" and leave nobody able to act on it.
    out += displaced_readings(conn)
    return out


def _junk_only_sets(conn: sqlite3.Connection) -> int:
    """Sets inv 5 exempts: no clean reading exists, so no reading can be preferred."""
    return _scalar(conn, f"""
        SELECT COUNT(*) FROM (
          SELECT w.ID, m.ordinal FROM
            (SELECT m.ID, m.file, m.ordinal,
                    CASE WHEN SUM(j.note IS NOT NULL) * 1.0 / COUNT(n.ID) > {JUNK_MAX}
                         THEN 0 ELSE 1 END AS clean
             FROM tMovement m JOIN tActuator a ON a.movement = m.ID
             JOIN tNote n ON n.actuator = a.ID
             LEFT JOIN tNoteJunk j ON j.note = n.ID GROUP BY m.ID) m
          JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
          GROUP BY w.ID, m.ordinal HAVING SUM(clean) = 0)""")
