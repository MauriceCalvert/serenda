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

A REFUSAL (#528) is the caller's hard predicate on a line PREFIX -- a checker ERROR kind the prefix's last note
completes, which no two-position state can see (a literal loop: `surface.surface_beat_bass_loops`). The extraction is
then a depth-first walk under a warning BUDGET, raised one unit at a time from the least total to the greatest: the
first unrefused complete line within a budget is the least-warning unrefused line, and the preference-first among
them. Without a refusal, or when the least-warning preference-first line is unrefused, the walk never backtracks and
returns the same line byte for byte. A refusal that leaves no line returns None. The walk is exact, so its cost is
bounded only by the lines a refusal forces it through: in the worst case (every least-warning line refused late) it
enumerates them; the 2026-12-06 screens (#528) backtrack a few beats at most.
"""
from __future__ import annotations

from collections.abc import Callable

from gait.gait_bass import GaitBassBeat, _line_candidates, _reach_sets, _swept

State = tuple[int | None, int | None]           # (position at beat k-2, position at beat k-1)
Price = Callable[[int, State, int], int]
Terminal = Callable[[State], bool]
Refuse = Callable[[list[int]], bool]            # True when the prefix's last note completes a hard fault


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
          price: Price, terminal: Terminal | None, agg: Callable[[list[int]], int] = min) -> list[dict[State, int]]:
    """Least (*agg* `max`: greatest) warning totals for prefixes that can reach an admitted terminal state."""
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
                best[k][s] = agg(units)
    return best


def _ordered(*, beats: list[GaitBassBeat], k: int, state: State, line: list[int]) -> list[int]:
    """Beat *k*'s candidates in today's preference order (with `_swept` for a moving bass)."""
    cands: list[int] = _line_candidates(beats=beats, k=k, prev_pos=state[1])
    if beats[k].prefer_motion and len(line) >= 2:
        cands = _swept(beats=beats, k=k, cands=cands, prev=beats[k - 1].pos_midi(line[-1]),
                       two_back=beats[k - 2].pos_midi(line[-2]))
    return cands


def _extend(*, beats: list[GaitBassBeat], price: Price, best: list[dict[State, int]], refuse: Refuse,
            budget: int, line: list[int], state: State, spent: int) -> bool:
    """Complete *line* (in place) within *budget* warning units, preference-first, no prefix refused."""
    k: int = len(line)
    if k == len(beats):
        return True
    for p in _ordered(beats=beats, k=k, state=state, line=line):
        tail: int | None = best[k + 1].get((state[1], p))
        units: int = 0 if tail is None else _units(price, k, state, p)
        if tail is None or spent + units + tail > budget:
            continue
        line.append(p)
        if not refuse(line) and _extend(beats=beats, price=price, best=best, refuse=refuse, budget=budget,
                                        line=line, state=(state[1], p), spent=spent + units):
            return True
        line.pop()
    return False


def _never(_line: list[int]) -> bool:
    return False


def priced_line(*, beats: list[GaitBassBeat], price: Price, terminal: Terminal | None = None,
                refuse: Refuse | None = None) -> list[int] | None:
    """Rank legal bass lines subject to an optional boundary predicate on the final two positions and an optional
    prefix refusal (module docstring).

    Return None when legal span paths exist but none meets the supplied boundary and refusal.
    """
    _reach, can_finish = _reach_sets(beats=beats)
    states: list[set[State]] = _states(beats=beats, can_finish=can_finish)
    least: list[dict[State, int]] = _best(beats=beats, states=states, can_finish=can_finish,
                                         price=price, terminal=terminal)
    if (None, None) not in least[0]:
        return None
    floor: int = least[0][(None, None)]
    ceiling: int = floor if refuse is None else _best(
        beats=beats, states=states, can_finish=can_finish, price=price, terminal=terminal, agg=max)[0][(None, None)]
    for budget in range(floor, ceiling + 1):
        line: list[int] = []
        if _extend(beats=beats, price=price, best=least, refuse=refuse or _never, budget=budget,
                   line=line, state=(None, None), spent=0):
            return line
    return None
