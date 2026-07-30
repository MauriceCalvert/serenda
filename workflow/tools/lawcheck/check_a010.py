"""A010 checker: src/ is library code, so nothing under it carries a CLI entry.

A ``if __name__ == "__main__":`` guard inside src/ marks a module that is BOTH a library
and a program, and the two roles pull it in opposite directions. The library half must
stay cheaply importable; the CLI half wants argv parsing, printing and file writes --
an imperative shell inside the functional core, against A008. It also splits invocation
across two incompatible styles (`python -m pkg.mod` for the ones in src/, `python
tools/x.py` for the ones outside), which is what the sys.path bootstraps existed to
paper over.

The entry point belongs in tools/, which stays outside the distribution on purpose. The
fix is never to move a library file: keep the callable in src/ and put the argv parsing
in a tools/ script that imports it.

Front-anchored on the path's first segment, exactly like A009: only ``src/...`` is
governed, so a guard in tools/, tests/ or workflow/ passes. Vendored code opts out via
the driver's ``# lawcheck: vendored`` marker.

A malformed source raises SyntaxError from ast.parse; that unrecoverable input error
propagates (L001/D015), no try-catch here.
"""
import ast

from mainguard import is_main_guard
from pathroot import first_segment
from violation import Violation

_LAW = "A010"
_LIBRARY_DIR = "src"


def check(*, path: str, source: str) -> list[Violation]:
    """One violation per module-level __main__ guard in a file under src/."""
    if first_segment(path=path) != _LIBRARY_DIR:
        return []
    return [Violation(
        law=_LAW, path=path, line=node.lineno,
        message="__main__ guard under src/ (A010); src/ is library code -- keep the "
                "callable here and move the argv parsing to a tools/ script")
        for node in ast.parse(source, filename=path).body if is_main_guard(node)]
