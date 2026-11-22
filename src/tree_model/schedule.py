"""Expand seeded schedule choices before binding time."""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Iterator, Mapping

from .quantities import quantity
from .tree_frame import Frame
from .tree_budget import Budget
from .tree_values import ranked, require

_ZERO = F(0)


@dataclass(frozen=True)
class Expansion:
    seed: int
    env: Mapping
    roles: Mapping
    bar: F
    budget: Budget
    kinds: Mapping

    def series(self, nodes: tuple, path: str, indices: tuple, scopes: tuple,
               owner: str = "", index: int = 0) -> Iterator[tuple[Frame, ...]]:
        if index == len(nodes):
            yield ()
            return
        inherited = (*indices, (owner, index)) if owner else indices
        prefix = f"{path}/{index}" if owner else path
        for node in self.node(nodes[index], prefix, inherited, scopes):
            for tail in self.series(nodes, path, indices, scopes, owner, index + 1):
                yield (node, *tail)

    def node(self, node: Mapping, path: str, indices: tuple = (), scopes: tuple = ()) -> Iterator[Frame]:
        ident = node["id"]
        where = f"{path}/{ident}"
        self.budget.spend(where)
        op, = (key for key in node if key != "id")
        spec = node[op]
        if op in ("device", "rest"):
            kind = spec["op"] if op == "device" else op
            parts = self.parts(spec)
            if len(parts) == len(set(parts)):
                yield Frame(ident, where, _ZERO, _ZERO, parts, kind, spec.get("args", {}),
                            indices=indices, scopes=scopes, span_expr=spec["span"])
            return
        if op == "choose":
            yield from self.choice(spec, ident, where, indices, scopes)
            return
        for children in self.children(op, spec, where, indices, scopes, ident):
            parts = self.parts(spec) if op == "par" else tuple(sorted({part for child in children for part in child.parts}))
            span = spec["span"] if op == "par" else None
            offsets = tuple(branch["at"] for branch in spec["branches"]) if op == "par" else ()
            yield Frame(ident, where, _ZERO, _ZERO, parts, op, children=children,
                        indices=indices, scopes=scopes, span_expr=span, offsets=offsets)

    def parts(self, spec: Mapping) -> tuple[int, ...]:
        return tuple(self.roles[role] for role in spec["voices"])

    def children(self, op: str, spec: object, path: str, indices: tuple,
                 scopes: tuple, ident: str) -> Iterator[tuple[Frame, ...]]:
        if op == "par":
            nodes = tuple(branch["node"] for branch in spec["branches"])
            yield from self.series(nodes, path, indices, scopes)
            return
        if op == "repeat":
            _, count = quantity(spec["count"], self.env, self.kinds, self.bar, path, "count")
            require(0 < count <= self.budget.limits["max_nodes"], path, "repeat must be positive and within max_nodes")
            yield from self.series((spec["node"],) * count, path, indices, scopes, ident)
            return
        yield from self.series(spec, path, indices, scopes)

    def choice(self, spec: Mapping, ident: str, where: str,
               indices: tuple, scopes: tuple) -> Iterator[Frame]:
        options = {item["id"]: item for item in spec["options"]}
        order = tuple(ranked(self.seed, where, "option", [(key, row["weight"]) for key, row in options.items()]))
        for key in order:
            row = options[key]
            for child in self.node(row["node"], f"{where}/{key}", indices, (*scopes, (where, key))):
                yield Frame(ident, where, _ZERO, _ZERO, child.parts, "choose",
                            row["export"], (child,), indices, scopes, output_types=spec["ports"],
                            choice_order=order, selected_option=key)
