"""ONE calibration, declared: the Tier-2 snapshot's run_date discipline + version stamp.

Split from `certify_interpret` under M008. The seam is one question asked two ways -- "is
this layer a single, named calibration?": every table carries exactly one run_date (rows
from two runs must not be compared with each other), and the layer carries exactly one
interpret stamp at the version of the code doing the checking (labels from code the
checker has moved past must not pass as current).
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.canonical_interpret import INTERPRET_PASS, INTERPRET_VERSION
from corpus.tools.canonical.certify_types import INTERPRETATION_INVARIANT, Violation
from corpus.tools.canonical.interpret_schema import INTERPRET_TABLES


def interpret_stamps(conn: sqlite3.Connection) -> list[str]:
    """Every interpret stamp this DB carries, as 'version@ran_at', oldest first."""
    return [f"{v}@{r}" for v, r in conn.execute(
        "SELECT version, ran_at FROM tDerivation WHERE pass = ? ORDER BY ID",
        (INTERPRET_PASS,))]


def check_interpret_stamp(conn: sqlite3.Connection) -> list[Violation]:
    """The layer names the interpret code that wrote it, and it must be THIS code.

    `interpret_all` replaces the stamp on every run, so a present Tier-2 layer carries
    exactly one, at the running code's version. A missing stamp is a layer written before
    stamping existed; a mismatched one is a layer the code has moved past -- either way the
    labels no longer mean what the current code means by them, and every consumer from the
    span gates to the analysis engine would be reading yesterday's calibration as today's."""
    stamps = interpret_stamps(conn)
    if len(stamps) == 1 and stamps[0].startswith(f"{INTERPRET_VERSION}@"):
        return []
    return [Violation(invariant=INTERPRETATION_INVARIANT, subject="Tier-2 layer", message=(
        f"carries interpret stamp(s) {stamps or 'NONE'} against code version "
        f"{INTERPRET_VERSION}. The pass replaces its single stamp on every run, so this "
        f"layer was written by other interpret code than the one certifying it -- re-run "
        f"tools/corpus/build_canonical.cmd (it re-interprets only what is stale), then "
        f"re-certify"))]


def check_snapshot(conn: sqlite3.Connection) -> list[Violation]:
    """One run_date per table: a layer must not mix two calibrations."""
    found = []
    for table in INTERPRET_TABLES:
        dates = [str(d) for (d,) in conn.execute(f"SELECT DISTINCT run_date FROM {table}")]
        if len(dates) > 1:
            found.append(Violation(invariant=INTERPRETATION_INVARIANT, subject=table, message=(
                f"carries {len(dates)} run_dates {sorted(dates)}. The pass rebuilds the whole "
                f"layer, so a second date means rows survived an earlier snapshot and the table "
                f"now mixes two calibrations of labels that are compared with each other")))
    return found
