# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""An episode's UPPER PLANS and the walk under each (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.1, S8.13.9 R5,
S8.13.10 "search time", S8.13.16).

The order of composition: the run parts' complete plans first -- a run each lapped bar (``weave_run_runs``), then the
landing (``weave_run_landing``) -- enumerated depth-first in rank order (TIME-LEXICOGRAPHIC: the earlier bar's run
dominates), so an upper dead end is found once, never under every walk; then, per plan, the walk's REACHABLE SET
(``weave_walk_reach``: a plan leaving any walking half bar without a reachable seat is refused before any walk), and
the walk under it (``weave_walk_search``); the next plan when the walk fails. The first plan whose walk exists is the
episode's: the argmax over the admissible set.

The BACKJUMP (S8.13.16 F1): a plan whose walk FAILS with its deepest half bar's arrival inside a run bar u has its run
PREFIX (bars 1..u) checked once -- a walk through bar u under those runs alone, against the prefix's own reachable set
(``reachable(through=u)``), the spelling unread: a relaxation, so a prefix it refuses has no lawful plan -- and a
refused prefix is never extended or landed again. Without it a walk dead in bar 1 was re-proven under every landing
and every later run (about 4,100 of the 6,600 nodes fugue4's budget-bound episodes spent). A plan whose walk succeeds
pays nothing for it and the argmax is unchanged. (Checking EVERY admitted run forward instead was measured and
refused: each passing check pays a walk path where the full reachable set refuses the plan for one node -- S8.13.16.)

The search is bounded by ``WALK_NODE_BUDGET`` nodes (an upper plan tried, or a half-bar candidate of a walk or a
check). An episode that exhausts it is refused like one whose admissible set is empty (PLAN-EMPTY).
"""
from collections.abc import Iterator, Mapping, Sequence

from weave.weave_note import Placed
from weave.weave_run_landing import landings
from weave.weave_run_place import heard
from weave.weave_run_rank import RunMemory
from weave.weave_run_runs import Run, runs_for
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_frame import Frame
from weave.weave_walk_reach import reachable
from weave.weave_walk_search import WalkSearch
from weave.weave_walk_seat import BassNote

WALK_NODE_BUDGET: int = 600

Plan = tuple[list[Placed], list[Run]]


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
    """The run parts' complete plans from episode bar *u*, in rank order (module docstring), none extending a prefix
    in *refused* (it grows as the walks fail: *keys* are this branch's prefixes, read before every step)."""
    uppers, runs = uppers or [], runs or []
    if u == fr.ep.bars - 1:
        assert prev is not None, f"episode bar {fr.ep.start_bar}: a landing follows a run"
        for landing in landings(fr, prev, uppers):
            if any(k in refused for k in keys):
                return
            yield uppers + landing, runs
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


def search_episode(fr: Frame, memory: RunMemory, budget: SearchBudget
                   ) -> tuple[list[Placed], list[BassNote], list[Run]] | None:
    """The episode's runs and landing, its walk and its runs' record -- or None (PLAN-EMPTY, module docstring), every
    node spent from *budget* (``SearchBudget(nodes=WALK_NODE_BUDGET)`` in the engine; a measurement reads what is left)."""
    assert fr.ep.bars >= 2, f"episode bar {fr.ep.start_bar}: one bar -- no run before its landing (S8.13.1)"
    walking: list[int] = [k for k, t in enumerate(fr.halves) if t >= fr.free_at[fr.foundation]]
    search = WalkSearch(fr=fr, budget=budget)      # one failure memo for the episode, keyed by each plan's notes
    refused: set[tuple] = set()
    checked: set[tuple] = set()
    for uppers, runs in upper_plans(fr, memory, refused):
        if budget.spent():
            return None
        search.reach = reachable(fr, heard(fr, uppers))
        if any(not search.reach.get(k) for k in walking):
            continue
        search.deepest = -1
        line: list[BassNote] | None = search.walk(uppers)
        if line is not None:
            return uppers, line, runs
        if budget.nodes < 0:
            return None
        u: int = fr.bar_index(fr.halves[max(search.deepest, walking[0])] + fr.half)
        prefix: list[Placed] = [p for r in runs[:u + 1] for p in r.placed]
        key: tuple = prefix_key(prefix)
        if u >= fr.ep.bars - 1 or key in checked:
            continue
        checked.add(key)
        if prefix_dead(fr, prefix, u, budget):
            refused.add(key)
        if budget.nodes < 0:
            return None
    return None
