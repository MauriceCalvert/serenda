"""L028's position half: WHERE DOES THIS EXPRESSION SIT.

The three operator sets and the one walk that answers the two questions S3.4's b2 and
b3 ask about a modulus -- is it in a subscript, is it in a test -- plus the `AugAssign`
normalisation, which manufactures the `ast.BinOp` an augmented assignment does not have.

Split from `r1_rules.py` under M008 (S3.3a): the position sets move when Python gains a
test context, the rules move when R1 is re-read. This module imports nothing local; the
local chain runs one way, `r1_positions` <- `r1_rules` <- `check_l028`.
"""
import ast
from dataclasses import dataclass

_MOD_OPS = (ast.Mod,)
_SCALE_OPS = (ast.Mult, ast.Div, ast.FloorDiv)
_COMBINE_OPS = _SCALE_OPS + _MOD_OPS


@dataclass(frozen=True)
class ModPositions:
    """Where every BinOp sits, from ONE walk, plus the AugAssign normalisation (S3.4).

    `subscript_mods` and `test_mods` are `id()` sets because an `ast` node is not hashable
    by value, and both are by SUBTREE containment, so a modulus inside a `BoolOp` test
    qualifies. `synthetic` holds the nodes themselves: `arc_pos /= total_bars` carries no
    BinOp node, and without it the augmented spelling of every rule would be legal.
    """

    subscript_mods: frozenset[int]
    test_mods: frozenset[int]
    synthetic: tuple[ast.BinOp, ...]


def _binop_ids(*, node: ast.AST | None) -> set[int]:
    """The ids of every BinOp in *node*'s subtree (empty for None)."""
    if node is None:
        return set()
    return {id(n) for n in ast.walk(node) if isinstance(n, ast.BinOp)}


def _test_roots(*, node: ast.AST) -> list[ast.AST | None]:
    """The subtrees S3.4 counts as a test position, for one node."""
    if isinstance(node, (ast.If, ast.IfExp, ast.Assert)):
        return [node.test]
    if isinstance(node, ast.comprehension):
        return list(node.ifs)
    if isinstance(node, ast.Return):
        return [node.value]
    return []


def mod_positions(*, tree: ast.AST) -> ModPositions:
    """One walk yielding the two containment sets and the AugAssign normalisation."""
    subscripts: set[int] = set()
    tests: set[int] = set()
    synthetic: list[ast.BinOp] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript):
            subscripts |= _binop_ids(node=node.slice)
        for root in _test_roots(node=node):
            tests |= _binop_ids(node=root)
        if isinstance(node, ast.AugAssign) and isinstance(node.op, _COMBINE_OPS):
            synthetic.append(ast.BinOp(
                left=node.target, op=node.op, right=node.value,
                lineno=node.lineno, end_lineno=node.end_lineno))
    return ModPositions(subscript_mods=frozenset(subscripts),
                        test_mods=frozenset(tests), synthetic=tuple(synthetic))
