"""L016 checker: no print() in library code; use logging.

Exempt: everything under `tools/`, a print() inside the module's
`if __name__ == "__main__":` guard (CLI entry), and a print() that passes an explicit
`file=` stream (intentional stderr/stdout debug instrumentation). A print() in LIBRARY
code is the violation.

The `tools/` exemption is the law's own wording made true. Before A010 the guard-span
exemption was enough, because a CLI lived in the library module it drove and its printing
sat literally inside the guard. A010 moved every entry point into `tools/` with its argv
handling in a `main()` -- OUTSIDE the guard -- so the narrow exemption started flagging
the reporting of programs whose entire job is to report. Writing `file=sys.stdout` at each
site would satisfy the checker while saying nothing; excluding a directory that A010
guarantees holds no library code says what is actually meant.

What counts as a CLI entry is `mainguard`'s to say, shared with A010 -- which forbids
that same guard under src/. Two laws over one piece of syntax, one definition of it.
"""
import ast

from mainguard import main_guard_span
from pathroot import first_segment
from violation import Violation

_LAW = "L016"
_ENTRY_POINT_DIR = "tools"


def _is_bare_print(node: ast.AST) -> bool:
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "print"
            and not any(kw.arg == "file" for kw in node.keywords))


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per library-code print() call."""
    if first_segment(path=path) == _ENTRY_POINT_DIR:
        return []
    tree = ast.parse(source, filename=path)
    span = main_guard_span(tree)
    out: list[Violation] = []
    for node in ast.walk(tree):
        if not _is_bare_print(node):
            continue
        if span is not None and span[0] <= node.lineno <= span[1]:
            continue
        out.append(Violation(
            law=_LAW, path=path, line=node.lineno,
            message="print() in library code (L016); use logging",
        ))
    return out
