"""L001 checker: try blocks forbidden. No exceptions; fix at source, assert
preconditions, let unrecoverable state propagate (D015).

A malformed source raises SyntaxError from ast.parse; that is an unrecoverable
input error, so it propagates (no try-catch here either, per L001/D015).
"""
import ast

from violation import Violation

_LAW = "L001"
_TRY_NODES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per try/except/finally block in the source."""
    tree = ast.parse(source, filename=path)
    out: list[Violation] = []
    for node in ast.walk(tree):
        if isinstance(node, _TRY_NODES):
            out.append(Violation(
                law=_LAW, path=path, line=node.lineno,
                message="try/except forbidden (L001); assert preconditions, fix at source",
            ))
    return out
