"""Jointly seat arc targets for neighbouring parts on one body."""

from common.domain import Scoring

Window = tuple[int, int]


def _chain_targets(chain: list[int], targets: dict[int, Window], scoring: Scoring,
                   separation: int) -> dict[int, Window]:
    states: dict[int, tuple[int, tuple[int, ...]]] = {}
    for voice in chain:
        instrument = scoring.assignments[voice]
        lo, hi = targets[voice]
        width = hi - lo
        next_states: dict[int, tuple[int, tuple[int, ...]]] = {}
        for start in range(instrument.planning_low(), instrument.planning_high() - width + 1):
            cost = (start - lo) ** 2
            if not states:
                next_states[start] = (cost, (start,))
                continue
            preceding = ((old_cost + cost, (*path, start)) for upper, (old_cost, path) in states.items()
                         if upper - start >= separation)
            chosen = min(preceding, default=None)
            if chosen is not None:
                next_states[start] = chosen
        assert next_states, f"Parts {chain} cannot separate their arc registers within their planning bands."
        states = next_states
    _, starts = min(states.values())
    return {voice: (start, start + targets[voice][1] - targets[voice][0])
            for voice, start in zip(chain, starts, strict=True)}


def separate_arc_targets(targets: dict[int, Window], scoring: Scoring,
                         pairs: list[tuple[int, int]], separation: int) -> None:
    """Seat overlapping targets together, minimising total square distance from each arc target."""
    chains: list[list[int]] = []
    for upper, lower in pairs:
        if chains and chains[-1][-1] == upper:
            chains[-1].append(lower)
            continue
        chains.append([upper, lower])
    for chain in chains:
        if any(targets[upper][0] - targets[lower][0] < separation for upper, lower in zip(chain, chain[1:])):
            targets.update(_chain_targets(chain, targets, scoring, separation))
