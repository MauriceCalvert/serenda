"""Adapt physical part and body limits at the planner boundary."""
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping

from common.domain import Scoring
from common.domain_instrument import VoiceCapability
from playability.playability_body_reach import body_can_hold
from playability.playability_hand_reach import ReachBody, reach_bodies
from playability.playability_part_reach import PartReach, part_reaches

from .tree_demands import Demand
from .tree_values import require


@dataclass(frozen=True)
class Physical:
    parts: Mapping[int, VoiceCapability]
    bodies: tuple[ReachBody, ...]
    hands: tuple[PartReach, ...]

    def permits(self, sounding: Mapping[int, tuple[int, ...]]) -> bool:
        individual = all(len(pitches) <= self.parts[part].max_simultaneous
                         and all(self.parts[part].allows(pitch) for pitch in pitches)
                         for part, pitches in sounding.items())
        return individual and all(hand.hand.can_hold(sounding.get(hand.voice, ()))
                                  for hand in self.hands if len(sounding.get(hand.voice, ())) > 1) and all(
            body_can_hold(tuple(pitch for part in body.voices for pitch in sounding.get(part, ())), body.reach)
            for body in self.bodies)

    def check_clock(self, demands: tuple[Demand, ...]) -> None:
        for part, capability in self.parts.items():
            if capability.requires_rest and capability.breath_unit is not None:
                check_breath(tuple(row for row in demands if row.part == part), capability.breath_unit)


def physical_for(scoring: Scoring) -> Physical:
    return Physical(scoring.voice_capabilities(), reach_bodies(scoring), part_reaches(scoring))


def check_breath(demands: tuple[Demand, ...], limit: Fraction) -> None:
    start = end = Fraction(0)
    for row in sorted(demands, key=lambda item: item.onset):
        if row.onset > end:
            start = row.onset
        end = max(end, row.onset + row.duration)
        require(end - start <= limit, row.owner, "continuous phrase exceeds the breath limit", "infeasible")
