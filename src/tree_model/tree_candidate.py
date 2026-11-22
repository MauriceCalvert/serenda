"""Compile one tree and prove a legal execution suffix."""
from fractions import Fraction as F
from typing import Iterator, Mapping

from .binding import ReferenceResolver, musical
from .tree_dependency import referenced
from .kernels import Kernels
from .loader import ResourceStore
from .schedule import Expansion
from .tree_frame import Frame, coverage, ledger
from .tree_temporal import temporal
from .tree_encoding import encode
from .tree_tonality import key_of
from .tree_values import TreeRequest, exact, require
from .viability import prove
from .tree_playability import Physical

def bind_candidate(request: TreeRequest, variant: Mapping, resources: ResourceStore, root: Frame,
                   expansion: Expansion, ranges: Mapping, reach: Mapping, physical: Physical | None) -> Iterator[tuple]:
    frames = ledger(root, set(ranges))
    resolver = ReferenceResolver(frames, expansion.env, expansion.bar, resources, expansion.kinds)
    order = resolver.ordered()
    continuation = temporal(variant["constraints"], root, frames)
    kernels = Kernels(expansion.roles, ranges, continuation, key_of(request.home), request.seed, expansion.budget)
    for bound in musical(order, resolver, kernels):
        expansion.budget.spend(root.address, state=True)
        if not scalar_checks(variant["constraints"], resolver, root, bound):
            continue
        harmony = tuple(sorted((slot for device in bound.values() for slot in device.harmony),
                               key=lambda slot: slot.start))
        if not coverage(root.start, root.end, [(slot.start, slot.end) for slot in harmony]):
            continue
        demands = tuple(row for device in bound.values() for row in device.attacks)
        for row in demands:
            expansion.budget.time(row.onset, row.owner)
            expansion.budget.time(row.duration, row.owner)
        certificate = prove(demands, expansion.budget, reach, physical)
        if certificate is not None:
            yield harmony, bound, certificate, continuation, reference_trace(order, resolver)


def scalar_checks(constraints: tuple, resolver: ReferenceResolver, root: Frame, bound: Mapping) -> bool:
    predicates = []
    for predicate in constraints:
        op, args = next(iter(predicate.items()))
        if op in ("eq", "le"):
            a, b = (resolver.read(value, root, bound) for value in args)
            if isinstance(a, F) and isinstance(b, (str, int)):
                b = exact(b)
            if isinstance(b, F) and isinstance(a, (str, int)):
                a = exact(a)
            require(type(a) is type(b), root.address, f"{op} operand types differ")
            predicates.append(a == b if op == "eq" else a <= b)
    return all(predicates)


def reference_trace(order: tuple[Frame, ...], resolver: ReferenceResolver) -> tuple[dict, ...]:
    return tuple({"consumer": node.address, "producer": resolver.target(node, ref).address, "port": ref["port"],
                  "argument": "/".join(path), "transform": encode(node.args.get("transform", node.args.get("projection")))}
                 for node in order for path, ref in referenced(node.args))
