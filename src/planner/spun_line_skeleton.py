"""The second voice's EXACT SOLVE over one span (stage M1w, the design C's S2.3, C3's S2-S5; figure_memory.md S4.2 "G
is a solve per span").

One part against a fixed runner, one exact lexicographic solve per span -- the shape of L itself (FM S4.3 B3), never
the joint DP (`planner_authority_rejected.md` S4) nor a whole-surface solve (S8); no repair: the walk G takes the
solved note first (`planner.spun_line_peer`, `planner.spun_line_bass`).

- **State**: (position, the previous move's direction -- its sign, doubled for an exact-octave move
  (`spun_line_tiers.octave_move`) --, a pending-NCT flag, the seam memo, the class memo, and the BASS's rock -- the
  two previous pitch classes and their returns, `spun_line_rock.rock_step`; the peer's is `()`). The flag is
  0, or +-1 for a fill NCT stepped into that must be stepped out of, or +-2 for a LONE subdivision NCT, which must
  also continue its own way (a passing note). The seam memo holds the notes a known successor's class reads; the
  class memo (`planner.spun_line_memo`) the earlier notes a later grid pair reads. Every tier reads at most these, so
  the forward pass over (onset, state) is exact.
- **Hard**: D013 (the checker's `is_parallel_perfect_pair` on the runner pair across each attack; the span's first
  onset by the real seeded veto), BR's breath veto (`spun_line_tiers.breath_refused`), and at a carried breath
  principal's on-beat note the metric class (BR's own veto, read through the memo).
- **Pruning, exact**: each onset's candidates are cut to those minimal on the three leading state-free tiers
  (`pinned`, `clear`, `rub`); where the hard rules then leave no path the solve re-runs unpruned, and where that
  fails too it REFUSES (L030) naming the part, the bar and the seam.
- **The close** (C3 S3): where the part's next planned note is known the span closes into it, charged on the melodic
  tiers and the fill rule -- not across a breath's release (the join is freed, C3 S5.3); at a known successor D013
  is hard across the seam and the class is read at the seam's grid points. No close is ever forced.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence

from planner.spun_line_memo import Memo, advance, far_member
from planner.spun_line_moves import close_cost, fill_flag, transition
from planner.spun_line_solve_types import Layer, Problem, State
from planner.spun_line_rock import drawn_rocks, rock_step
from planner.spun_line_tiers import W, assert_encodable, octave_move, resolve, reversal, sign


def _first(problem: Problem, cands: Sequence[int], seam_at: frozenset[int]) -> Layer:
    facts = problem.facts
    layer: Layer = {}
    saw, pivot = drawn_rocks(facts.drawn, 0)
    for q in cands:
        if q not in problem.first_ok:
            continue
        memo: Memo = advance(facts=facts, midi=problem.midis[0], memo=(), i=0, pos=q)
        rocking, rock = rock_step(rock=problem.rock, midi=problem.midis[0][q], model_saw=saw, model_pivot=pivot)
        layer[(q, 0, 0, (q,) if 0 in seam_at else (), memo, rock)] = (problem.free[0][q] + rocking, None)
    return layer


def _step(problem: Problem, i: int, layer: Layer, cands: Sequence[int], seam_at: frozenset[int],
          moves: Callable[[int, int, int], tuple[int, bool] | None]) -> Layer:
    facts = problem.facts
    out: Layer = {}
    saw, pivot = drawn_rocks(facts.drawn, i)
    for state, (cost, _back) in layer.items():
        pp, direction, flag, seam_memo, memo, rock = state
        for q in cands:
            got = moves(i, pp, q)
            if got is None:
                continue
            step_cost, member = got
            member = member or far_member(facts=facts, midis=problem.midis, memo=memo, i=i, pos=q)
            if member and problem.hard_class[i]:
                continue
            move: int = q - pp
            nd: int = sign(move)
            carried, nd_state = octave_move(direction=direction, prev_midi=problem.midis[i - 1][pp],
                                            midi=problem.midis[i][q], carry=problem.profile.octave_carry)
            flag2, fill = fill_flag(problem, i, q, move)
            rocking, rock2 = rock_step(rock=rock, midi=problem.midis[i][q], model_saw=saw, model_pivot=pivot)
            total: int = (cost + step_cost + problem.free[i][q] + int(member) * W["class"] + fill + resolve(flag=flag, move=move)
                          + reversal(direction=direction, move=nd, steps=abs(move), profile=problem.profile) + carried
                          + rocking)
            nxt: State = (q, nd_state, flag2, (*seam_memo, q) if i in seam_at else seam_memo,
                          advance(facts=facts, midi=problem.midis[i], memo=memo, i=i, pos=q), rock2)
            if nxt not in out or total < out[nxt][0]:
                out[nxt] = (total, state)
    return out


def _solve(problem: Problem, cands: Sequence[Sequence[int]],
           moves: Callable[[int, int, int], tuple[int, bool] | None]) -> tuple[list[int], int] | None:
    seam_list: tuple[int, ...] = tuple(sorted({j for j, _r, _b in problem.close.seam.grid})) if problem.close.seam else ()
    seam_at: frozenset[int] = frozenset(seam_list)
    layers: list[Layer] = [_first(problem, cands[0], seam_at)]
    for i in range(1, len(cands)):
        layers.append(_step(problem, i, layers[-1], cands[i], seam_at, moves))
        if not layers[-1]:
            return None
    best: tuple[int, State] | None = None
    for state, (cost, _back) in layers[-1].items():
        extra = close_cost(problem, state, seam_list)
        if extra is not None and (best is None or cost + extra < best[0]):
            best = (cost + extra, state)
    if best is None:
        return None
    path: list[int] = [best[1][0]]
    state: State = best[1]
    for i in range(len(cands) - 1, 0, -1):
        state = layers[i][state][1]
        path.append(state[0])
    return path[::-1], best[0]


def solve_span(problem: Problem, refused: Callable[[int, int, int], bool]) -> tuple[list[int], int]:
    """The span's line (module docstring): the pruned solve, else the unpruned one, else an L030 refusal."""
    assert_encodable(onsets=len(problem.cands))
    memo: dict[tuple[int, int, int], tuple[int, bool] | None] = {}

    def moves(i: int, pp: int, q: int) -> tuple[int, bool] | None:
        key = (i, pp, q)
        if key not in memo:
            memo[key] = transition(problem, i, pp, q, refused)
        return memo[key]
    pruned: list[list[int]] = []
    for lead in problem.lead:
        low: tuple[int, int, int] = min(lead.values())
        pruned.append([q for q, key in lead.items() if key == low])
    got = _solve(problem, pruned, moves) or _solve(problem, problem.cands, moves)
    assert got is not None, (
        f"v{problem.part}'s span at bar {problem.bar} has no D013-clean line"
        f"{' and seam-clean close' if problem.close.seam is not None else ''} that BR's breath admits (L030): the "
        f"candidates the family's hard filters leave cannot carry it -- a planning defect upstream, never a forced note")
    return got
