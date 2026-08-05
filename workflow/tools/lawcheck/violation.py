"""Shared violation record for the law checkers (E007 enforcement).

A flat script module (no package __init__), mirroring the workflow/tools/
convention used by validate.py + findings_lib.py: sibling imports, on sys.path
when run as a script or discovered by pytest.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Violation:
    """One law breach found by a checker, keyed by law id and source location.

    `scope` and `magnitude` exist for `baseline.introduced`, which must decide whether a
    violation is NEW without being fooled by a line-number shift. `scope` names the thing
    the violation is about -- empty for a file- or module-level finding, the function name
    for a function-level one -- so the pair `(law, scope)` identifies it across edits.
    `magnitude` is the measured size for a size law and None for a categorical one, which
    is what lets "the module grew from 82 statements to 83" read as new while "it shrank
    to 81" does not. A checker that sets neither still diffs correctly, by count.
    """

    law: str
    path: str
    line: int
    message: str
    scope: str = ""
    magnitude: int | None = None

    def format(self) -> str:
        """One-line, grep-friendly rendering: path:line: [LAW] message."""
        return f"{self.path}:{self.line}: [{self.law}] {self.message}"
