"""Assemble the ownership tree and bind its exact placement."""
from fractions import Fraction as F
from typing import Iterator, Mapping

from .schedule import Expansion
from .tree_frame import Frame
from .tree_placement import place
from .tree_values import TreeError, require
from .tree_variant import PHASES

_ZERO = F(0)


def structure(variant: Mapping, expansion: Expansion, address: str,
              excluded: list[dict]) -> Iterator[Frame]:
    rows = [(section["id"], phase) for section in variant["sections"] for phase in section["phases"]]
    for flat in phases(rows, expansion, address):
        children = []
        for index, section in enumerate(variant["sections"]):
            nodes = flat[index * len(PHASES):(index + 1) * len(PHASES)]
            parts = tuple(sorted({part for node in nodes for part in node.parts}))
            children.append(Frame(section["id"], f"{address}/{section['id']}", _ZERO,
                                  _ZERO, parts, "section", children=nodes))
        root = Frame(address, address, _ZERO, _ZERO, tuple(sorted(set(expansion.roles.values()))),
                     "piece", children=tuple(children))
        require(sum(1 for _ in root.walk()) <= expansion.budget.limits["max_nodes"], address,
                "expanded max_nodes exceeded", "solver_limit")
        try:  # lawcheck: L001 A contradictory placement rules out only this expansion.
            yield place(root, variant["constraints"], expansion)
        except TreeError as error:
            if error.kind != "infeasible":
                raise
            excluded.append({"address": error.address, "proof": str(error)})


def phases(rows: list[tuple[str, Mapping]], expansion: Expansion, address: str,
           index: int = 0) -> Iterator[tuple[Frame, ...]]:
    if index == len(rows):
        yield ()
        return
    section, phase = rows[index]
    where = f"{address}/{section}/{phase['id']}"
    for frame in expansion.node(phase["schedule"], where):
        bound = Frame(phase["id"], where, _ZERO, _ZERO, frame.parts, phase["role"], children=(frame,))
        for tail in phases(rows, expansion, address, index + 1):
            yield (bound, *tail)
