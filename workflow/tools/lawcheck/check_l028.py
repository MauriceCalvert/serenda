"""L028 checker: no arithmetic across disjoint musical units (R1, ruling 2026-08-05).

The walk, the opt-out and the message only; `r1_units.py` answers what a name means,
`r1_positions.py` where an expression sits, and `r1_rules.py` whether it is illegal
(S3.3a, M008).

A legitimate site declares itself with a `# lawcheck: L028 <reason>` comment on ANY
line of the offending expression -- the L001 convention widened to a multi-line
expression, because the tree's real violations are parenthesised across lines.
Whether the registry classifies a name CORRECTLY is a named review-gate (E007).

A malformed source raises SyntaxError from ast.parse; that is an unrecoverable input
error, so it propagates (no try block here either, per L001/D015).
"""
import ast

import pathroot
import r1_positions
import r1_rules
import r1_units
from violation import Violation

_LAW = "L028"
_MARKER = "# lawcheck: L028"


def _justification(*, lines: list[str], node: ast.AST) -> str:
    """The reason text on any line of *node*'s own source span, or "" when absent or empty.

    L001's checker reads one line because a `try:` IS one line. An L028 violation is an
    expression, and the tree's real ones are parenthesised across several -- so the marker
    is accepted anywhere in [node.lineno, node.end_lineno], and the law text says so.
    """
    last: int = getattr(node, "end_lineno", None) or node.lineno
    for n in range(node.lineno, min(last, len(lines)) + 1):
        _, marker, reason = lines[n - 1].partition(_MARKER)
        if marker and reason.strip():
            return reason.strip()
    return ""


def _operands(*, node: ast.AST) -> tuple[ast.AST, ...]:
    """The two operands to report: a BinOp's sides, a Call's positional arguments."""
    if isinstance(node, ast.BinOp):
        return (node.left, node.right)
    return tuple(node.args) if isinstance(node, ast.Call) else ()


def _message(*, rule: str, node: ast.AST, registry: r1_units.UnitRegistry) -> str:
    """The rule id, both operand classifications, and the fix."""
    shown = " vs ".join(
        "/".join(r1_units.classify(node=operand, registry=registry))
        for operand in _operands(node=node))
    return (f"{rule}: arithmetic across disjoint musical units ({shown}); derive the "
            f"quantity in its own unit, or justify the site with a trailing "
            f"'# lawcheck: L028 <reason>' on any line of the expression")


def _scope(*, tree: ast.AST) -> dict[int, str]:
    """Node id -> enclosing function name, "" at module level."""
    out: dict[int, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for inner in ast.walk(node):
                out[id(inner)] = node.name
    return out


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per UNJUSTIFIED cross-unit expression (one per site).

    Test code is exempt (operator ruling 2026-08-13), the exemption M008 already carries and
    for the same reason: a test routinely constructs an expected value by the subject's own
    arithmetic, so the unit registry -- built for `src/` -- misreads a test helper's
    scaffolding as a cross-unit clock. `pathroot.is_test` decides the boundary the two laws
    share.
    """
    if pathroot.is_test(path=path):
        return []
    tree = ast.parse(source, filename=path)
    lines: list[str] = source.splitlines()
    registry = r1_units.load_unit_registry()
    positions = r1_positions.mod_positions(tree=tree)
    scopes = _scope(tree=tree)
    walked = [n for n in ast.walk(tree) if isinstance(n, (ast.BinOp, ast.Call))]
    out: list[Violation] = []
    for node in walked + list(positions.synthetic):
        if _justification(lines=lines, node=node):
            continue
        rule = r1_rules.first_matching_rule(node=node, registry=registry, positions=positions)
        if rule:
            out.append(Violation(
                law=_LAW, path=path, line=node.lineno, scope=scopes.get(id(node), ""),
                message=_message(rule=rule, node=node, registry=registry)))
    return out
