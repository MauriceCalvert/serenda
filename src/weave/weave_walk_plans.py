# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""An episode's UPPER PLANS and the walk under each (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.1,
S8.13.9 R5, S8.13.10 "search time", S8.13.16, S8.13.18).

The order of composition: the run parts' complete plans first -- a run each lapped bar (``weave_run_runs``), then the
THINNED landing (``weave_run_landing``) -- enumerated depth-first in the search's order (each stage scored: (cost,
preference breaches), lexicographic, his rulings S8.13.17), so an upper dead end is found once, never under every walk;
then, per plan, the walk's REACHABLE SET (``weave_walk_reach``, the hard laws only: a plan leaving any walking half bar
without a reachable seat is refused before any walk), and the walk under it (``weave_walk_search``).

BRANCH AND BOUND (S8.13.18): a plan scores its runs' and its landing's scores; a plan whose own score reaches the best
complete episode's is skipped; the walk under a plan is bounded by the best and starts from the plan's score; a
complete episode scoring (0, 0) ends the search. His R23 (a minor dominant sounds its leading tone,
``weave_leading_tone``) is HARD on every complete episode. Out of budget (``WALK_NODE_BUDGET`` nodes: an upper plan
tried, or a half-bar candidate of a walk or a check) the best complete episode found stands (his ruling 2026-10-07);
only an episode with none is PLAN-EMPTY.

The BACKJUMP (S8.13.16 F1): a plan whose walk is HARD-dead (no lawful walk, nothing cut by the bound) with its deepest
half bar's arrival inside a run bar u has its run PREFIX (bars 1..u) checked once -- a walk through bar u under those
runs alone, against the prefix's own reachable set (``reachable(through=u)``), the spelling unread: a relaxation, so a
prefix it refuses has no lawful plan -- and a refused prefix is never extended or landed again.
"""
from collections.abc import Iterator, Mapping, Sequence

from common.domain import Note
from weave.weave_leading_tone import dropped_slots
from weave.weave_note import Placed
from weave.weave_run_landing import landings
from weave.weave_run_place import heard
from weave.weave_run_rank import RunMemory
from weave.weave_run_runs import Run, runs_for
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_frame import Frame
from weave.weave_walk_reach import reachable
from weave.weave_walk_search import NEVER, Score, WalkSearch
from weave.weave_walk_seat import BassNote, as_notes

WALK_NODE_BUDGET: int = 600

Plan = tuple[list[Placed], list[Run], Score]
Episode = tuple[Score, list[Placed], list[BassNote], list[Run]]


def _last_pitches(fr: Frame, uppers: list[Placed]) -> Mapping[int, int]:
    out: dict[int, int] = dict(fr.last_pitch)
    for p in sorted(uppers, key=lambda p: p.onset):
        out[p.voice] = p.pitch
    return out


def prefix_key(notes: Sequence[Placed]) -> tuple:
    """A run prefix's identity: its notes (one run spec seats several ways)."""
    return tuple(sorted((p.onset, p.voice, p.pitch) for p in notes))


def upper_plans(fr: Frame, memory: RunMemory, refused: set[tuple], u: int = 0, uppers: list[Placed] | None = None,
                prev: Run | None = None, runs: list[Run] | None = None, keys: tuple[tuple, ...] = ()
                ) -> Iterator[Plan]:
    """The run parts' complete plans from episode bar *u*, each with its score, in the search's order (module
    docstring), none extending a prefix in *refused* (it grows as the walks fail: *keys* are this branch's prefixes,
    read before every step)."""
    uppers, runs = uppers or [], runs or []
    if u == fr.ep.bars - 1:
        assert prev is not None, f"episode bar {fr.ep.start_bar}: a landing follows a run"
        so_far: Score = (sum(r.score[0] for r in runs), sum(r.score[1] for r in runs))
        for landing, score in landings(fr, prev, uppers):
            if any(k in refused for k in keys):
                return
            yield uppers + landing, runs, (so_far[0] + score[0], so_far[1] + score[1])
        return
    for run in runs_for(fr, u, uppers, prev.spec if prev else None, memory, _last_pitches(fr, uppers)):
        if any(k in refused for k in keys):
            return
        placed: list[Placed] = uppers + list(run.placed)
        key: tuple = prefix_key(placed)
        if key not in refused:
            yield from upper_plans(fr, memory, refused, u + 1, placed, run, runs + [run], keys + (key,))


def prefix_dead(fr: Frame, prefix: list[Placed], u: int, budget: SearchBudget) -> bool:
    """No lawful walk through bar *u* under the run notes *prefix* alone (the backjump's check, module docstring)."""
    check = WalkSearch(fr=fr, budget=budget, reach=reachable(fr, heard(fr, prefix), through=u), stop=u)
    return check.walk(prefix) is None and budget.nodes >= 0


def leading_kept(fr: Frame, uppers: list[Placed], line: list[BassNote]) -> bool:
    """His R23 over the complete episode: no minor dominant slot inside it drops its leading tone."""
    notes: list[Note] = heard(fr, uppers) + as_notes(fr, line) + list(fr.before) + list(fr.after)
    return not any(fr.start <= start < fr.end for _kind, start in dropped_slots(notes=notes, grid=fr.plan.harmonic_grid))


def search_episode(fr: Frame, memory: RunMemory, budget: SearchBudget) -> Episode | None:
    """The episode's best (score, runs and landing, walk, runs' record) -- or None (PLAN-EMPTY: no complete episode
    inside the budget, module docstring), every node spent from *budget* (``SearchBudget(nodes=WALK_NODE_BUDGET)`` in
    the engine; a measurement reads what is left)."""
    assert fr.ep.bars >= 2, f"episode bar {fr.ep.start_bar}: one bar -- no run before its landing (S8.13.1)"
    walking: list[int] = [k for k, t in enumerate(fr.halves) if t >= fr.free_at[fr.foundation]]
    search = WalkSearch(fr=fr, budget=budget)      # one memo for the episode, keyed by each plan's notes
    refused: set[tuple] = set()
    checked: set[tuple] = set()
    best: Episode | None = None
    for uppers, runs, score in upper_plans(fr, memory, refused):
        if budget.spent() or best is not None and best[0] == (0, 0):
            break
        if best is not None and score >= best[0]:
            continue
        search.reach = reachable(fr, heard(fr, uppers))
        if any(not search.reach.get(k) for k in walking):
            continue
        search.accept = lambda line, ups=uppers: leading_kept(fr, ups, line)
        cuts: int = search.cuts
        got = search.walk(uppers, start=score, bound=best[0] if best is not None else NEVER)
        if got is not None:
            best = (got[0], uppers, got[1], runs)
            continue
        if budget.nodes >= 0 and search.cuts == cuts:     # HARD-dead: the backjump
            _backjump(fr, runs, max(search.deepest, walking[0]), refused, checked, budget)
        if budget.nodes < 0:
            break
    return best


def _backjump(fr: Frame, runs: list[Run], deepest: int, refused: set[tuple], checked: set[tuple],
              budget: SearchBudget) -> None:
    """A plan's walk died hard at half bar *deepest*: where its arrival lies in a run bar u, the run prefix 1..u is
    checked once and refused where no lawful walk passes it (module docstring)."""
    u: int = fr.bar_index(fr.halves[deepest] + fr.half)
    prefix: list[Placed] = [p for r in runs[:u + 1] for p in r.placed]
    key: tuple = prefix_key(prefix)
    if u >= fr.ep.bars - 1 or key in checked:
        return
    checked.add(key)
    if prefix_dead(fr, prefix, u, budget):
        refused.add(key)
