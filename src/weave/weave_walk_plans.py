# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""An episode's UPPER PLANS and the walk under each (output/fortspinnung/design_fortspinnung.md S8.13.1, S8.13.9 R5,
S8.13.10 "search time").

The order of composition: the run parts' complete plans first -- a run each lapped bar (``weave_run_runs``), then the
landing (``weave_run_landing``) -- enumerated depth-first in rank order (TIME-LEXICOGRAPHIC: the earlier bar's run
dominates), so an upper dead end is found once, never under every walk; then, per plan, the walk's REACHABLE SET
(``weave_walk_reach``: a plan leaving any walking half bar without a reachable seat is refused before any walk), and
the walk under it (``weave_walk_search``); the next plan when the walk fails. The first plan whose walk exists is the
episode's: the argmax over the admissible set.

The search is bounded by ``WALK_NODE_BUDGET`` nodes (an upper plan tried, or a half-bar candidate of a walk). An
episode that exhausts it is refused like one whose admissible set is empty (PLAN-EMPTY).
"""
from collections.abc import Iterator, Mapping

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


def upper_plans(fr: Frame, memory: RunMemory, u: int = 0, uppers: list[Placed] | None = None,
                prev: Run | None = None, runs: list[Run] | None = None) -> Iterator[Plan]:
    """The run parts' complete plans from episode bar *u*, in rank order (module docstring)."""
    uppers, runs = uppers or [], runs or []
    if u == fr.ep.bars - 1:
        assert prev is not None, f"episode bar {fr.ep.start_bar}: a landing follows a run"
        for landing in landings(fr, prev, uppers):
            yield uppers + landing, runs
        return
    for run in runs_for(fr, u, uppers, prev.spec if prev else None, memory, _last_pitches(fr, uppers)):
        yield from upper_plans(fr, memory, u + 1, uppers + list(run.placed), run, runs + [run])


def search_episode(fr: Frame, memory: RunMemory, budget: SearchBudget
                   ) -> tuple[list[Placed], list[BassNote], list[Run]] | None:
    """The episode's runs and landing, its walk and its runs' record -- or None (PLAN-EMPTY, module docstring), every
    node spent from *budget* (``SearchBudget(nodes=WALK_NODE_BUDGET)`` in the engine; a measurement reads what is left)."""
    assert fr.ep.bars >= 2, f"episode bar {fr.ep.start_bar}: one bar -- no run before its landing (S8.13.1)"
    walking: list[int] = [k for k, t in enumerate(fr.halves) if t >= fr.free_at[fr.foundation]]
    search = WalkSearch(fr=fr, budget=budget)      # one failure memo for the episode, keyed by each plan's notes
    for uppers, runs in upper_plans(fr, memory):
        if budget.spent():
            return None
        search.reach = reachable(fr, heard(fr, uppers))
        if any(not search.reach.get(k) for k in walking):
            continue
        line: list[BassNote] | None = search.walk(uppers)
        if line is not None:
            return uppers, line, runs
        if budget.nodes < 0:
            return None
    return None
