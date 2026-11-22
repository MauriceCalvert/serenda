"""Part and pitch domains shared by the device kernels."""
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Mapping

from .tree_budget import Budget
from .tree_values import require
from .tree_tonality import Key, Slot
from .tree_frame import Frame

@dataclass(frozen=True)
class Demand:
    onset: F
    duration: F
    part: int
    owner: str
    pitches: tuple[int, ...]
    leap_cost: int = 1
    prefer_shape: bool = False
    must_move: bool = False
    voiced_chord: bool = False
    grip_size: int = 1
    tie_anchor: F | None = None
    incoming: tuple[int, ...] = ()
    preferred_motion: tuple[int, ...] = ()


@dataclass(frozen=True)
class BoundDevice:
    ports: Mapping
    attacks: tuple[Demand, ...] = ()
    harmony: tuple[Slot, ...] = ()
    arguments: Mapping = field(default_factory=dict)


@dataclass(frozen=True)
class DeviceContext:
    roles: Mapping
    ranges: Mapping
    continuation: Mapping
    home: Key
    seed: int
    budget: Budget

    def band(self, part: int, bounds: tuple[int, int] | None = None) -> tuple[int, int]:
        lo, hi = self.ranges[part]
        if bounds is None:
            return lo, hi
        require(len(bounds) == 2 and all(type(pitch) is int for pitch in bounds)
                and 0 <= bounds[0] <= bounds[1] <= 127, "register", "invalid MIDI range")
        return max(lo, bounds[0]), min(hi, bounds[1])

    def parts(self, frame: Frame, roles: tuple[str, ...]) -> tuple[int, ...]:
        require(all(role in self.roles for role in roles), frame.address, "unknown operator role")
        parts = tuple(self.roles[role] for role in roles)
        require(set(parts) == set(frame.parts) and len(parts) == len(frame.parts), frame.address,
                "operator roles must match the device's declared voices")
        return parts
