"""L030 checker: no degrade-and-continue -- `hard_constraints=False` is forbidden.

Operator ruling 2026-08-21. L021 forbids a degrading fallback and D015 permits
logging a residual fault and continuing; between them the episode "organum
shadow" grew -- a follower solved with the counterpoint hard constraints turned
OFF (`hard_constraints=False`), rendering a parallel-thickened line so a
statement-clean but episode-infeasible subject still emitted instead of failing.
Every such degrade path -- the organum follower, the leader-aware solo fallback,
the free-tail organum -- routed through one syntactic signal: a solver call
passing `hard_constraints=False`. Forbid that signal and the whole family is
un-writable; a rep that cannot be realised cleanly must THROW (L030), never
switch to a degraded construction.

E007's split: the falsifiable half is this checker (a call passing
`hard_constraints=False` is rejected); whether a given throw fires for a
genuinely-infeasible config is a named review-gate. Like L025's, the shape is
NARROW on purpose -- it catches the one construct the law removed, and a future
degrade path wearing a different signal is a review-gate, not a false clean.

Test code is exempt (the `pathroot.is_test` boundary L028/L029/M008 share): a
test may legitimately construct a `hard_constraints=False` fixture to prove a
checker rejects it, exactly as this suite's own reject fixture does.
"""
import ast

from pathroot import is_test
from violation import Violation

_LAW = "L030"
_ARG = "hard_constraints"


def _is_relax_call(node: ast.AST) -> bool:
    """True for a call passing `hard_constraints=False` as a keyword."""
    if not isinstance(node, ast.Call):
        return False
    return any(
        kw.arg == _ARG
        and isinstance(kw.value, ast.Constant)
        and kw.value.value is False
        for kw in node.keywords
    )


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per `hard_constraints=False` call (none in test code)."""
    if is_test(path=path):
        return []
    tree = ast.parse(source, filename=path)
    out: list[Violation] = []
    for node in ast.walk(tree):
        if not _is_relax_call(node):
            continue
        out.append(Violation(
            law=_LAW, path=path, line=node.lineno,
            message=(
                "hard_constraints=False is a degrade-and-continue relax (L030); "
                "a rep that cannot be realised cleanly must THROW at source, "
                "never solve with the hard constraints turned off"
            ),
        ))
    return out
