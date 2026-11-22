"""Prove completion on finite onset states, then execute the sealed policy."""
from dataclasses import dataclass
from itertools import groupby, product
from typing import Mapping

from .tree_boundary import State, closes, pending_seconds, sounding_clusters, voicing_cost
from .tree_demands import Demand
from .tree_playability import Physical
from .tree_grips import voicings
from .tree_budget import Budget
from .tree_values import Attack, require
from .tree_emission import emitted
from .tree_trajectory import admits_motion, contour_cost

EMPTY = State()


@dataclass(frozen=True)
class Edge:
    state: State
    pitches: tuple[int, ...]
    cost: tuple[int, int, int]
    grips: tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class Certificate:
    groups: tuple[tuple[Demand, ...], ...]
    policy: tuple[dict[State, tuple[Edge, ...]], ...]


def edges(group: tuple[Demand, ...], state: State, reach: Mapping, budget: Budget,
          physical: Physical | None = None) -> list[Edge]:
    at = group[0].onset
    previous = {part: (pitch, release) for part, pitch, release in state.pitches}
    live = {part: pitch for part, (pitch, release) in previous.items() if release > at}
    parts = tuple(row.part for row in group)
    if live.keys() & set(parts):
        return []
    result = []
    for chords in product(*(voicings(row) for row in group)):
        pitches = tuple(chord[0] for chord in chords)
        budget.spend(group[0].owner, state=True)
        if any(not approaches(row, pitch, previous.get(row.part, (None, at))[0])
               for row, pitch in zip(group, pitches, strict=True)):
            continue
        updated = dict(previous)
        updated.update({row.part: (pitch, at + row.duration) for row, pitch in zip(group, pitches, strict=True)})
        sounding = live | dict(zip(parts, pitches, strict=True))
        clusters, members = sounding_clusters(state, group, chords, live)
        pending = pending_seconds(state, group, dict(zip(parts, chords, strict=True)))
        if pending is None or physical is not None and not physical.permits(clusters):
            continue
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
        state_out = State(tuple((part, pitch, release) for part, (pitch, release) in sorted(updated.items())), pending, members)
        shape = sum(row.pitches.index(pitch) for row, pitch in zip(group, pitches, strict=True)
                    if row.prefer_shape)
        result.append(Edge(state_out, pitches, (crossing_cost, shape + contour_cost(group, pitches, previous) + voicing_cost(group, sounding), cost), tuple(chord[1:] for chord in chords)))
    return result


def prove(demands: tuple[Demand, ...], budget: Budget, reach: Mapping,
          physical: Physical | None = None) -> Certificate | None:
    groups = tuple(tuple(items) for _, items in groupby(
        sorted(demands, key=lambda row: (row.onset, row.part, row.owner)), key=lambda row: row.onset))
    if not groups:
        return None
    if physical is not None:
        physical.check_clock(demands)
    incoming: set[State] = {EMPTY}
    relations = []
    for group in groups:
        layer = {state: edges(group, state, reach, budget, physical) for state in sorted(incoming)}
        incoming = {edge.state for options in layer.values() for edge in options}
        if not incoming:
            return None
        relations.append(layer)
    incoming = {state for state in incoming if closes(state, groups[-1][0].onset)}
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
        events.extend(emitted(group, edge.pitches, edge.grips, index, actuators))
        state = edge.state
    return tuple(events)


def approaches(row: Demand, pitch: int, previous: int | None) -> bool:
    if previous is None:
        return True
    return (not row.must_move or pitch != previous) and (
        not row.incoming or admits_motion(row.incoming, pitch - previous))
