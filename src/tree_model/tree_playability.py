"""Adapt physical part and body limits at the planner boundary."""
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping

from common.domain import Scoring
from common.domain_instrument import VoiceCapability
from playability.playability_body_reach import body_can_hold
from playability.playability_hand_reach import ReachBody, reach_bodies

from .tree_demands import Demand
from .tree_values import require


@dataclass(frozen=True)
class Physical:
    parts: Mapping[int, VoiceCapability]
    bodies: tuple[ReachBody, ...]

    def permits(self, sounding: Mapping[int, int]) -> bool:
        return all(self.parts[part].allows(pitch) for part, pitch in sounding.items()) and all(
            body_can_hold(tuple(sounding[part] for part in body.voices if part in sounding), body.reach)
            for body in self.bodies)

    def check_clock(self, demands: tuple[Demand, ...]) -> None:
        for part, capability in self.parts.items():
            if capability.requires_rest and capability.breath_unit is not None:
                check_breath(tuple(row for row in demands if row.part == part), capability.breath_unit)


def physical_for(scoring: Scoring) -> Physical:
    return Physical(scoring.voice_capabilities(), reach_bodies(scoring))


def check_breath(demands: tuple[Demand, ...], limit: Fraction) -> None:
    start = end = Fraction(0)
    for row in sorted(demands, key=lambda item: item.onset):
        if row.onset > end:
            start = row.onset
        end = max(end, row.onset + row.duration)
        require(end - start <= limit, row.owner, "continuous phrase exceeds the breath limit", "infeasible")
