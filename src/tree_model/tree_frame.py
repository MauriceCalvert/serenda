"""Bound schedule frames, lane coverage, and lexical occurrence resolution."""
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Iterator, Mapping

from .loader import mapping
from .tree_values import require
from .tree_schedule_schema import PORTS

@dataclass(frozen=True)
class Frame:
    id: str
    address: str
    start: F
    end: F
    parts: tuple[int, ...]
    op: str
    args: Mapping = field(default_factory=dict)
    children: tuple["Frame", ...] = ()
    indices: tuple[tuple[str, int], ...] = ()
    scopes: tuple[tuple[str, str], ...] = ()
    span_expr: object = None
    offsets: tuple = ()
    output_types: Mapping = field(default_factory=dict)
    choice_order: tuple[str, ...] = ()
    selected_option: str | None = None

    def walk(self) -> Iterator["Frame"]:
        yield self
        for child in self.children:
            yield from child.walk()

def coverage(start: F, end: F, intervals: list[tuple[F, F]]) -> bool:
    cursor = start
    for left, right in sorted(intervals):
        if left != cursor or right <= left:
            return False
        cursor = right
    return cursor == end


def ledger(root: Frame, parts: set[int]) -> tuple[Frame, ...]:
    frames = tuple(root.walk())
    for parent in frames:
        if parent.op not in ("piece", "par"):
            continue
        leaves = [node for node in parent.walk() if node.op in PORTS]
        require({part for node in leaves for part in node.parts} <= set(parent.parts),
                parent.address, "parallel branch writes undeclared part", "infeasible")
        for part in parts if parent.op == "piece" else parent.parts:
            intervals = [(node.start, node.end) for node in leaves if part in node.parts]
            require(coverage(parent.start, parent.end, intervals), parent.address,
                    f"part {part} has overlapping writers or missing explicit silence", "infeasible")
    return frames


def resolve(frames: tuple[Frame, ...], origin: Frame, ref: Mapping) -> Frame:
    mapping(ref, "node index", origin.address)
    requested = ref["index"]
    inherited = dict(origin.indices)
    matches = [node for node in frames if node.id == ref["node"]
               and all(ancestor not in inherited or inherited[ancestor] == index for ancestor, index in node.indices)
               and (dict(node.scopes).items() <= dict(origin.scopes).items()
                    or any(path == origin.address for path, _ in node.scopes))]
    for dimension, index in enumerate(requested):
        candidates = [(node, tuple(i for ancestor, i in node.indices if ancestor not in inherited)) for node in matches]
        values = [key[dimension] for _, key in candidates if dimension < len(key)]
        chosen = max(values, default=-1) if index == "last" else index
        matches = [node for node, key in candidates if dimension < len(key) and key[dimension] == chosen]
    matches = [node for node in matches if sum(ancestor not in inherited for ancestor, _ in node.indices) == len(requested)]
    require(len(matches) == 1, origin.address, f"inactive, out-of-scope or ambiguous reference {dict(ref)}", "infeasible")
    return matches[0]
