"""Falsifiable tests for the smart build's currency decision + the mine's gate (E007).

The plan is decided from two things: the `tDerivation` stamps -- which record the CODE that
ran -- and, since #0473, the build's INPUTS. So the reject fixtures come in two families.
Stamp rejects are doctored the way real staleness produces them: a version bumped in code
but not re-run, a stamp that never existed, a file that is not a canonical corpus at all.
Input rejects move the inputs under a corpus whose every stamp still matches: a source
added, removed or edited in place, a rule file changed, an input fingerprint absent
altogether. Every one of those used to read CURRENT.
"""
from __future__ import annotations

import os
import sqlite3

import pytest

from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from canonical_fixture import make_file, off, on
from certify_fixture import build_interpreted, played_roots, rejects
from corpus.tools.canonical.canonical_currency import (CURRENT, DECORATE, INTERPRET,
                                                       REBUILD, build_plan)
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION, interpret_all
from corpus.tools.canonical.canonical_select import SELECT_PASS, SELECT_VERSION
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES
from corpus.tools.canonical.load_pass import LOAD_PASS, LOAD_VERSION
from corpus.tools.canonical.source_roots import source_path


def _as_canonically_built(conn: sqlite3.Connection) -> None:
    """Restamp the fixture's Tier 1 as the REAL build chain would have.

    The fixture loader deliberately stamps `load@test` (it short-circuits identification,
    so it is not the real load pass and says so) and prefers via `prefer_all` rather than
    the select pass -- a truthful plan over a raw fixture is therefore REBUILD, asserted
    below as its own check. The plan tests want the built-corpus state, so they construct
    it: stamps ARE the decision function's input, and building input states is what a
    fixture is for."""
    conn.execute("UPDATE tDerivation SET version = ? WHERE pass = ?",
                 (LOAD_VERSION, LOAD_PASS))
    mint_derivation(conn, pass_name=SELECT_PASS, version=SELECT_VERSION,
                    ran_at="2026-01-01T00:00:00")


def check_a_raw_fixture_corpus_plans_a_rebuild(tmp_path) -> None:
    """The truthful verdict on a fixture corpus: its loader is not the real load pass
    (`load@test`, no select stamp), so converging one means rebuilding it."""
    conn, _db, sources = build_interpreted(tmp_path)
    assert build_plan(conn, roots=played_roots(tmp_path, sources)).action == REBUILD


def check_a_current_corpus_plans_nothing(tmp_path) -> None:
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    assert build_plan(conn, roots=played_roots(tmp_path, sources)).action == CURRENT


def check_a_stale_interpret_stamp_plans_one_pass(tmp_path) -> None:
    """The common case: interpret code moved, corpus not re-run -- one pass, no re-import."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'interpret'")
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == INTERPRET and "0.0.1" in plan.reason
    # reject: a corpus interpreted before layer stamping existed has no stamp at all --
    # the plan must treat NEVER exactly like stale, not like current.
    conn.execute("DELETE FROM tDerivation WHERE pass = 'interpret'")
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == INTERPRET and "NEVER" in plan.reason


def check_a_stale_decoration_replans_both_tiers(tmp_path) -> None:
    """Tier 2 reads Tier 1's decoration, so a decorate bump re-runs phases 8 AND 9."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'decorate'")
    assert build_plan(conn, roots=played_roots(tmp_path, sources)).action == DECORATE


def check_stale_tier1_plans_a_rebuild(tmp_path) -> None:
    """Tier 1 is built from scratch, entire or not at all -- any of its passes stale means
    the file is deleted and rebuilt."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'load'")
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "load" in plan.reason
    # reject: a file with no tDerivation at all is not a canonical corpus and can only be
    # rebuilt -- never "converged".
    bare = sqlite3.connect(":memory:")
    assert build_plan(bare, roots=played_roots(tmp_path, sources)).action == REBUILD


def check_an_added_source_plans_a_rebuild(tmp_path) -> None:
    """#0473: a `.mid` dropped into the sources directory is an INPUT change, and the
    stamps -- which record code versions only -- cannot see it. The build used to say
    CURRENT over a corpus that had never read the new file."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    assert build_plan(conn, roots=played_roots(tmp_path, sources)).action == CURRENT
    make_file(os.path.join(sources, "bwv0782.mid"), tracks=[[on(60), off(60, t=480)]])
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "bwv0782.mid" in plan.reason, plan.reason


def check_a_removed_source_plans_a_rebuild(tmp_path) -> None:
    """The other direction: the corpus holds a file the roster no longer offers."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    os.remove(next(os.path.join(sources, n) for n in os.listdir(sources)))
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "no longer on disk" in plan.reason, plan.reason


def check_a_source_edited_in_place_plans_a_rebuild(tmp_path) -> None:
    """The case no name comparison can reach: same roster, same names, different music.

    This is the half certify invariant 1 has never covered -- it compares BASENAMES and
    opens no file -- so an edited source certified GREEN and planned CURRENT."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    name = next(n for n in os.listdir(sources) if n.lower().endswith(".mid"))
    make_file(os.path.join(sources, name),
              tracks=[[on(72), off(72, t=480), on(74), off(74, t=480)]])
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "content changed" in plan.reason, plan.reason


def check_a_changed_rule_file_plans_a_rebuild(tmp_path) -> None:
    """A rule YAML or the catalogue edited after the build.

    The STAMP is doctored rather than the file: the comparison is symmetric (stamped
    digest against disk digest), and a test may not rewrite `movement_rules.yaml` in the
    checkout it is running from. Doctoring the stamp is the same disagreement seen from
    the other side."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("UPDATE tBuildInput SET sha256 = ? WHERE name = 'movement_rules.yaml'",
                 ("0" * 64,))
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "movement_rules.yaml" in plan.reason, plan.reason
    # reject: a rule file the build never stamped at all -- the omission a new YAML makes.
    conn.execute("DELETE FROM tBuildInput WHERE name = 'movement_rules.yaml'")
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "absent from the corpus" in plan.reason, plan.reason


def check_a_changed_committed_manifest_plans_a_rebuild(tmp_path) -> None:
    """The committed root's `_manifest.yaml` is an input (violin_prelude.md S5.4): certify
    invariant 19 holds the corpus to it, so a manifest re-written after the build is a
    corpus certified against facts it was not built beside. Doctored on the stamp side, as
    above -- a test may not rewrite the checkout's own manifest."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    assert build_plan(conn, roots=played_roots(tmp_path, sources)).action == CURRENT
    conn.execute("UPDATE tBuildInput SET sha256 = ? WHERE name = '_manifest.yaml'",
                 ("0" * 64,))
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "_manifest.yaml" in plan.reason, plan.reason


def check_a_corpus_with_no_input_fingerprint_plans_a_rebuild(tmp_path) -> None:
    """A corpus built before #0473's stamp existed cannot say what it read.

    That is a REBUILD, not a pass: judging its currency is exactly the question it holds
    no evidence for, and treating silence as agreement is what the finding is about."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("DELETE FROM tDerivation WHERE pass = 'inputs'")
    plan = build_plan(conn, roots=played_roots(tmp_path, sources))
    assert plan.action == REBUILD and "#0473" in plan.reason, plan.reason


def check_the_source_path_does_not_depend_on_how_the_directory_was_spelled(tmp_path) -> None:
    """The 2026-09-21 near-miss: a forward-slashed `--sources` stored 1,823 paths as
    `E:/Music/midi/Bach` + a backslash + the name, and certify passed it GREEN because
    invariant 1 compares basenames. `source_path` normalises, so the roster reads the same
    whichever way the operator spelled the directory."""
    canonical = source_path(str(tmp_path), "bwv0781.mid")
    assert canonical == source_path(str(tmp_path).replace("\\", "/"), "bwv0781.mid")
    assert canonical == source_path(str(tmp_path) + os.sep + ".", "bwv0781.mid")


def check_the_latest_stamp_decides(tmp_path) -> None:
    """A converged DB accumulates one stamp per (pass, version) it has ever run at; the
    NEWEST one is the code that last wrote the tables, so an old lingering stamp must not
    read as staleness."""
    conn, _db, sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("INSERT INTO tDerivation (pass, version, ran_at) "
                 "VALUES ('decorate', '0.0.1', '2020-01-01')")
    conn.execute("UPDATE tDerivation SET ID = 0 WHERE version = '0.0.1'")
    assert build_plan(conn, roots=played_roots(tmp_path, sources)).action == CURRENT
    # reject: the same old stamp with the NEWEST id is real staleness.
    conn.execute("UPDATE tDerivation SET ID = 999999 WHERE version = '0.0.1'")
    assert build_plan(conn, roots=played_roots(tmp_path, sources)).action == DECORATE


def check_rerunning_interpret_keeps_one_stamp(tmp_path) -> None:
    """`interpret_all` REPLACES its stamp: a re-run must leave exactly one, at the code's
    version -- two would make 'which code wrote this layer' ambiguous, which is the
    question the stamp exists to answer."""
    conn, _db, _sources = build_interpreted(tmp_path)
    interpret_all(conn, run_date="2026-08-04")
    stamps = conn.execute(
        "SELECT version FROM tDerivation WHERE pass = 'interpret'").fetchall()
    assert [str(v) for (v,) in stamps] == [INTERPRET_VERSION]


def check_the_mine_refuses_a_stale_corpus(tmp_path) -> None:
    """The engine gate: yesterday's calibration must not wear today's labels."""
    conn, db_path, _sources = build_interpreted(tmp_path)
    require_current_interpret(conn, db_path)             # a current corpus passes
    # reject: stamped by other interpret code than the one mining.
    conn.execute("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'interpret'")
    with pytest.raises(AssertionError, match="stamped interpret/0.0.1"):
        require_current_interpret(conn, db_path)
    # reject: never stamped -- predates stamping, or never interpreted.
    conn.execute("DELETE FROM tDerivation WHERE pass = 'interpret'")
    with pytest.raises(AssertionError, match="no interpret stamp"):
        require_current_interpret(conn, db_path)


def check_the_interpret_stamp_is_not_corpus_identity(tmp_path) -> None:
    """Identity says whose IDS these are; currency says which CALIBRATION was read. A
    re-interpret replaces its stamp without moving one id, so including it in the identity
    would invalidate every id-carrying artefact each time Tier 2 re-runs -- the fresh
    inventions mine would have died the day the promoted corpus gained its first stamp."""
    conn, db_path, _sources = build_interpreted(tmp_path)
    before = stamp_of(conn, db_path)
    assert not any(d.startswith("interpret@") for d in before.derivations)
    # reject: a re-interpret (new stamp row, new ran_at) must leave the identity UNTOUCHED.
    interpret_all(conn, run_date="2027-01-01")
    assert stamp_of(conn, db_path) == before


# The certify side of the same subject (invariant 14's stamp clauses). They live here with
# the currency battery rather than in certify_interpret_test, which sits at its M008 cap.

def check_certify_rejects_a_stale_interpret_stamp(tmp_path) -> None:
    rejects(tmp_path,
            ("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'interpret'",),
            phrase="other interpret code than the one certifying")


def check_certify_rejects_a_missing_interpret_stamp(tmp_path) -> None:
    """A layer written before stamping existed must fail the gate, not pass as ancient."""
    rejects(tmp_path, ("DELETE FROM tDerivation WHERE pass = 'interpret'",),
            phrase="other interpret code than the one certifying")


def check_certify_rejects_a_stamp_without_a_layer(tmp_path) -> None:
    """A stamp is a claim about a layer; tables dropped after the pass ran make it a lie.

    Dropped children-first (the same reversed order `interpret_schema.rebuild` uses), so
    the tamper works whether or not the connection enforces foreign keys."""
    rejects(tmp_path, tuple(f"DROP TABLE {t}" for t in reversed(INTERPRET_TABLES)),
            phrase="a claim about nothing is a lie")
