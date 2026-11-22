"""Exercise the scaled return and continuation in section 8 of the design."""
from fractions import Fraction as F

from .kernels import Kernels
from .material import Cell, Motif
from .tree_demands import Demand
from .tree_frame import Frame
from .tree_temporal import temporal
from .tree_tonality import Key, Slot
from .tree_budget import Budget
from .viability import execute, prove


def check_return_and_hold_bind_the_worked_trace() -> None:
    book = Budget({"max_steps": 2048, "max_states": 12000, "max_denominator": 256})
    home = Key(0, "major")
    roles = {"lead": 0, "bass": 1}
    ranges = {0: (60, 72), 1: (48, 48)}
    winners = []
    for span in (F(1), F(1, 2)):
        for last_degree in (4, 3):
            root, hold, rest, entry = fixture(span)
            edge = {"continue": tuple({"node": node.id, "index": ()} for node in (hold, rest))}
            continuations = temporal((edge,), root, tuple(root.walk()))
            kernel = Kernels(roles, ranges, continuations, home, 0, book)
            harmony = (Slot(F(0), root.end, home, "I"),)
            cell = span / 4
            motif = Motif(tuple(Cell(index * cell, cell, degree)
                                for index, degree in enumerate((0, 1, 2, last_degree))))
            opening = tuple(Demand(item.onset, item.duration, 0, "opening", (home.pitch(item.degree + 36),))
                            for item in motif.cells)
            held, = kernel.bind(hold, {"role": "bass", "harmony": harmony,
                                       "anchor": {"kind": "diatonic", "degree": 1, "register": (48, 48)}})
            for return_ in kernel.bind(entry, {"source": motif, "transform": ({"scale_time": "1/2"},),
                                               "harmony": harmony, "role": "lead",
                                               "anchor": {"kind": "diatonic", "degree": 5, "register": (67, 72)}}):
                proof = prove((*opening, *held.attacks, *return_.attacks), book, {})
                assert proof is not None
                winners.append((span, last_degree, execute(proof, {0: "right", 1: "left"})))
    assert [(span, degree) for span, degree, _ in winners] == [(F(1, 2), 3)]
    events = winners[0][2]
    retained = [row for row in events if row.owner == "hold"]
    assert len(retained) == 1 and retained[0].onset == F(1, 2) and retained[0].duration == F(3, 4)
    assert retained[0].tie_anchor == F(1)
    returns = [row for row in events if row.owner == "return"]
    assert [(row.onset, row.duration, row.pitch) for row in returns] == [
        (F(1), F(1, 16), 67), (F(17, 16), F(1, 16), 69),
        (F(9, 8), F(1, 16), 71), (F(19, 16), F(1, 16), 72)]


def fixture(span: F) -> tuple[Frame, Frame, Frame, Frame]:
    handoff = span + F(1, 2)
    end = handoff + F(1, 4)
    hold = Frame("hold", "hold", span, handoff, (1,), "hold")
    rest = Frame("rest", "rest", handoff, end, (1,), "rest")
    entry = Frame("return", "return", handoff, end, (0,), "state")
    root = Frame("fixture", "fixture", F(0), end, (0, 1), "piece", children=(hold, rest, entry))
    return root, hold, rest, entry
