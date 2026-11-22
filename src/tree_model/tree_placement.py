"""Bind all start and end ports together, then verify placement bounds."""
from dataclasses import replace
from fractions import Fraction as F
from typing import Iterator

from .tree_dependency import references
from .schedule import Expansion
from .tree_frame import Frame, resolve
from .tree_linear_time import Linear, solve
from .tree_time_expression import Clock, TIME_PORTS, uses_bars
from .tree_values import require

_ZERO = F(0)


def place(root: Frame, predicates: tuple, expansion: Expansion) -> Frame:
    frames = tuple(root.walk())
    names = tuple(f"{frame.address}:{port}" for frame in frames for port in ("start", "end"))
    indices = {frame.address: (2 * index, 2 * index + 1) for index, frame in enumerate(frames)}
    clock = Clock(frames, indices, expansion)
    equations = [(root.address, clock.edge(root, "start"))]
    for frame in frames:
        equations.extend((frame.address, value) for value in frame_equations(frame, clock))
    equations.extend((root.address, value) for value in predicate_equations(root, predicates, clock))
    values = solve(equations, names, expansion.budget)
    return seal(root, indices, values, expansion.bar)


def frame_equations(frame: Frame, clock: Clock) -> Iterator[Linear]:
    if frame.span_expr is not None:
        yield clock.edge(frame, "span") - clock.expr(frame.span_expr, frame)
    if frame.op == "par":
        for child, offset in zip(frame.children, frame.offsets, strict=True):
            yield clock.edge(child, "start") - clock.edge(frame, "start") - clock.expr(offset, frame)
        return
    if not frame.children:
        return
    previous, port = frame, "start"
    for child in frame.children:
        yield clock.edge(child, "start") - clock.edge(previous, port)
        previous, port = child, "end"
    yield clock.edge(frame, "end") - clock.edge(previous, port)


def predicate_equations(root: Frame, predicates: tuple, clock: Clock) -> Iterator[Linear]:
    for entry in predicates:
        op, pair = next(iter(entry.items()))
        if op == "same_anchor":
            first, second = (resolve(clock.frames, root, target) for target in pair)
            yield clock.edge(first, "start") - clock.edge(second, "start")
        if op == "eq" and any(ref["port"] in TIME_PORTS for ref in references(pair)):
            yield clock.expr(pair[0], root) - clock.expr(pair[1], root)


def seal(frame: Frame, indices: dict, values: dict, bar: F) -> Frame:
    start_idx, end_idx = indices[frame.address]
    start, end = values[start_idx], values[end_idx]
    require(_ZERO <= start < end, frame.address, "placement needs a positive span", "infeasible")
    if uses_bars(frame.span_expr) or any(uses_bars(offset) for offset in frame.offsets):
        require(start % bar == 0, frame.address, "bars needs a barline", "infeasible")
    children = tuple(seal(child, indices, values, bar) for child in frame.children)
    require(all(start <= child.start < child.end <= end for child in children), frame.address,
            "child exceeds its parent interval", "infeasible")
    return replace(frame, start=start, end=end, children=children)
