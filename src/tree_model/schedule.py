"""Expand seeded schedules into addressed intervals."""
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Iterator, Mapping

from .loader import mapping
from .tree_values import Budget, ranked, require
from .quantities import quantity
from .tree_frame import Frame, resolve

@dataclass(frozen=True)
class Expansion:
    seed: int
    env: Mapping
    roles: Mapping
    bar: F
    budget: Budget
    kinds: Mapping

    def time(self, expr: object, where: str, at: F, indices: tuple, scopes: tuple,
             prior: tuple[Frame, ...]) -> F:
        if isinstance(expr, Mapping) and "bars" in expr:
            require(at % self.bar == 0, where, "bars needs a barline", "infeasible")
        origin = Frame("", where, at, at, (), "", indices=indices, scopes=scopes)

        def time_ref(ref: Mapping) -> F:
            mapping(ref, "node port index", where)
            target = resolve(prior, origin, {"node": ref["node"], "index": ref["index"]})
            ports = {"start": target.start, "end": target.end, "span": target.end - target.start}
            require(ref["port"] in ports, where, "placement needs a timing port")
            return ports[ref["port"]]

        _, result = quantity(expr, self.env, self.kinds, self.bar, where, "time", time_ref)
        return self.budget.time(result, where)

    def series(self, nodes: tuple, start: F, path: str, indices: tuple,
               scopes: tuple, owner: str = "", index: int = 0, prior: tuple[Frame, ...] = ()) -> Iterator[tuple[Frame, ...]]:
        if index == len(nodes):
            yield ()
            return
        inherited = (*indices, (owner, index)) if owner else indices
        prefix = f"{path}/{index}" if owner else path
        for child in self.node(nodes[index], start, prefix, inherited, scopes, prior):
            for tail in self.series(nodes, child.end, path, indices, scopes, owner, index + 1, (*prior, *child.walk())):
                yield (child, *tail)

    def parallel(self, branches: tuple, start: F, where: str, indices: tuple,
                 scopes: tuple, prior: tuple[Frame, ...]) -> Iterator[tuple[Frame, ...]]:
        if not branches:
            yield ()
            return
        branch, *tail = branches
        offset = self.time(branch["at"], where, start, indices, scopes, prior)
        require(offset >= 0, where, "negative parallel offset")
        for child in self.node(branch["node"], start + offset, where, indices, scopes, prior):
            for rest in self.parallel(tuple(tail), start, where, indices, scopes, (*prior, *child.walk())):
                yield (child, *rest)

    def node(self, node: Mapping, start: F, path: str, indices: tuple = (),
             scopes: tuple = (), prior: tuple[Frame, ...] = ()) -> Iterator[Frame]:
        ident = node["id"]
        where = f"{path}/{ident}"
        self.budget.spend(where)
        op, = (key for key in node if key != "id")
        spec = node[op]
        parts = tuple(self.roles[role] for role in spec["voices"]) if op in ("par", "rest", "device") else ()
        end = start + self.time(spec["span"], where, start, indices, scopes, prior) if op in ("par", "rest", "device") else start
        if op in ("device", "rest"):
            kind = spec["op"] if op == "device" else op
            if end > start and len(parts) == len(set(parts)):
                yield Frame(ident, where, start, end, parts, kind, spec.get("args", {}),
                            indices=indices, scopes=scopes)
            return
        if op == "choose":
            yield from self.choice(spec, ident, where, start, indices, scopes, prior)
            return
        if op == "par":
            groups = self.parallel(spec["branches"], start, where, indices, scopes, prior)
        elif op == "repeat":
            _, count = quantity(spec["count"], self.env, self.kinds, self.bar, where, "count")
            require(0 < count <= self.budget.limits["max_nodes"], where, "repeat must be positive and within max_nodes")
            groups = self.series((spec["node"],) * count, start, where, indices, scopes, ident, prior=prior)
        else:
            groups = self.series(spec, start, where, indices, scopes, prior=prior)
        for children in groups:
            if op == "par" and (end <= start or any(child.end > end for child in children)):
                continue
            bound_end = end if op == "par" else children[-1].end
            owned = parts if op == "par" else tuple(sorted({part for child in children for part in child.parts}))
            yield Frame(ident, where, start, bound_end, owned, op, children=children, indices=indices, scopes=scopes)

    def choice(self, spec: Mapping, ident: str, where: str, start: F, indices: tuple,
               scopes: tuple, prior: tuple[Frame, ...]) -> Iterator[Frame]:
        options = {item["id"]: item for item in spec["options"]}
        for key in ranked(self.seed, where, "option", [(key, row["weight"]) for key, row in options.items()]):
            row = options[key]
            for child in self.node(row["node"], start, f"{where}/{key}", indices, (*scopes, (where, key)), prior):
                yield Frame(ident, where, start, child.end, child.parts, "choose",
                            row["export"], (child,), indices, scopes)
