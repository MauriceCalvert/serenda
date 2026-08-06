"""L028's judgement half: IS THIS EXPRESSION ILLEGAL.

The nine rules over R1's three families (S3.4), every one purely syntactic, and the
declarative `_RULES` table whose ORDER is the precedence -- so changing precedence is
a line move, not a re-read of nine nested branches (A001, S3.3a).

Split three ways under M008: classification is a question about a NAME (`r1_units`),
position a question about WHERE an expression sits (`r1_positions`), judgement a
question about WHAT it does (here).
"""
import ast
from typing import Callable

from r1_positions import _COMBINE_OPS, _MOD_OPS, _SCALE_OPS, ModPositions
from r1_units import UnitRegistry, classify

_RATIO_CALLS = frozenset({"Fraction", "float", "Decimal"})


def _op_in(*, node: ast.AST, ops: tuple) -> bool:
    """True when *node* is a BinOp whose operator is one of *ops*."""
    return isinstance(node, ast.BinOp) and isinstance(node.op, ops)


def _float_const(*, node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, float)


def _is_len_call(*, node: ast.AST) -> bool:
    """True for a `len(...)` call, by callee name."""
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    return (isinstance(func, ast.Name) and func.id == "len") or (
        isinstance(func, ast.Attribute) and func.attr == "len")


def _unit_ratio(*, node: ast.AST, registry: UnitRegistry) -> bool:
    """A float literal strictly in (0, 1), or a name the `dimensionless` span claims."""
    if _float_const(node=node) and 0 < node.value < 1:
        return True
    if isinstance(node, ast.Name):
        return registry.is_dimensionless(name=node.id)
    if isinstance(node, ast.Attribute):
        return registry.is_dimensionless(name=node.attr)
    return False


def _mixed_units(*, node: ast.AST, registry: UnitRegistry, positions: ModPositions) -> bool:
    if not _op_in(node=node, ops=_COMBINE_OPS):
        return False
    left = classify(node=node.left, registry=registry)[0]
    right = classify(node=node.right, registry=registry)[0]
    return left != "none" and right != "none" and left != right


def _index_modulus(*, node: ast.AST, registry: UnitRegistry, positions: ModPositions) -> bool:
    if not _op_in(node=node, ops=_MOD_OPS):
        return False
    return (classify(node=node.left, registry=registry)[1] == "index"
            and classify(node=node.right, registry=registry)[0] in ("none", "notes"))


def _index_modulus_in_subscript(*, node: ast.AST, registry: UnitRegistry,
                                positions: ModPositions) -> bool:
    return (_op_in(node=node, ops=_MOD_OPS) and id(node) in positions.subscript_mods
            and classify(node=node.left, registry=registry)[1] == "index")


def _literal_period_in_test(*, node: ast.AST, registry: UnitRegistry,
                            positions: ModPositions) -> bool:
    if not (_op_in(node=node, ops=_MOD_OPS) and id(node) in positions.test_mods):
        return False
    right = node.right
    is_int = isinstance(right, ast.Constant) and isinstance(right.value, int)
    return is_int or _is_len_call(node=right)


def _fraction_of_total(*, node: ast.AST, registry: UnitRegistry,
                       positions: ModPositions) -> bool:
    if not _op_in(node=node, ops=_SCALE_OPS):
        return False
    pairs = ((node.left, node.right), (node.right, node.left))
    return any(classify(node=a, registry=registry)[1] == "total"
               and _unit_ratio(node=b, registry=registry) for a, b in pairs)


def _total_over_count(*, node: ast.AST, registry: UnitRegistry,
                      positions: ModPositions) -> bool:
    if not _op_in(node=node, ops=(ast.Div, ast.FloorDiv)):
        return False
    right = classify(node=node.right, registry=registry)
    return (classify(node=node.left, registry=registry)[1] == "total"
            and right[0] in ("none", "notes") and right[1] != "total")


def _position_over_total(*, node: ast.AST, registry: UnitRegistry,
                         positions: ModPositions) -> bool:
    return (_op_in(node=node, ops=(ast.Div,))
            and classify(node=node.left, registry=registry)[1] == "index"
            and classify(node=node.right, registry=registry)[1] == "total")


def _position_over_total_via_call(*, node: ast.AST, registry: UnitRegistry,
                                  positions: ModPositions) -> bool:
    if not isinstance(node, ast.Call) or len(node.args) != 2 or node.keywords:
        return False
    name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
    if name not in _RATIO_CALLS:
        return False
    second = classify(node=node.args[1], registry=registry)
    return (classify(node=node.args[0], registry=registry)[1] == "index"
            and (second[1] == "total" or second[0] == "time"))


def _scaled_by_float_literal(*, node: ast.AST, registry: UnitRegistry,
                             positions: ModPositions) -> bool:
    if not _op_in(node=node, ops=_SCALE_OPS):
        return False
    pairs = ((node.left, node.right), (node.right, node.left))
    return any(classify(node=a, registry=registry)[0] != "none" and _float_const(node=b)
               for a, b in pairs)


_Predicate = Callable[..., bool]

_RULES: tuple[tuple[str, _Predicate], ...] = (
    ("L028a",  _mixed_units),
    ("L028b1", _index_modulus),
    ("L028b2", _index_modulus_in_subscript),
    ("L028b3", _literal_period_in_test),
    ("L028c1", _fraction_of_total),
    ("L028c2", _total_over_count),
    ("L028c3", _position_over_total),
    ("L028c4", _position_over_total_via_call),
    ("L028d",  _scaled_by_float_literal),
)


def first_matching_rule(*, node: ast.AST, registry: UnitRegistry,
                        positions: ModPositions) -> str:
    """The first rule id matching *node* in S3.4's table order, or "" for none."""
    for rule_id, predicate in _RULES:
        if predicate(node=node, registry=registry, positions=positions):
            return rule_id
    return ""
