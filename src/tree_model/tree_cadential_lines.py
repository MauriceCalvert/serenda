"""Fit directed lines inside a cadence while preserving the declared arrival."""
from dataclasses import replace
from fractions import Fraction
from itertools import product
from typing import Iterator, Mapping

from .tree_demands import Demand, DeviceContext
from .tree_frame import Frame
from .tree_tonal_paths import cadence_options
from .tree_tonality import Slot
from .tree_trajectory import MOTIONS, trajectory
from .tree_values import require


def cadential_lines(context: DeviceContext, frame: Frame, roles: tuple[str, ...],
                    slots: tuple[Slot, ...], tail: Fraction, rules: Mapping,
                    motions: Mapping) -> Iterator[tuple[Demand, ...]]:
    profiles = rules["approach"]
    require(set(profiles) == set(roles) == set(motions), frame.address,
            "cadence approach must name all cadence roles and their arrival motions")
    choices = (line_choices(context, frame, role, slots, tail, profiles[role], motions[role])
               for role in roles)
    for lines in product(*choices):
        yield tuple(row for line in lines for row in line)


def line_choices(context: DeviceContext, frame: Frame, role: str, slots: tuple[Slot, ...],
                 tail: Fraction, profile: Mapping, motion: Mapping) -> Iterator[tuple[Demand, ...]]:
    part = context.roles[role]
    landing = slots[-1]
    prefix = replace(frame, end=landing.start, parts=(part,))
    rules = {"kind": "trajectory_rules", "register": profile["register"],
             "profiles": {"approach": profile["events"]}}
    args = {"role": role, "rules": rules, "profile": "approach", "harmony": slots}
    band = context.band(part, profile["register"])
    before = cadence_options(slots[-2], motion, "from", band)
    after = cadence_options(landing, motion, "to", band)
    for bound in trajectory(context, prefix, args):
        final = bound.attacks[-1]
        require(final.onset >= slots[-2].start, frame.address, "cadence approach misses its dominant slot")
        candidates = tuple(pitch for pitch in final.pitches if pitch in before)
        if not candidates or not after:
            continue
        yield (*bound.attacks[:-1], replace(final, pitches=candidates),
               Demand(landing.start, tail, part, frame.address, after,
                      incoming=MOTIONS[profile["arrival_motion"]]))
