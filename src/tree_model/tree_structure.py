"""Assemble the piece, section, and phase ownership tree."""
from fractions import Fraction as F
from typing import Iterator, Mapping

from .tree_values import require
from .schedule import Expansion
from .tree_frame import Frame
from .tree_variant import PHASES

def structure(variant: Mapping, expansion: Expansion, address: str) -> Iterator[Frame]:
    rows = [(section["id"], phase) for section in variant["sections"] for phase in section["phases"]]

    def phases(index: int, start: F, prior: tuple[Frame, ...] = ()) -> Iterator[tuple[Frame, ...]]:
        if index == len(rows):
            yield ()
            return
        section, phase = rows[index]
        where = f"{address}/{section}/{phase['id']}"
        for frame in expansion.node(phase["schedule"], start, where, prior=prior):
            bound = Frame(phase["id"], where, start, frame.end, frame.parts, phase["role"], children=(frame,))
            for tail in phases(index + 1, frame.end, (*prior, *bound.walk())):
                yield (bound, *tail)

    for flat in phases(0, F(0)):
        children = []
        for index, section in enumerate(variant["sections"]):
            nodes = flat[index * len(PHASES):(index + 1) * len(PHASES)]
            parts = tuple(sorted({part for node in nodes for part in node.parts}))
            children.append(Frame(section["id"], f"{address}/{section['id']}", nodes[0].start,
                                  nodes[-1].end, parts, "section", children=nodes))
        root = Frame(address, address, F(0), children[-1].end, tuple(sorted(set(expansion.roles.values()))),
                     "piece", children=tuple(children))
        require(sum(1 for _ in root.walk()) <= expansion.budget.limits["max_nodes"], address,
                "expanded max_nodes exceeded", "solver_limit")
        yield root
