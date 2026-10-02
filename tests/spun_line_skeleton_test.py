"""The second voice's exact solve (stage M1w, design C3 S2-S4; `planner.spun_line_skeleton`).

Exactness: on small hand-built spans the solve's optimum equals a brute-force enumeration that carries the whole
history (no state compression, every earlier note read directly) -- so the class memo's compression and the
pending-NCT flag are exact. Must-rejects: an infeasible span refuses (L030) rather than forcing a note; a seam-bad
close is never chosen; the pruning re-runs unpruned when the pruned set is D013-infeasible. The BASS's rock (design C S3) is exact
too: the brute force reads every earlier pitch class, the solve two and their returns; a bass that could rock
cheaply on `step` does not.
"""
from fractions import Fraction
from itertools import product
from types import SimpleNamespace

import pytest

from checker.piece_checker_beat_octaves import is_metric_parallel_pair
from checker.piece_checker_parallels import is_parallel_perfect_pair
from planner.spun_line_bass import BASS_PROFILE as _BASS
from planner.spun_line_peer import peer_profile
from planner.spun_line_facts import LEVEL_BEAT, LEVEL_SKELETON, LEVEL_SUBDIVISION, ROW_STRONG, ROW_WEAK, SpanFacts
from planner.spun_line_facts import _refs
from planner.spun_line_memo import class_member
from planner.spun_line_moves import fill_flag
from planner.spun_line_skeleton import solve_span
from planner.spun_line_solve_types import Close, Problem, SeamCheck
from planner.spun_line_rock import ROCK_START, drawn_rocks, rock_step
from planner.spun_line_tiers import W, move_cost, resolve, sign

# The solved peer's profile (its frame is read only by its pin and binder, which these tests never call).
_PEER = peer_profile(frame=None)

_CHORD = frozenset({0, 4, 7})


def _onset(i: int, fig: int) -> SimpleNamespace:
    window = SimpleNamespace(chord=SimpleNamespace(chord_pcs=_CHORD), key=(1, 0))
    return SimpleNamespace(window=window, fig_midi=fig, onset=Fraction(i, 8), end=Fraction(i + 1, 8))


def _problem(*, n: int, cands: tuple[int, ...], far: dict[int, tuple] | None = None, d013: dict[int, tuple] | None = None,
             close: Close | None = None, levels: tuple[int, ...] | None = None, bass: bool = False,
             drawn: tuple[int | None, ...] | None = None) -> Problem:
    """A span of *n* onsets over positions *cands* (position == MIDI here), figure at C5."""
    far = far or {}
    levels = levels or tuple(LEVEL_SKELETON if i % 2 == 0 else LEVEL_SUBDIVISION for i in range(n))
    rows = tuple(ROW_STRONG if lv == LEVEL_SKELETON else ROW_WEAK for lv in levels)
    far_t = tuple(far.get(i, ()) for i in range(n))
    facts = SpanFacts(
        onsets=tuple(_onset(i, 72) for i in range(n)), rows=rows, level=levels,
        lone=tuple(lv == LEVEL_SUBDIVISION for lv in levels), figdir=tuple((-1) ** i for i in range(n)),
        d013=tuple((d013 or {}).get(i) for i in range(n)), attack=(None,) * n,
        grid=tuple(((72, 76, True),) if i % 3 == 1 else () for i in range(n)), far=far_t, refs=_refs(far_t),
        drawn=drawn or (None,) * n)
    cs = tuple(cands for _ in range(n))
    free = tuple({q: (q % 3) * W["seat"] + int(q % 12 not in _CHORD) * W["sits"] for q in cs[i]} for i in range(n))
    return Problem(facts=facts, cands=cs, midis=tuple({q: q for q in c} for c in cs), free=free,
                   lead=tuple({q: (0, 0, 0) for q in c} for c in cs), first_ok=frozenset(cands),
                   hard_class=(False,) * n, close=close or Close(term=None, freed=False, seam=None),
                   profile=_BASS if bass else _PEER, part=1, bar=1, rock=ROCK_START if bass else ())


def _rocking(problem: Problem, path: tuple[int, ...]) -> int:
    """The path's `seesaw` total read off the whole history: a note returning to the pitch class two back where the
    note before returned too, or the note two back did -- unless the drawn contour rocks there itself."""
    if not problem.profile.rocks:
        return 0
    pcs = [q % 12 for q in path]
    ret = [i >= 2 and pcs[i] == pcs[i - 2] and pcs[i] != pcs[i - 1] for i in range(len(pcs))]
    total = 0
    for i in range(len(pcs)):
        saw, pivot = drawn_rocks(problem.facts.drawn, i)
        total += int(ret[i] and ((i >= 1 and ret[i - 1] and not saw) or (i >= 2 and ret[i - 2] and not pivot)))
    return total * W["seesaw"]


def _brute(problem: Problem) -> int | None:
    """The best total over every path, reading every earlier note directly."""
    facts, best = problem.facts, None
    for path in product(*problem.cands):
        if path[0] not in problem.first_ok:
            continue
        total, flag, direction, ok = problem.free[0][path[0]] + _rocking(problem, path), 0, 0, True
        for i in range(1, len(path)):
            pp, q = path[i - 1], path[i]
            pair = facts.d013[i]
            if pair is not None and is_parallel_perfect_pair(pp, pair[0], q, pair[1]):
                ok = False
                break
            member = any(class_member(a1=pp, b1=r1, a2=q, b2=r2, on_beat=bt) for r1, r2, bt in facts.grid[i]) or any(
                class_member(a1=path[j], b1=r1, a2=q, b2=r2, on_beat=bt) for j, r1, r2, bt in facts.far[i])
            flag2, fill = fill_flag(problem, i, q, q - pp)
            nd = sign(q - pp)
            total += (move_cost(facts=facts, i=i, prev_pos=pp, pos=q, prev_midi=pp, midi=q, profile=problem.profile)
                      + problem.free[i][q] + int(member) * W["class"] + fill + resolve(flag=flag, move=q - pp)
                      + int(direction != 0 and nd != 0 and nd != direction) * W["persist"])
            flag, direction = flag2, nd
        if ok:
            total += resolve(flag=flag, move=0)
            best = total if best is None else min(best, total)
    return best


_NEVER = (lambda i, pp, q: False)


@pytest.mark.parametrize("n, far", [
    (4, {}),
    (5, {3: ((1, 60, 67, True),)}),                       # a beat-step member from note 1 across note 2
    (6, {3: ((0, 60, 67, True),), 5: ((2, 64, 71, False), (1, 65, 72, True))}),
])
def check_the_solve_equals_brute_force(n: int, far: dict) -> None:
    problem = _problem(n=n, cands=(60, 62, 64, 65, 67), far=far)
    _path, cost = solve_span(problem, _NEVER)
    assert cost == _brute(problem)


@pytest.mark.parametrize("n, drawn", [
    (5, None),
    (6, None),
    (6, (None, 7, -7, 7, -7, 7)),                         # the model rocks itself: its see-saw is free
    (6, (None, 12, -12, 12, -12, 12)),                    # an octave model rocks nothing: realised fifths still pay
])
def check_the_bass_rock_is_exact(n: int, drawn: tuple | None) -> None:
    problem = _problem(n=n, cands=(48, 55, 60, 67), bass=True, drawn=drawn)
    _path, cost = solve_span(problem, _NEVER)
    assert cost == _brute(problem)


def check_a_bass_does_not_rock_where_a_step_would_buy_it() -> None:
    """Must-reject: C3-G3 alternating is the nearest chord-tone pair (cheapest on `step`); the seesaw tier refuses it."""
    problem = _problem(n=5, cands=(48, 55, 60), bass=True, levels=(LEVEL_SKELETON,) * 5)
    path, _cost = solve_span(problem, _NEVER)
    assert _rocking(problem, tuple(path)) == 0, path
    peer = _problem(n=5, cands=(48, 55, 60), levels=(LEVEL_SKELETON,) * 5)
    assert _rocking(problem, tuple(solve_span(peer, _NEVER)[0])) > 0      # the same span unpriced rocks


def check_the_memo_is_what_finds_a_far_member() -> None:
    """Must-reject: an adjacent-only class tier misses a member whose first point an earlier note holds."""
    far = {3: ((1, 60, 67, True),)}
    with_far = _problem(n=4, cands=(60, 62, 64), far=far)
    path, cost = solve_span(with_far, _NEVER)
    assert not (path[1] == 60 and path[3] == 67 and is_metric_parallel_pair(a1=60, b1=60, a2=67, b2=67))
    assert cost == _brute(with_far)


def check_an_infeasible_span_refuses_rather_than_forcing() -> None:
    """Must-reject: every move parallels the runner, so no line exists -- L030, never a forced note."""
    problem = _problem(n=3, cands=(60, 67), d013={1: (60, 67), 2: (60, 67)})
    with pytest.raises(AssertionError, match="L030"):
        solve_span(problem, lambda i, pp, q: True)


def check_a_seam_bad_close_is_never_chosen() -> None:
    """At a known successor, a close making parallels across the seam is infeasible even where it is cheapest."""
    seam = SeamCheck(other_next=67, runner_before=60, grid=())
    problem = _problem(n=2, cands=(60, 64), close=Close(term=67, freed=False, seam=seam))
    path, _cost = solve_span(problem, _NEVER)
    assert not is_parallel_perfect_pair(path[-1], 60, 67, 67)


def check_the_pruned_solve_reruns_unpruned_when_infeasible() -> None:
    """The pruned set (lead minimal) holds only a position D013 refuses; the unpruned solve finds the other."""
    problem = _problem(n=2, cands=(60, 64), d013={1: (60, 67)})
    lead = ({60: (0, 0, 0), 64: (0, 0, 0)}, {67: (0, 0, 0)})
    problem = Problem(**{**problem.__dict__, "cands": ((60, 64), (64, 67)),
                         "midis": ({60: 60, 64: 64}, {64: 64, 67: 67}),
                         "free": ({60: 0, 64: 0}, {64: 0, 67: 0}),
                         "lead": (lead[0], {67: (0, 0, 0), 64: (1, 0, 0)})})
    path, _cost = solve_span(problem, lambda i, pp, q: q == 67)
    assert path[1] == 64


def check_a_lone_subdivision_nct_must_pass() -> None:
    """A lone subdivision NCT left by a leap pays `sits`; continuing its own way by step pays nothing."""
    problem = _problem(n=3, cands=(60, 62, 64, 67), levels=(LEVEL_SKELETON, LEVEL_SUBDIVISION, LEVEL_BEAT))
    flag, _fill = fill_flag(problem, 1, 62, 1)
    assert flag == 2
    assert resolve(flag=flag, move=1) == 0
    assert resolve(flag=flag, move=-1) == W["shape"]
    assert resolve(flag=flag, move=3) == W["sits"] + W["shape"]
