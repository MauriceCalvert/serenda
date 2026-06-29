"""Shared violation record for the law checkers (E007 enforcement).

A flat script module (no package __init__), mirroring the workflow/tools/
convention used by validate.py + findings_lib.py: sibling imports, on sys.path
when run as a script or discovered by pytest.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Violation:
    """One law breach found by a checker, keyed by law id and source location."""

    law: str
    path: str
    line: int
    message: str

    def format(self) -> str:
        """One-line, grep-friendly rendering: path:line: [LAW] message."""
        return f"{self.path}:{self.line}: [{self.law}] {self.message}"
