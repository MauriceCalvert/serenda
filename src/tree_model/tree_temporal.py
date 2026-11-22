"""Bind temporal predicates and explicit continuations."""
from fractions import Fraction as F

from .tree_values import require
from .tree_frame import Frame, resolve

def temporal(constraints: tuple, root: Frame, frames: tuple[Frame, ...]) -> dict[str, F]:
    continuation = {}
    destinations = set()
    for entry in constraints:
        require(len(entry) == 1, root.address, "predicate needs exactly one operator")
        op, args = next(iter(entry.items()))
        require(len(args) == 2, root.address, f"{op} requires two operands")
        if op in ("eq", "le"):
            continue
        require(op in ("before", "overlaps", "same_anchor", "continue"), root.address, f"unknown predicate {op}")
        a, b = (resolve(frames, root, ref) for ref in args)
        relation = {"before": a.end <= b.start, "overlaps": max(a.start, b.start) < min(a.end, b.end),
                    "same_anchor": a.start == b.start,
                    "continue": a.op == "hold" and b.op == "rest" and a.end == b.start and
                    a.parts == b.parts and len(a.parts) == 1 and a.address not in continuation
                    and b.address not in destinations}
        require(relation[op], root.address, f"{op} failed for {a.address} and {b.address}", "infeasible")
        if op == "continue":
            continuation[a.address] = b.end
            destinations.add(b.address)
    return continuation
