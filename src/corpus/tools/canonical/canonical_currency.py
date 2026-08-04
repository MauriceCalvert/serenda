"""Which suffix of the build chain is stale -- the smart build's one decision.

The corpus proves its own currency through `tDerivation`: every pass stamps
(pass, version), so comparing each pass's LATEST stamp against the version constant in the
code that would run it says exactly what a re-run must redo. The chain is ordered, so the
first stale pass decides the plan -- everything after it is rebuilt on the new input anyway:

    load / quantise / select stale or missing  ->  REBUILD (Tier 1 is built from scratch,
                                                   entire or not at all; the driver deletes
                                                   the file and starts over)
    decorate stale                             ->  DECORATE (phase 8, then 9 -- Tier 2's
                                                   input moved)
    interpret stale                            ->  INTERPRET (phase 9 alone; one pass, not
                                                   a re-import of 1,884 sources)
    everything matches                         ->  CURRENT (nothing to run)

The plan trusts the stamps; it is not the proof. `canonical_certify` remains the mandatory
gate after every convergence, and a half-written corpus that kept its stamps fails THERE --
the driver's job is to converge versions, the gate's to prove the result.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.canonical_decorate import DECORATE_PASS, DECORATE_VERSION
from corpus.tools.canonical.canonical_interpret import INTERPRET_PASS, INTERPRET_VERSION
from corpus.tools.canonical.canonical_quantise import QUANTISE_PASS, QUANTISE_VERSION
from corpus.tools.canonical.canonical_select import SELECT_PASS, SELECT_VERSION
from corpus.tools.canonical.load_pass import LOAD_PASS, LOAD_VERSION

REBUILD = "rebuild"
DECORATE = "decorate"
INTERPRET = "interpret"
CURRENT = "current"


@dataclass(frozen=True)
class BuildPlan:
    action: str                  # REBUILD | DECORATE | INTERPRET | CURRENT
    reason: str                  # the stamp comparison that decided it, for the log


def latest_stamp(conn: sqlite3.Connection, pass_name: str) -> str | None:
    """The version of ``pass_name``'s most recent stamp, or None if it never ran.

    LATEST by id, not the only row: a converged DB accumulates one stamp per (pass,
    version) it has ever run at (interpret excepted -- `interpret_all` replaces its own),
    and the newest one is the code that last wrote the pass's tables."""
    row = conn.execute(
        "SELECT version FROM tDerivation WHERE pass = ? ORDER BY ID DESC LIMIT 1",
        (pass_name,)).fetchone()
    return None if row is None else str(row[0])


def build_plan(conn: sqlite3.Connection) -> BuildPlan:
    """Compare every pass's latest stamp against its code version; first stale pass wins."""
    has_derivation = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'tDerivation'"
        ).fetchone()
    if has_derivation is None:
        return BuildPlan(REBUILD, "no tDerivation table: not a canonical corpus")
    for pass_name, version in ((LOAD_PASS, LOAD_VERSION), (QUANTISE_PASS, QUANTISE_VERSION),
                               (SELECT_PASS, SELECT_VERSION)):
        got = latest_stamp(conn, pass_name)
        if got != version:
            return BuildPlan(REBUILD, (
                f"Tier-1 pass '{pass_name}' stamped {got or 'NEVER'} against code "
                f"{version}: Tier 1 is rebuilt from scratch, entire or not at all"))
    got = latest_stamp(conn, DECORATE_PASS)
    if got != DECORATE_VERSION:
        return BuildPlan(DECORATE, (
            f"decoration stamped {got or 'NEVER'} against code {DECORATE_VERSION}: "
            f"phases 8 and 9 re-run (Tier 2 reads Tier 1's decoration)"))
    got = latest_stamp(conn, INTERPRET_PASS)
    if got != INTERPRET_VERSION:
        return BuildPlan(INTERPRET, (
            f"interpretation stamped {got or 'NEVER'} against code {INTERPRET_VERSION}: "
            f"phase 9 re-runs -- one pass, not a re-import"))
    return BuildPlan(CURRENT, "every pass's latest stamp matches its code version")
