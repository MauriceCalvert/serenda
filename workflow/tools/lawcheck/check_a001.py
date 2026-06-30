"""A001 checker: if-chains forbidden, use declarative rules (registry dispatch).

Flags an if/elif chain shaped like registry dispatch: either 3+ elif branches,
or 2+ elif branches whose tests are ALL equality on one variable (var == const).
Heterogeneous-predicate chains pass -- false positives are the enemy, so only the
registry-dispatch shape is rejected (operator: scope tightly).

An if/elif chain is nested in the AST: an ast.If whose orelse is a single ast.If.
We anchor on the chain HEAD (an If that is not itself the orelse of another If),
walk its elif continuations, and judge the collected tests once.
"""
import ast

from violation import Violation

_LAW = "A001"
_MIN_ELIF_ANY = 3
_MIN_ELIF_EQ = 2


def _chain_continuations(head: ast.If) -> list[ast.If]:
    """The elif If-nodes following a chain head (the head itself excluded)."""
    out: list[ast.If] = []
    node = head
    while len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
        node = node.orelse[0]
        out.append(node)
    return out


def _eq_on_var(test: ast.expr) -> str | None:
    """The variable name if test is `var == const`, else None."""
    if not isinstance(test, ast.Compare):
        return None
    if len(test.ops) != 1 or not isinstance(test.ops[0], ast.Eq):
        return None
    if not isinstance(test.left, ast.Name):
        return None
    if not isinstance(test.comparators[0], ast.Constant):
        return None
    return test.left.id


def _all_eq_one_var(tests: list[ast.expr]) -> bool:
    """True when every test is `var == const` on a single shared variable."""
    names = [_eq_on_var(t) for t in tests]
    return len(set(names)) == 1 and names[0] is not None


def _is_dispatch(*, head: ast.If, elifs: list[ast.If]) -> bool:
    """A chain is registry-shaped dispatch by elif count or homogeneous equality."""
    if len(elifs) >= _MIN_ELIF_ANY:
        return True
    tests = [head.test] + [e.test for e in elifs]
    return len(elifs) >= _MIN_ELIF_EQ and _all_eq_one_var(tests)


def check(*, path: str, source: str) -> list[Violation]:
    """Return one violation per registry-shaped if/elif chain head."""
    tree = ast.parse(source, filename=path)
    heads: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            for cont in _chain_continuations(node):
                heads.add(id(cont))
    out: list[Violation] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.If) or id(node) in heads:
            continue
        elifs = _chain_continuations(node)
        if not _is_dispatch(head=node, elifs=elifs):
            continue
        out.append(Violation(
            law=_LAW, path=path, line=node.lineno,
            message="registry-shaped if/elif dispatch (A001); use a declarative rule table",
        ))
    return out
