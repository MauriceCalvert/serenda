"""The one path rule of the free lines (docs/Tier3_Design/toccata.md S6d.3, S6d.6): the sweep (`realizer.sweep_line`)
and the running line over a struck support (`realizer.support_runner`) both walk it, in ladder indices.

`step_path` goes from one index to another in exactly *n* notes, by step where the distance allows, turning where
there are more notes than steps -- each turn goes away from the target and back, at most `TURN_REACH` steps, no two
turns in a row the same size, so a long path rolls in short UNEQUAL waves (three equal waves are a literal repeat)
rather than leaving its register -- and widening to skips where there are fewer. `step_paths` offers every place the
turns can go -- before the run, past the target and back, or anywhere along it on either side -- for a caller to keep
the first that fits its window and its voice-leading.

Split out of `realizer.line_steps` at the M008 gate.
"""
from __future__ import annotations

from realizer.step_turns import TURN_REACH, turns, with_skip


def _sign(value: int, *, lean: int) -> int:
    return lean if value == 0 else (1 if value > 0 else -1)


def _even_moves(*, distance: int, moves: int) -> list[int]:
    """*moves* signed moves summing to *distance* with sizes as even as possible (|distance| > moves)."""
    sign: int = 1 if distance > 0 else -1
    base, extra = divmod(abs(distance), moves)
    return [sign * (base + (1 if i < extra else 0)) for i in range(moves)]


def step_paths(*, start: int, target: int, n: int) -> list[tuple[int, ...]]:
    """`step_path`'s shapes from *start* to *target* in *n* notes: the turn block before the run (away from the
    target), past the target and back, then at every point along the run, on either side; duplicates dropped, in
    that order. A caller keeps the first that fits its window and its voice-leading."""
    if start == target:                         # no run to place the turns around: turn below, or above
        return list(dict.fromkeys([step_path(start=start, target=target, n=n, lean=lean) for lean in (1, -1)]))
    shapes: list[tuple[int, ...]] = [step_path(start=start, target=target, n=n),
                                     tuple(reversed(step_path(start=target, target=start, n=n)))]
    distance: int = target - start
    moves: int = n - 1
    if abs(distance) < moves and moves > 1:
        toward: int = 1 if distance > 0 else -1
        spare: int = moves - abs(distance)
        wander: int = (spare + spare % 2) // 2
        direct: list[int] = [toward] * abs(distance)
        for at in range(abs(distance) + 1):
            for side in (toward, -toward):
                plan: list[int] = direct[:at] + turns(wander=wander, toward=side) + direct[at:]
                if spare % 2:  # lawcheck: L028 parity of a count of moves, one unit
                    if not any(a == b for a, b in zip(plan, plan[1:])):
                        continue                # no two moves alike to merge into the parity's skip
                    plan = with_skip(plan)
                out: list[int] = [start]
                for move in plan:
                    out.append(out[-1] + move)
                shapes.append(tuple(out))
    return list(dict.fromkeys(shapes))


def step_path(*, start: int, target: int, n: int, lean: int = 1) -> tuple[int, ...]:
    """*n* positions from *start* to *target* inclusive. Where the distance needs more moves than the path has,
    the moves widen evenly; where it needs fewer, the path turns AWAY from the target and back (`_turns`), then runs
    into it by step, one skip of a third absorbing odd spare moves. *lean* (+1 up, -1 down) is the side the path
    runs toward when start and target coincide (its turns go the other way). Two notes on one position are the only
    path where a single move must return to its start."""
    assert n >= 1 and lean in (1, -1), f"step_path: n {n} must be positive, lean {lean} +1 or -1"
    if n == 1:
        assert start == target, f"step_path: a one-note path must start on its target, got {start} -> {target}"
        return (start,)
    moves: int = n - 1
    distance: int = target - start
    if abs(distance) >= moves:
        out: list[int] = [start]
        for move in _even_moves(distance=distance, moves=moves):
            out.append(out[-1] + move)
        return tuple(out)
    if moves == 1:
        return (start, start)
    toward: int = _sign(distance, lean=lean)
    spare: int = moves - abs(distance)
    odd: bool = spare % 2 == 1
    plan: list[int] = turns(wander=(spare + (1 if odd else 0)) // 2, toward=toward) + [toward] * abs(distance)
    if odd:
        plan = with_skip(plan)
    out = [start]
    for move in plan:
        out.append(out[-1] + move)
    assert len(out) == n and out[-1] == target, f"step_path {start}->{target} in {n}: built {out}"
    return tuple(out)
