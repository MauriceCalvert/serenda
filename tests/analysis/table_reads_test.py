"""`TABLE_READS` is MEASURED, not just declared (#0267).

`analysis_engine.TABLE_READS` records, per Tier-2 layer table, whether the engine READS it
(empty reason) or not (a reason naming why). That is a declaration a reader checks against the
code -- the exact state `FLAGS` was built to escape, where a module-level list was asserted and
then falsified by a coverage run. This is the equivalent for TABLES: it traces the SQL a real
run issues and refuses BOTH directions --

  * a table DECLARED read that only phase 1's gate touches (never a phase 2-12 read) -> FAIL;
  * a layer table a phase 2-12 READS that TABLE_READS omits or marks not-read -> FAIL.

Phase 1 is the build-precondition gate: it `COUNT(*)`s every layer table (present or empty), so
its statements are excluded by tracing PER PHASE and unioning only phases 2-12. The corpus-backed
trace SKIPS without `canonical.db` (the worktree case); the compare logic -- the falsifiable core
-- is tested hermetically, so the reject fixtures run everywhere.
"""
from __future__ import annotations

import re

import pytest

from analysis.io.corpus_reader import open_ro
from analysis.io.selection import Slice
from corpus.tools.canonical.decorate_schema import DECO_TABLES
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES
from tools.analysis import analysis_engine as engine

_FROM_JOIN = re.compile(r"\b(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_]*)", re.IGNORECASE)


def _universe() -> frozenset[str]:
    """The layer tables TABLE_READS is ABOUT -- phase 1's own gated set (A007: from the writers'
    schemas, so a table added to phase 8 joins the universe the day it is added)."""
    return frozenset(DECO_TABLES) | frozenset(INTERPRET_TABLES)


def _declared() -> dict[str, str]:
    return dict(engine.TABLE_READS)


def _declared_read() -> frozenset[str]:
    """The tables TABLE_READS says the engine READS (empty reason)."""
    return frozenset(t for t, reason in engine.TABLE_READS if reason == "")


def _tables_in(statements: list[str]) -> frozenset[str]:
    """Every table/view named after FROM/JOIN in the traced SQL."""
    return frozenset(m.group(1) for s in statements for m in _FROM_JOIN.finditer(s))


def compare(*, declared_read: frozenset[str], observed: frozenset[str],
            universe: frozenset[str], listed: frozenset[str]) -> tuple[frozenset[str], frozenset[str]]:
    """(phantom, undeclared) restricted to the layer universe.

    phantom = declared read but never observed in phases 2-12 (only the gate touches it).
    undeclared = observed read but marked not-read, or absent from TABLE_READS entirely.
    """
    obs = observed & universe
    phantom = declared_read - obs
    undeclared = obs - declared_read
    return phantom, undeclared | (obs - listed)


def _observed_reads(db_path: str, out_dir: str) -> frozenset[str]:
    """Trace the SQL of a real run PER PHASE and union the tables read by phases 2-12.

    Replicates `run_engine`'s loop (fail-fast, `_ids` threading) with a trace callback on the
    engine's own connection, clearing the buffer at each phase so phase 1's gate `COUNT(*)`s are
    never attributed to a read.
    """
    conn = open_ro(db_path)
    buf: list[str] = []
    conn.set_trace_callback(buf.append)
    slice_ = Slice(name="table_reads_test", genre="invention", limit=2)
    ctx = engine.Context(conn=conn, slice=slice_, db_path=db_path, out_dir=out_dir)
    observed: set[str] = set()
    for phase in engine.PHASES:
        del buf[:]
        report = phase.run(ctx)
        if phase.number != 1:
            observed |= set(_tables_in(list(buf)))
        if "_ids" in report:
            ctx = engine.Context(conn=conn, slice=slice_, db_path=db_path, out_dir=out_dir,
                                 movements=report.pop("_ids"))
    conn.close()
    return frozenset(observed)


# ---- hermetic reject fixtures (the falsifiable core, run everywhere) --------------------

def check_a_declared_read_only_the_gate_touches_is_phantom() -> None:
    phantom, _ = compare(declared_read=frozenset({"tKeyArea"}), observed=frozenset(),
                         universe=frozenset({"tKeyArea"}), listed=frozenset({"tKeyArea"}))
    assert phantom == {"tKeyArea"}, phantom


def check_an_undeclared_read_is_flagged() -> None:
    _, undeclared = compare(declared_read=frozenset(), observed=frozenset({"tSection"}),
                            universe=frozenset({"tSection"}), listed=frozenset())
    assert undeclared == {"tSection"}, undeclared


def check_a_read_and_declared_table_is_clean() -> None:
    """The negative that stops it becoming a ban: tKeyArea IS read AND declared -> no report."""
    phantom, undeclared = compare(declared_read=frozenset({"tKeyArea"}),
                                  observed=frozenset({"tKeyArea"}),
                                  universe=frozenset({"tKeyArea"}), listed=frozenset({"tKeyArea"}))
    assert not phantom and not undeclared, (phantom, undeclared)


def check_a_table_absent_from_table_reads_is_flagged() -> None:
    """A layer table a phase reads that TABLE_READS omits entirely must fire (not silently pass)."""
    _, undeclared = compare(declared_read=frozenset(), observed=frozenset({"tThemeNew"}),
                            universe=frozenset({"tThemeNew"}), listed=frozenset())
    assert "tThemeNew" in undeclared


def check_table_reads_lists_the_whole_layer_universe() -> None:
    """TABLE_READS must name every DECO+INTERPRET table, or a new layer table is invisible."""
    missing = _universe() - frozenset(_declared())
    assert not missing, f"TABLE_READS omits layer tables {sorted(missing)} -- add them (read or not)"


# ---- corpus-backed measurement (skips without canonical.db) -----------------------------

def check_declared_reads_match_the_traced_run(canonical_db: str, tmp_path) -> None:
    observed = _observed_reads(canonical_db, str(tmp_path / "mined"))
    phantom, undeclared = compare(declared_read=_declared_read(), observed=observed,
                                  universe=_universe(), listed=frozenset(_declared()))
    assert not phantom, (
        f"TABLE_READS declares {sorted(phantom)} READ, but no phase 2-12 SQL touched them -- "
        f"only phase 1's gate does. Give each a reason, or fix the phase that stopped reading it.")
    assert not undeclared, (
        f"phases 2-12 read {sorted(undeclared)}, which TABLE_READS omits or marks not-read -- "
        f"update the declaration to match what the engine now does.")
