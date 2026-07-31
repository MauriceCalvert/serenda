"""Recognising a module-level ``if __name__ == "__main__":`` guard.

Shared by two laws that read the same syntax for opposite purposes: L016 EXEMPTS
print() inside the guard (a CLI entry may print), while A010 FORBIDS the guard under
src/ at all (src/ is library code; the entry point belongs in tools/). One definition,
so the two can never drift into disagreeing about what a CLI entry looks like.

A flat script module (no package __init__), matching the workflow/tools/ convention.
"""
import ast


def is_main_guard(node: ast.AST) -> bool:
    """True for an ``if __name__ == "__main__":`` statement.

    Matches on the test's LEFT operand being the name ``__name__``, not on the compared
    string, so ``!= "__main__"`` and ``in ("__main__",)`` are caught too -- they are the
    same entry-point idiom. The reversed spelling ``"__main__" == __name__`` is NOT
    matched; it is vanishingly rare and both laws would rather under-claim than assert
    a shape they do not actually detect.
    """
    return (isinstance(node, ast.If)
            and isinstance(node.test, ast.Compare)
            and isinstance(node.test.left, ast.Name)
            and node.test.left.id == "__name__")


def main_guard_span(tree: ast.Module) -> tuple[int, int] | None:
    """Line span of the module's top-level main guard, or None if it has none."""
    for node in tree.body:
        if is_main_guard(node):
            return (node.lineno, node.end_lineno or node.lineno)
    return None
