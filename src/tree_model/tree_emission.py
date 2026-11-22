"""Mint stable attack IDs for line attacks, grips and continued notes."""
from typing import Mapping

from .tree_demands import Demand
from .tree_values import Attack


def attack_id(row: Demand, step: int, member: int = 0) -> str:
    base = f"{row.owner}/{step}/{row.part}"
    return f"{base}/grip/{member}" if member else base


def emitted(group: tuple[Demand, ...], leads: tuple[int, ...], grips: tuple[tuple[int, ...], ...],
            index: int, actuators: Mapping) -> tuple[Attack, ...]:
    events = []
    for row, lead, members in zip(group, leads, grips, strict=True):
        events.extend(Attack(row.onset, row.duration, pitch, row.part, actuators[row.part],
                             row.owner, attack_id(row, index, member), bool(member), row.tie_anchor)
                      for member, pitch in enumerate((lead, *members)))
    return tuple(sorted(events, key=lambda attack: (attack.part, attack.pitch, attack.duration, attack.identity)))
