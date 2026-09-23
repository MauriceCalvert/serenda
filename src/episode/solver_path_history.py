"""The single-voice DP's BACKPOINTER tables (`solver_path._find_path`): seeding them, and reading a
path's recent history back along them.

The DP's state carries only the last two pitch levels, so a cost or a veto that must see further
back walks the backpointers -- the precedent is the beat-octave term's `_state_at`
(`solver_costs_beat`). The one reader here is the pedal tail's FIGURE-LOOP VETO
(episode_renderer_v2.md S4.6a): a static gap over a dominant pedal (the tail opens and closes on one
pitch) makes the loop the cheapest path, and no target can cure it, so the solve itself must refuse
to close one. The loop is the checker's own definition (`checker.repetition_scan.closes_figure_loop`),
never restated here.
"""
from __future__ import annotations

from fractions import Fraction

from checker.repetition_scan import closes_figure_loop, figure_loop_periods, figure_loop_span
from episode.solver_types import GridPosition, State


def seeded_maps(
    *, n: int, seed_state: State,
) -> tuple[list[dict[State, float]], list[dict[State, State | None]]]:
    """The DP's cost and backpointer tables over *n* positions, position 0 holding only the seed: its
    cost 0 and no predecessor. cost_map[t] maps State -> cumulative cost, pred_map[t] State -> the
    state it came from."""
    cost_map: list[dict[State, float]] = [{} for _ in range(n)]
    pred_map: list[dict[State, State | None]] = [{} for _ in range(n)]
    cost_map[0][seed_state] = 0.0
    pred_map[0][seed_state] = None
    return cost_map, pred_map


def _recent_pitch_levels(
    *, pred_map: list[dict[State, State | None]], t: int, state: State, depth: int,
) -> list[int]:
    """The pitch levels of the best path into *state* (the state at position t - 1), oldest first,
    at most *depth* of them. A state at position k holds (pl[k - 1], pl[k]); its backpointer is the
    state at k - 1."""
    newest_first: list[int] = [state[1]]
    held: State = state
    k: int = t - 1
    while k >= 1 and len(newest_first) < depth:
        newest_first.append(held[0])
        prior: State | None = pred_map[k][held]
        assert prior is not None, (
            f"the figure-loop veto read a None backpointer at position {k}: only the seed (position "
            f"0) has none, so pred_map is not this solve's own table for positions 0..{t - 1}")
        held = prior
        k -= 1
    return newest_first[::-1]


def closes_figure_loop_at(
    *, pred_map: list[dict[State, State | None]], t: int, state: State, candidate_pl: int,
    grid: list[GridPosition],
) -> bool:
    """Whether sounding *candidate_pl* at position *t*, after the best path into *state*, closes a
    figure loop -- three identical (pitch level, duration) copies of one cell of more than two
    pitches, for any period the path is long enough to hold."""
    periods: range = figure_loop_periods(length=t + 1)
    if not periods:
        return False
    pls: list[int] = _recent_pitch_levels(
        pred_map=pred_map, t=t, state=state, depth=figure_loop_span(period=periods[-1]) - 1)
    first: int = t - len(pls)
    symbols: list[tuple[int, Fraction]] = [
        (pl, grid[first + i].duration) for i, pl in enumerate(pls)] + [(candidate_pl, grid[t].duration)]
    return any(closes_figure_loop(symbols=symbols, period=p) for p in periods)
