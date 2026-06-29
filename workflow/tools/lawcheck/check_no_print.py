"""L016 checker: no print() in library code; use logging.

Exempt: a print() inside the module's `if __name__ == "__main__":` guard (CLI
entry), and a print() that passes an explicit `file=` stream (intentional
stderr/stdout debug instrumentation). A print() in library code is the violation.
"""
import ast

from violation import Violation

_LAW = "L016"


def _is_main_guard(test: ast.expr) -> bool:
    return (isinstance(test, ast.Compare)
            and isinstance(test.left, ast.Name)
            and test.left.id == "__name__")


def _main_guard_span(tree: ast.Module) -> tuple[int, int] | None:
    for node in tree.body:
        if isinstance(node, ast.If) and _is_main_guard(node.test):
            return (node.lineno, node.end_lineno or node.lineno)
    return None


def _is_bare_print(node: ast.AST) -> bool:
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "print"
            and not any(kw.arg == "file" for kw in node.keywords))


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per library-code print() call."""
    tree = ast.parse(source, filename=path)
    span = _main_guard_span(tree)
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
