"""Falsifiable tests for the smart build's currency decision + the mine's gate (E007).

The plan is decided from `tDerivation` stamps alone, so every reject fixture is a stamp
doctored the way real staleness produces it: a version bumped in code but not re-run, a
stamp that never existed, a file that is not a canonical corpus at all.
"""
from __future__ import annotations

import sqlite3

import pytest

from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from certify_fixture import build_interpreted, rejects
from corpus.tools.canonical.canonical_currency import (CURRENT, DECORATE, INTERPRET,
                                                       REBUILD, build_plan)
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.canonical_interpret import INTERPRET_VERSION, interpret_all
from corpus.tools.canonical.canonical_select import SELECT_PASS, SELECT_VERSION
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES
from corpus.tools.canonical.load_pass import LOAD_PASS, LOAD_VERSION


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
    conn, _db, _sources = build_interpreted(tmp_path)
    assert build_plan(conn).action == REBUILD


def check_a_current_corpus_plans_nothing(tmp_path) -> None:
    conn, _db, _sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    assert build_plan(conn).action == CURRENT


def check_a_stale_interpret_stamp_plans_one_pass(tmp_path) -> None:
    """The common case: interpret code moved, corpus not re-run -- one pass, no re-import."""
    conn, _db, _sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'interpret'")
    plan = build_plan(conn)
    assert plan.action == INTERPRET and "0.0.1" in plan.reason
    # reject: a corpus interpreted before layer stamping existed has no stamp at all --
    # the plan must treat NEVER exactly like stale, not like current.
    conn.execute("DELETE FROM tDerivation WHERE pass = 'interpret'")
    plan = build_plan(conn)
    assert plan.action == INTERPRET and "NEVER" in plan.reason


def check_a_stale_decoration_replans_both_tiers(tmp_path) -> None:
    """Tier 2 reads Tier 1's decoration, so a decorate bump re-runs phases 8 AND 9."""
    conn, _db, _sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'decorate'")
    assert build_plan(conn).action == DECORATE


def check_stale_tier1_plans_a_rebuild(tmp_path) -> None:
    """Tier 1 is built from scratch, entire or not at all -- any of its passes stale means
    the file is deleted and rebuilt."""
    conn, _db, _sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("UPDATE tDerivation SET version = '0.0.1' WHERE pass = 'load'")
    plan = build_plan(conn)
    assert plan.action == REBUILD and "load" in plan.reason
    # reject: a file with no tDerivation at all is not a canonical corpus and can only be
    # rebuilt -- never "converged".
    bare = sqlite3.connect(":memory:")
    assert build_plan(bare).action == REBUILD


def check_the_latest_stamp_decides(tmp_path) -> None:
    """A converged DB accumulates one stamp per (pass, version) it has ever run at; the
    NEWEST one is the code that last wrote the tables, so an old lingering stamp must not
    read as staleness."""
    conn, _db, _sources = build_interpreted(tmp_path)
    _as_canonically_built(conn)
    conn.execute("INSERT INTO tDerivation (pass, version, ran_at) "
                 "VALUES ('decorate', '0.0.1', '2020-01-01')")
    conn.execute("UPDATE tDerivation SET ID = 0 WHERE version = '0.0.1'")
    assert build_plan(conn).action == CURRENT
    # reject: the same old stamp with the NEWEST id is real staleness.
    conn.execute("UPDATE tDerivation SET ID = 999999 WHERE version = '0.0.1'")
    assert build_plan(conn).action == DECORATE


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
