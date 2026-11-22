"""Dispatch symbolic devices and compile chordal and cadential obligations."""
from typing import Iterator, Mapping
from itertools import product

from .tree_values import require
from .tree_trajectory import trajectory
from .tree_chordal_attacks import articulated
from .tree_cadential_lines import cadential_lines
from .tree_tonality import chordal, covering
from .tree_demands import BoundDevice, Demand
from .tree_frame import Frame
from .tree_line_kernel import LineKernel
from .tree_tonal_paths import cadence_options, cadence_paths, walk


class Kernels(LineKernel):
    def bind(self, frame: Frame, args: Mapping) -> Iterator[BoundDevice]:
        self.budget.spend(frame.address)
        registry = {"walk": self.harmony, "cadence": self.close, "chordal": self.chords,
                    "state": self.line, "make_figure": self.line, "carry_figure": self.line,
                    "hold": self.line, "trajectory": self.trajectory}
        operator = registry.get(frame.op)
        if operator is None:
            yield BoundDevice(args)
            return
        yield from operator(frame, args)

    def harmony(self, frame: Frame, args: Mapping) -> Iterator[BoundDevice]:
        require(not frame.parts, frame.address, "walk cannot write parts")
        for slots in walk(frame, args, self.home, self.seed, self.budget):
            yield BoundDevice({"harmony": slots}, harmony=slots)

    def chords(self, frame: Frame, args: Mapping) -> Iterator[BoundDevice]:
        parts = self.parts(frame, args["roles"])
        rule = args["rule"]
        require(rule["kind"] == "role_rules", frame.address, "chordal needs role_rules")
        slots = covering(args["harmony"], frame.start, frame.end)
        if not slots:
            return
        if "strikes" in rule["relations"]:
            choices = (articulated(self, frame, slot, args["roles"], parts, rule) for slot in slots)
            for group in product(*choices):
                rows = tuple(attack for cell in group for attack in cell)
                yield BoundDevice({"support": slots, "attacks": rows}, rows)
            return
        rows = []
        for slot in slots:
            at, end = max(slot.start, frame.start), min(slot.end, frame.end)
            for role, part in zip(args["roles"], parts, strict=True):
                band = self.band(part, rule["registers"][role])
                is_root = role == "bass" and rule["relations"]["bass_degree"] == "chord_root"
                rows.append(Demand(at, end - at, part, frame.address, chordal(slot, band, root=is_root),
                                   rule["weights"].get("leap_semitones", 0)))
        yield BoundDevice({"support": slots, "attacks": tuple(rows)}, tuple(rows))

    def close(self, frame: Frame, args: Mapping) -> Iterator[BoundDevice]:
        rules = args["rules"]
        parts = self.parts(frame, args["roles"])
        arrival = rules["arrival"]
        motions = {motion["role"]: motion for label, motion in arrival.items() if label != "chord"}
        for slots, tail in cadence_paths(frame, args, self.home, self.seed, self.budget):
            close = {"kind": rules["kind_name"], "arrival": slots[-1].start, "release": slots[-1].start + tail}
            if "approach" in rules:
                for line in cadential_lines(self, frame, args["roles"], slots, tail, rules, motions):
                    yield BoundDevice({"close": close}, line, slots)
                continue
            rows = []
            for index, slot in enumerate(slots):
                for role, part in zip(args["roles"], parts, strict=True):
                    band = self.band(part)
                    length = tail if index == len(slots) - 1 else slot.end - slot.start
                    domain = chordal(slot, band, root=role == "bass")
                    if role in motions and index >= len(slots) - 2:
                        domain = cadence_options(slot, motions[role], "to" if index == len(slots) - 1 else "from", band)
                    rows.append(Demand(slot.start, length, part, frame.address, domain))
            yield BoundDevice({"close": close}, tuple(rows), slots)


    def trajectory(self, frame: Frame, args: Mapping) -> Iterator[BoundDevice]:
        yield from trajectory(self, frame, args)
