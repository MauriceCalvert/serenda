"""The PRICED bass line (G3d.2p, `docs/Tier3_Design/scarlatti_grips/design_g3d2.md` S4.3; operator ruling G-3): the
least-WARNING legal line over a span, among those the preference-first one.

The legal positions are `gait.gait_bass`'s, unchanged (`_reach_sets`: what a legal prefix reaches, what can still
finish). A PRICE gives each bass note its warning units -- `price(k, state, p)`, the arrivals decided by position *p*
at beat *k* after the two previous positions *state* (the caller's checker authorities: `surface.surface_beat_bass_
price`); this module reads no checker. Exhaustive and exact (no budget, no greedy completion): every state (the two
previous positions) of every legal prefix is enumerated forward, the least total to the span's end computed backward,
and the line extracted beat by beat as `_gait_bass_line` extracts it -- today's candidate order (with `_swept`) --
filtered to the candidates on a least-warning completion. Lexicographic, no weight: warning units first, then
today's preference. A price of 0 everywhere returns `_gait_bass_line`'s line byte for byte.
"""
from __future__ import annotations

from collections.abc import Callable

from gait.gait_bass import GaitBassBeat, _line_candidates, _reach_sets, _swept

State = tuple[int | None, int | None]           # (position at beat k-2, position at beat k-1)
Price = Callable[[int, State, int], int]
Terminal = Callable[[State], bool]


def _units(price: Price, k: int, state: State, p: int) -> int:
    """The price of *p* at beat *k* after *state*, checked: a count of warning arrivals is a non-negative integer."""
    units: int = price(k, state, p)
    assert isinstance(units, int) and units >= 0, f"a bass note's price must count warning arrivals, got {units!r}"
    return units


def _states(*, beats: list[GaitBassBeat], can_finish: list[set[int | None]]) -> list[set[State]]:
    """Every (k-2, k-1) position pair a legal, completable prefix reaches before each beat."""
    out: list[set[State]] = [{(None, None)}]
    for k in range(len(beats)):
        out.append({(s[1], p) for s in out[k] for p in _line_candidates(beats=beats, k=k, prev_pos=s[1])
                    if p in can_finish[k + 1]})
    return out


def _best(*, beats: list[GaitBassBeat], states: list[set[State]], can_finish: list[set[int | None]],
          price: Price, terminal: Terminal | None) -> list[dict[State, int]]:
    """Least warning totals for prefixes that can reach an admitted terminal state."""
    best: list[dict[State, int]] = [{} for _ in states]
    best[-1] = {s: 0 for s in states[-1] if terminal is None or terminal(s)}
    for k in range(len(beats) - 1, -1, -1):
        for s in states[k]:
            tails = best[k + 1]
            units: list[int] = [
                _units(price, k, s, p) + tails[(s[1], p)]
                for p in _line_candidates(beats=beats, k=k, prev_pos=s[1])
                if p in can_finish[k + 1] and (s[1], p) in tails
            ]
            if units:
                best[k][s] = min(units)
    return best


def priced_line(*, beats: list[GaitBassBeat], price: Price, terminal: Terminal | None = None) -> list[int] | None:
    """Rank legal bass lines subject to an optional boundary predicate on the final two positions.

    Return None when legal span paths exist but none meets the supplied boundary.
    """
    _reach, can_finish = _reach_sets(beats=beats)
    states: list[set[State]] = _states(beats=beats, can_finish=can_finish)
    best: list[dict[State, int]] = _best(beats=beats, states=states, can_finish=can_finish,
                                        price=price, terminal=terminal)
    if (None, None) not in best[0]:
        return None
    line: list[int] = []
    state: State = (None, None)
    for k in range(len(beats)):
        cands: list[int] = _line_candidates(beats=beats, k=k, prev_pos=state[1])
        if beats[k].prefer_motion and len(line) >= 2:
            cands = _swept(beats=beats, k=k, cands=cands, prev=beats[k - 1].pos_midi(line[-1]),
                           two_back=beats[k - 2].pos_midi(line[-2]))
        pick: int = next(p for p in cands if (state[1], p) in best[k + 1]
                         and _units(price, k, state, p) + best[k + 1][(state[1], p)] == best[k][state])
        line.append(pick)
        state = (state[1], pick)
    return line
