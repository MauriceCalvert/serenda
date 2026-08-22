"""L001 checker: try blocks forbidden unless justified. Fix at source, assert
preconditions, let unrecoverable state propagate (D015).

Operator ruling 2026-08-02 relaxed L001 from a blanket ban to "forbidden unless
justified". Necessity is a judgement no checker can make, so E007's split
applies: this checker enforces the half that IS falsifiable -- an UNJUSTIFIED
try block is rejected -- and the truth of a justification is a named review-gate.

A justified block carries the marker as a trailing comment on its own `try:`
line, which ties one exemption to exactly one block and puts the reason where a
reviewer and `grep` both find it:

    try:  # lawcheck: L001 graphlib signals a cycle only by raising CycleError
        graphlib.TopologicalSorter(graph).prepare()
    except graphlib.CycleError as exc:
        ...

The reason must be non-empty: a bare marker is a silent bypass, which is the one
thing the relaxation must not become. Unlike the runner's whole-file `# lawcheck:
vendored`, this marker cannot be smuggled in via a string literal -- nothing but
a comment may follow `try:` on its line -- so no anchoring dance is needed.

A malformed source raises SyntaxError from ast.parse; that is an unrecoverable
input error, so it propagates (no try block here either, per L001/D015).

Test code is EXEMPT (operator ruling 2026-08-22), the exemption M008 and L028
already carry and for the same reason: a test legitimately reaches for try/except
as its own control flow (drive an input, tolerate the throw it provokes), which the
"fix at source" of a production law does not govern. The boundary is
`pathroot.is_test`, shared with those two laws so all three agree on where tests live.
"""
import ast

import pathroot
from violation import Violation

_LAW = "L001"
_TRY_NODES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
_MARKER = "# lawcheck: L001"


def _justification(*, lines: list[str], lineno: int) -> str:
    """The reason text on this try's own line, or "" when absent or empty."""
    if not 0 < lineno <= len(lines):
        return ""
    _, marker, reason = lines[lineno - 1].partition(_MARKER)
    return reason.strip() if marker else ""


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per UNJUSTIFIED try/except/finally block (none in test
    code, which the law does not govern -- see the module docstring)."""
    if pathroot.is_test(path=path):
        return []
    tree = ast.parse(source, filename=path)
    lines: list[str] = source.splitlines()
    out: list[Violation] = []
    for node in ast.walk(tree):
        if not isinstance(node, _TRY_NODES):
            continue
        if _justification(lines=lines, lineno=node.lineno):
            continue
        out.append(Violation(
            law=_LAW, path=path, line=node.lineno,
            message=(
                "unjustified try/except (L001); assert preconditions and fix at "
                "source, or justify it with a trailing "
                "'# lawcheck: L001 <reason>' on the try: line"
            ),
        ))
    return out
