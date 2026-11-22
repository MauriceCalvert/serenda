"""Compile figures, material statements, and held-note ownership."""
from fractions import Fraction as F
from itertools import product
from typing import Iterator, Mapping

from .material import make_motifs, anchor_pitches, statement
from .tree_values import require
from .tree_tonality import Slot, covering
from .tree_demands import BoundDevice, Demand, DeviceContext
from .tree_frame import Frame
from .tree_transforms import transform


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
        for choices in product(*groups):
            self.budget.spend(frame.address, state=True)
            rows = tuple(Demand(at, length, part, frame.address, pitches, prefer_shape=projection == "chord_tones")
                         for choice in choices for at, length, pitches in choice)
            yield BoundDevice({"material": motif, "statement": rows}, rows)
