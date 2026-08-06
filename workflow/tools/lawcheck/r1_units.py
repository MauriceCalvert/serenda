"""L028's name classifier: WHAT DOES THIS NAME MEAN.

Two independent lookups per identifier -- a UNIT (notes | time | metre | tempo |
density, or "none") and a ROLE (index | total, or "plain") -- read from
`data/lawcheck/r1_units.yaml`, whose span DECLARATION ORDER is load-bearing (S3.2).

Split from `r1_rules.py` under M008: classification is a question about a NAME,
judgement is a question about an EXPRESSION, and the two change for different
reasons -- the registry moves when the tree gains a naming convention, the rules
move when R1 is re-read (S3.3a).
"""
import ast
import fnmatch
from dataclasses import dataclass
from pathlib import Path

import yaml

# parents[3], NOT [2]: this module lives at workflow/tools/lawcheck/r1_units.py,
# three directories below the root. Copying grammar_recipes' exponent rather than
# recounting the depth is how that idiom goes wrong (S3.3a).
R1_UNITS_PATH: Path = (
    Path(__file__).resolve().parents[3] / "data" / "lawcheck" / "r1_units.yaml"
)
_UNIT_SPANS: tuple[str, ...] = ("dimensionless", "density", "tempo", "notes", "metre", "time")
# The one wrapper the tree actually puts in a denominator position. `classify` reads a
# Call by its CALLEE name, so `max(1, spec.bars - 1)` classifies ("none", "plain") and
# c4's second-argument test dies there -- which is why c4 caught neither of its two real
# sites. Seeing THROUGH the clamp is the look-through already applied to Subscript and
# UnaryOp. Deliberately a NAMED pair, never "any unclassified call propagates from its
# arguments": that generality would make `round(density * beats)` classify as `density`
# and cascade through rules a and d (S3.3).
_CLAMP_CALLS: frozenset[str] = frozenset({"min", "max"})
_ROLE_SPANS: tuple[str, ...] = ("index", "total")
_CACHE: dict[str, "UnitRegistry"] = {}


@dataclass(frozen=True)
class UnitRegistry:
    """The parsed r1_units.yaml. Span order is the declaration order and is load-bearing."""

    unit_spans: tuple[tuple[str, tuple[str, ...]], ...]
    role_spans: tuple[tuple[str, tuple[str, ...]], ...]

    def lookup(self, *, name: str) -> tuple[str, str]:
        low: str = name.lower()
        unit: str = "none"
        for span, patterns in self.unit_spans:
            if any(fnmatch.fnmatchcase(low, p) for p in patterns):
                unit = "none" if span == "dimensionless" else span
                break
        role: str = "plain"
        for span, patterns in self.role_spans:
            if any(fnmatch.fnmatchcase(low, p) for p in patterns):
                role = span
                break
        return (unit, role)

    def is_dimensionless(self, *, name: str) -> bool:
        """True only for a name the `dimensionless` span claims -- NOT for an unmatched
        name. Both classify as unit "none", and rule L028c1 must tell them apart: a
        declared ratio scaling a total is illegal, an unknown identifier is not."""
        low: str = name.lower()
        patterns = dict(self.unit_spans)["dimensionless"]
        return any(fnmatch.fnmatchcase(low, p) for p in patterns)


def _span(*, data: dict, name: str, source: str) -> tuple[str, tuple[str, ...]]:
    """One declared span, asserted present and non-empty."""
    raw = data.get(name)
    assert isinstance(raw, list) and raw, f"{source}: span '{name}' missing or empty"
    assert all(isinstance(p, str) for p in raw), f"{source}: span '{name}' must be strings"
    return (name, tuple(raw))


def load_unit_registry(*, path: Path = R1_UNITS_PATH) -> UnitRegistry:
    """Parse data/lawcheck/r1_units.yaml. Module-level cached by path."""
    key: str = str(path)
    if key in _CACHE:
        return _CACHE[key]
    assert path.is_file(), f"L028 unit registry not found: {path}"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{path}: r1_units.yaml must be a mapping"
    assert data.get("schema_version") == 1, f"{path}: schema_version must be 1"
    units = tuple(_span(data=data, name=n, source=str(path)) for n in _UNIT_SPANS)
    roles = tuple(_span(data=data, name=n, source=str(path)) for n in _ROLE_SPANS)
    seen: dict[str, str] = {}
    for span, patterns in units:
        for pattern in patterns:
            assert pattern not in seen, (
                f"{path}: pattern '{pattern}' is in both '{seen[pattern]}' and '{span}'; "
                f"a name classified twice is the review-gate failing silently")
            seen[pattern] = span
    _CACHE[key] = UnitRegistry(unit_spans=units, role_spans=roles)
    return _CACHE[key]


def _callee_name(*, node: ast.Call) -> str:
    """The callee's `id` for a Name and its `attr` for an Attribute, else ""."""
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return ""


def classify(*, node: ast.AST, registry: UnitRegistry) -> tuple[str, str]:
    """The (unit, role) of one expression node. Pure and total."""
    if isinstance(node, ast.Name):
        return registry.lookup(name=node.id)
    if isinstance(node, ast.Attribute):
        return registry.lookup(name=node.attr)
    if isinstance(node, ast.Call) and _callee_name(node=node) in _CLAMP_CALLS:
        seen = [classify(node=arg, registry=registry) for arg in node.args]
        units = [unit for unit, _role in seen if unit != "none"]
        roles = [role for _unit, role in seen if role != "plain"]
        return (units[0] if units else "none", roles[0] if roles else "plain")
    if isinstance(node, ast.Call):
        return registry.lookup(name=_callee_name(node=node))
    if isinstance(node, (ast.Subscript, ast.UnaryOp)):
        inner = node.value if isinstance(node, ast.Subscript) else node.operand
        return classify(node=inner, registry=registry)
    if isinstance(node, ast.BinOp):
        left = classify(node=node.left, registry=registry)
        right = classify(node=node.right, registry=registry)
        return (left[0] if left[0] != "none" else right[0],
                left[1] if left[1] != "plain" else right[1])
    return ("none", "plain")
