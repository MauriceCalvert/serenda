"""Prove completion on finite onset states, then execute the sealed policy."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import groupby, product
from typing import Mapping

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from .tree_demands import Demand
from .tree_tonality import OCTAVE
from .tree_values import Attack, Budget, require

State = tuple[tuple[int, int, Fraction], ...]
EMPTY: State = ()


@dataclass(frozen=True)
class Edge:
    state: State
    pitches: tuple[int, ...]
    cost: tuple[int, int, int]


@dataclass(frozen=True)
class Certificate:
    groups: tuple[tuple[Demand, ...], ...]
    policy: tuple[dict[State, tuple[Edge, ...]], ...]


def edges(group: tuple[Demand, ...], state: State, reach: Mapping, budget: Budget) -> list[Edge]:
    at = group[0].onset
    previous = {part: (pitch, release) for part, pitch, release in state}
    live = {part: pitch for part, (pitch, release) in previous.items() if release > at}
    parts = tuple(row.part for row in group)
    if live.keys() & set(parts):
        return []
    result = []
    for pitches in product(*(row.pitches for row in group)):
        budget.spend(group[0].owner, state=True)
        if any(row.must_move and pitch == previous.get(row.part, (None, at))[0]
               for row, pitch in zip(group, pitches, strict=True)):
            continue
        updated = dict(previous)
        updated.update({row.part: (pitch, at + row.duration) for row, pitch in zip(group, pitches, strict=True)})
        sounding = live | dict(zip(parts, pitches, strict=True))
        if any(max(values) - min(values) > maximum for members, maximum in reach.items()
               if len(values := [p for part, p in sounding.items() if part in members]) > 1):
            continue
        if any(abs(pitch - previous[part][0]) > leap for part, pitch in zip(parts, pitches, strict=True)
               if part in previous and (leap := reach.get((part,), 12))):
            continue
        crossing_cost = sum(left_pitch <= right_pitch for left, left_pitch in sounding.items()
                            for right, right_pitch in sounding.items() if left < right)
        cost = sum(row.leap_cost * abs(pitch - previous.get(row.part, (pitch, at))[0])
                   for row, pitch in zip(group, pitches, strict=True))
        state_out = tuple((part, pitch, release) for part, (pitch, release) in sorted(updated.items()))
        shape = sum(row.pitches.index(pitch) for row, pitch in zip(group, pitches, strict=True)
                    if row.prefer_shape)
        result.append(Edge(state_out, pitches, (crossing_cost, shape + voicing_cost(group, sounding), cost)))
    return result


def voicing_cost(group: tuple[Demand, ...], sounding: Mapping) -> int:
    if len(sounding) != 2 or not any(row.voiced_chord for row in group):
        return 0
    high, low = max(sounding.values()), min(sounding.values())
    interval = (high - low) % OCTAVE  # lawcheck: L028 Fold the vertical into a semitone class.
    if interval not in PIECE_CONSONANT_SEMITONE_CLASSES:
        return 2
    return int(interval == 0)


def prove(demands: tuple[Demand, ...], budget: Budget, reach: Mapping) -> Certificate | None:
    groups = tuple(tuple(items) for _, items in groupby(
        sorted(demands, key=lambda row: (row.onset, row.part, row.owner)), key=lambda row: row.onset))
    incoming: set[State] = {EMPTY}
    relations = []
    for group in groups:
        layer = {state: edges(group, state, reach, budget) for state in sorted(incoming)}
        incoming = {edge.state for options in layer.values() for edge in options}
        if not incoming:
            return None
        relations.append(layer)
    policy = []
    for layer in reversed(relations):
        best = {}
        for state, options in layer.items():
            viable = [edge for edge in options if edge.state in incoming]
            if viable:
                best[state] = tuple(sorted(viable, key=lambda edge: (edge.cost, edge.pitches)))
        incoming = set(best)
        policy.append(best)
    if EMPTY not in incoming:
        return None
    return Certificate(groups, tuple(reversed(policy)))


def execute(certificate: Certificate, actuators: Mapping) -> tuple[Attack, ...]:
    state = EMPTY
    events = []
    for index, (group, policy) in enumerate(zip(certificate.groups, certificate.policy, strict=True)):
        require(state in policy, group[0].owner, "missing certified transition", "executor_failure")
        edge = policy[state][0]
        for row, pitch in zip(group, edge.pitches, strict=True):
            events.append(Attack(row.onset, row.duration, pitch, row.part, actuators[row.part],
                                 row.owner, f"{row.owner}/{index}/{row.part}"))
        state = edge.state
    return tuple(events)
