"""The constraint-stripped DDL (not collected: no _test suffix).

Lifted out of `certify_fixture` so a schema-level fixture does not drag in the
decoration and interpretation layers. It is about the DDL and nothing else, and a
certify battery that had to import phase 8 to get at it would fail to collect whenever
phase 8 was mid-repoint -- which is exactly what happened.

Some invariants restate a constraint the SCHEMA already enforces: a numerator-1 metre, a
preference reason on an unpreferred movement. Those rejects must be built against a
database WITHOUT the belt, because the gate has to catch them where the belt is absent --
a hand-edited DB, a partial restore, a schema migration.
"""
from __future__ import annotations

import re

from corpus.tools.canonical.canonical_schema import DDL

# Drop table-level UNIQUE/CHECK constraints (whole lines), then repair the comma the
# removal leaves dangling before the closing paren.
_CONSTRAINT_LINE = re.compile(r"^\s*(UNIQUE|CHECK)\s*\(.*$", re.MULTILINE)
_DANGLING = re.compile(r",(\s*\n\s*\)\s*STRICT;)")


def stripped_ddl() -> str:
    """The real DDL with its table-level UNIQUE/CHECK constraints removed."""
    _assert_one_line_constraints()
    _assert_no_comment_among_the_constraints()
    without = _CONSTRAINT_LINE.sub("", DDL)
    repaired = _DANGLING.sub(r"\1", without)
    assert "CHECK (" not in repaired and "UNIQUE (" not in repaired, (
        "the constraint stripper missed something -- the reject fixtures would then "
        "be blocked by the belt instead of testing the gate")
    return repaired


def _assert_one_line_constraints() -> None:
    """Every CHECK/UNIQUE must fit on one line, because the stripper is line-based.

    A constraint wrapped across two lines loses only its first line and leaves the
    continuation behind (`OR preference_reason IN (...)`), which is a syntax error at
    the far end -- in a test fixture, where it reads as the fixture being broken rather
    than the schema. Caught here, at the DDL, where the fix is obvious.
    """
    dangling = [line.strip() for line in DDL.splitlines()
                if line.strip().startswith(("CHECK", "UNIQUE"))
                and not line.rstrip().endswith((",", ")"))]
    assert not dangling, (
        f"these constraints span more than one line: {dangling}. Join each onto one "
        f"line -- the reject fixtures strip constraints line by line, so a wrapped one "
        f"leaves its own tail behind.")


def _assert_no_comment_among_the_constraints() -> None:
    """No `--` comment may sit between a table's first constraint and its closing paren.

    The stripper removes constraint LINES; the dangling-comma repair then expects the
    last column's comma to be followed by nothing but whitespace before `) STRICT;`. A
    comment parked in the constraint block survives the strip, sits between the two, and
    the comma is never repaired -- which surfaces as `near ")": syntax error` in whatever
    fixture happened to build a database, nowhere near the schema that caused it.

    Comment the constraint at the COLUMN it constrains, where every other explanation in
    this DDL already lives.
    """
    offenders: list[str] = []
    in_constraints = False
    for line in DDL.splitlines():
        stripped = line.strip()
        if stripped.startswith(("CHECK", "UNIQUE")):
            in_constraints = True
        elif stripped.startswith(")"):
            in_constraints = False
        elif in_constraints and stripped.startswith("--"):
            offenders.append(stripped)
    assert not offenders, (
        f"these comments sit among the table-level constraints: {offenders}. Move each "
        f"up to the column it explains -- the stripper drops constraint lines and then "
        f"repairs the dangling comma, and a comment left between the two blocks the "
        f"repair.")
