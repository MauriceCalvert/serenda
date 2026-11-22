"""Compile figures, material statements, and held-note ownership."""
from fractions import Fraction as F
from itertools import product
from typing import Iterator, Mapping

from .material import Motif, make_motifs, anchor_pitches, statement
from .tree_values import require
from .tree_tonality import Slot, covering
from .tree_demands import BoundDevice, Demand, DeviceContext
from .tree_frame import Frame
from .tree_transforms import transform
from .tree_trajectory import MOTIONS


class LineKernel(DeviceContext):
    def line(self, frame: Frame, args: Mapping) -> Iterator[BoundDevice]:
        part, = self.parts(frame, (args["role"],))
        harmony = args["harmony"]
        op = frame.op
        end = self.continuation.get(frame.address, frame.end)
        active = covering(harmony, frame.start, end)
        if not active:
            return
        if op == "hold":
            anchor = args["anchor"]
            band = self.band(part, anchor["register"])
            options = tuple(p for _, p in anchor_pitches(anchor, active[0], band, 0)
                            if all(p % 12 in slot.chord() for slot in active))  # lawcheck: L028 Pitch-class fold.
            tie = frame.end if frame.end < end else None
            demand = Demand(frame.start, end - frame.start, part, frame.address, options, tie_anchor=tie)
            yield BoundDevice({"held": demand}, (demand,))
            return
        if op == "make_figure":
            require(args["style"] in ("literal", "harmonic"), frame.address, "unknown figure style")
            band = self.band(part, args["register"])
            for degree, motif in make_motifs(args["rules"], frame.end - frame.start, self.seed, frame.address, self.budget):
                anchor = {"kind": "diatonic", "degree": degree, "register": band}
                for rows in statement(motif, frame.start, active, band, anchor, "literal"):
                    attacks = tuple(Demand(at, length, part, frame.address, pitches) for at, length, pitches in rows)
                    yield BoundDevice({"material": motif, "statement": attacks}, attacks)
            return
        yield from self.statement(frame, args, part, harmony, active)

    def statement(self, frame: Frame, args: Mapping, part: int, harmony: tuple[Slot, ...],
                  active: tuple[Slot, ...]) -> Iterator[BoundDevice]:
        carry = frame.op == "carry_figure"
        anchor = args["anchor"]
        band = self.band(part, anchor["register"])
        motif, projection = transform(args["source"], args["projection" if carry else "transform"],
                                      frame.address, carry=carry)
        starts = []
        intervals = [(max(slot.start, frame.start), min(slot.end, frame.end)) for slot in active]
        if not carry:
            intervals = [(frame.start, frame.end)]
        for left, right in intervals:
            count, remainder = divmod(right - left, motif.span)
            if remainder or (not carry and count != 1):
                return
            require(len(starts) + count <= self.budget.limits["max_steps"], frame.address,
                    "too many cells", "solver_limit")
            starts.extend(left + index * motif.span for index in range(count))
        groups = [tuple(statement(motif, start, harmony, band, anchor, projection)) for start in starts]
        if projection == "directed":
            groups = [merge_anchors(group) for group in groups]
        for choices in product(*groups):
            self.budget.spend(frame.address, state=True)
            rows = projected_rows(choices, motif, part, frame.address, projection)
            yield BoundDevice({"material": motif, "statement": rows}, rows)


def projected_rows(choices: tuple, motif: Motif, part: int, owner: str, projection: str) -> tuple[Demand, ...]:
    directed = projection == "directed"
    return tuple(Demand(at, length, part, owner, pitches, prefer_shape=projection != "literal",
                        must_move=directed, incoming=projected_interval(motif, position) if directed else (),
                        preferred_motion=contour_motion(motif, position) if directed else ())
                 for choice in choices for position, (at, length, pitches) in enumerate(choice))


def contour_motion(motif: Motif, index: int) -> tuple[int, ...]:
    if index == 0:
        return ()
    delta = motif.cells[index].degree - motif.cells[index - 1].degree
    if abs(delta) > 1:
        return (3, 7) if delta > 0 else (-7, -3)
    motion = "step_up" if delta > 0 else "step_down" if delta < 0 else "step"
    return MOTIONS[motion]

def projected_interval(motif: Motif, index: int) -> tuple[int, ...]:
    if index == 0:
        return ()
    delta = motif.cells[index].degree - motif.cells[index - 1].degree
    return MOTIONS["move"] if abs(delta) > 1 else MOTIONS["step"]


def merge_anchors(group: tuple) -> tuple:
    """Direction is enforced by onset relations, so register choices can share one domain."""
    if not group:
        return ()
    merged = []
    for rows in zip(*group, strict=True):
        at, length, _ = rows[0]
        ranked_pitches = tuple(dict.fromkeys(pitch for _, _, candidates in rows for pitch in candidates))
        merged.append((at, length, ranked_pitches))
    return (tuple(merged),)
