"""figure_memory_report_runner -- the reporter's RUNNER columns (docs/Tier3_Design/figure_memory.md S7.2, S7.4
item 8; A.0 R13, R28), computed from the runner plan alone (the door's runner windows) and the runner plan's own
geometry (`planner.spun_runner_plan.runner_windows`: the windows and their STARTING statements, built exactly as fill 1
builds them):

  members   the opening member of each window's first statement (the door's `RunnerPlan.opening`, a diatonic offset
            over the root: 0 root, 2 third, 4 fifth);
  barline   |the part's first planned note in bar b+1 - its last in bar b|, only where the SAME part runs both bars
            (a hand-off barline is no barline move), counted <= 2 st and >= 8 st by M1.0 F1's own `STEP` and `klass`;
  monotone  the within-bar opening runs (the sawtooth, A-M12): bars whose statements number two or more, and those
            whose three or more statement openings (each statement's first planned note) strictly rise or fall.
The door's runner windows must be exactly the geometry's: one set of windows, read twice. A window a phrase breath
touches keeps only the statements starting before its approach P (stage BR), the ones fill 1 builds and records.

M1 landed without the carry (his answer 2026-10-01): fill 1 plans today's figure, so the carry's candidate nodes -- and
the free-anchor share read off them -- are figure memory's, a later stage's.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from common.domain_line_plan import PlannedWindow
from figure_memory_f1_pairs import STEP, klass
from figure_memory_report_plan import PlanContext
from planner.spun_runner_geometry import RunnerWindow
from planner.spun_runner_plan import runner_windows

_LARGE = "large"   # F1's class of a move of 8 semitones or more


@dataclass(frozen=True)
class RunnerContext:
    parts: dict[int, list[RunnerWindow]]   # part -> its runner windows in time order


def runner_context(ctx: PlanContext) -> RunnerContext:
    """The runner geometry, its windows asserted to be the door's."""
    brief, plan, scoring = ctx.read.brief, ctx.plan, ctx.read.scoring
    assert brief is not None and scoring is not None, "a built PlanContext carries its brief and scoring"
    parts = runner_windows(figurations=plan.figurations, grid=plan.harmonic_grid, scoring=scoring, metre=brief.metre)
    door = {p: sorted(k for k, w in held.items() if w.runner is not None) for p, held in ctx.door.items()}
    mine = {p: [(rw.bar, rw.w) for rw in rws] for p, rws in parts.items()}
    assert not door or {p: k for p, k in door.items() if k} == mine, (
        f"the door's runner windows {door} are not the runner geometry's {mine}: two readings of one plan disagree")
    if not door:
        return RunnerContext(parts=parts)
    return RunnerContext(parts={p: [_before_breath(rw, ctx.door[p][(rw.bar, rw.w)]) for rw in rws]
                                for p, rws in parts.items()})


def _before_breath(rw: RunnerWindow, window: PlannedWindow) -> RunnerWindow:
    """*rw* with only the statements starting before a phrase breath's approach P, where one touches the window: fill 1
    builds the breath from P on and records only those (`planner.spun_runner_plan`, the BR design's S4.4)."""
    if window.breath is None:
        return rw
    return replace(rw, starts=tuple(t for t in rw.starts if t < window.breath.breath.approach))


def _windows(ctx: PlanContext, part: int) -> list[tuple[tuple[int, int], PlannedWindow]]:
    return sorted((k, w) for k, w in ctx.door.get(part, {}).items() if w.runner is not None)


def door_columns(ctx: PlanContext, rc: RunnerContext) -> dict[str, object]:
    """The opening members, the barline move and the within-bar opening runs, from the door's runner windows."""
    members = Counter(w.runner.opening for p in ctx.door for _k, w in _windows(ctx, p) if w.runner.opening is not None)
    moves: list[int] = []
    for part in ctx.door:
        windows = _windows(ctx, part)
        last = {k[0]: w.notes[-1][2] for k, w in windows}         # the bar's last window wins: its last note
        moves.extend(abs(w.notes[0][2] - last[k[0] - 1]) for k, w in windows if k[1] == 0 and k[0] - 1 in last)
    runs = [_openings(ctx, part, rws) for part, rws in rc.parts.items()]
    openings = [o for per_part in runs for o in per_part.values() if len(o) >= 2]
    return {"members": {str(k): members[k] for k in sorted(members)},
            "barline": {"read": len(moves), "le2": sum(1 for d in moves if d <= STEP),
                        "ge8": sum(1 for d in moves if klass(d) == _LARGE)},
            "monotone": {"multi_bars": len(openings), "ge3": sum(1 for o in openings if len(o) >= 3),
                         "ge3_monotone": sum(1 for o in openings if len(o) >= 3 and _strict(o))}}


def _openings(ctx: PlanContext, part: int, rws: list[RunnerWindow]) -> dict[int, list[int]]:
    """Per bar, the planned first note of each statement starting in it, in time order."""
    door = ctx.door[part]
    out: dict[int, list[int]] = {}
    for rw in rws:
        notes = {n[0]: n[2] for n in door[(rw.bar, rw.w)].notes}
        assert all(t in notes for t in rw.starts), (
            f"runner v{part} bar {rw.bar} w{rw.w}: a statement starts at {rw.starts} where the door plans no note")
        out.setdefault(rw.bar, []).extend(notes[t] for t in rw.starts)
    return out


def _strict(pitches: list[int]) -> bool:
    steps = [b - a for a, b in zip(pitches, pitches[1:])]
    return all(s > 0 for s in steps) or all(s < 0 for s in steps)
