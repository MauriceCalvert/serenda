"""One runner window as fill 1 plans it under the CARRY (stage M1c; figure_memory.md S3.5, design A2 S2, S4): the
window's SOUNDING notes from its carried statements and its `RunnerPlan`.

- LINE: the one figure builder (`spun_runner_geometry.today_notes` over `realizer.spun_bar.bar_fig_notes`, the snap
  and the weave on an elaborate span) on the PLANNED anchors, the bar's earlier windows handing their own planned
  anchors to the refit of a statement begun there; a develop window keeps its rosalia from its carried member.
- CHORALE: the voicings' own notes (R17: whole-bar state windows of a non-elaborate span -- no snap, no weave).
- Under a phrase BREATH the figure stops at P (the builder's own limit), the breath's runner notes follow, a HOLD is
  its own strike continued; the plan records only the statements starting before P (as `RunnerPlan` always did).

`RunnerPlan.statements` holds each statement's anchor: LINE's planned anchor, a develop window's first anchor,
CHORALE's voicing's lowest strand (the per-statement voicing tuples are the RunnerPlan conversion's, design A2 S2),
and an UNPLANNED window's (a `rotation` carry's) today's rotation anchors.
"""
from __future__ import annotations

from collections.abc import Mapping

from common.constants_breath import BREATH_MODE_HOLD
from common.constants_texture import SEAT_CLASS_RUNNER
from common.domain_line_plan import PlannedWindow, RunnerPlan
from planner.phrase_breath_approach import window_opening
from planner.phrase_breath_held import continue_hold
from planner.phrase_breath_runner import RunnerBreath
from planner.spun_runner_geometry import RunnerWindow, first_anchor, rotation, seat, today_notes
from planner.spun_runner_solve import Choice


def _anchors(picks: tuple[Choice, ...]) -> tuple[int, ...] | None:
    """A LINE window's planned anchors, one per statement (None: no statement, or a develop window's march)."""
    return tuple(c.anchors[0] for c in picks) if picks and len(picks[0].anchors) == 1 else None


def carried_window(*, rw: RunnerWindow, part_picks: Mapping[tuple[int, int], tuple[Choice, ...]], shift: int,
                   chorale: bool, breath: RunnerBreath | None = None) -> PlannedWindow:
    """The window planned from its carried statements (module docstring)."""
    frame, picks = rw.frame, part_picks.get((rw.bar, rw.w), ())
    opening = picks[0].member if picks else window_opening(rw, None)
    limit = rw.bar_end if breath is None else breath.touch.breath.approach
    starts = [s for s in rw.starts if s < limit]
    if chorale and picks:
        assert breath is None, f"runner v{rw.part} bar {rw.bar}: CHORALE meets no breath (BR.1b: the arch is one arc)"
        notes, said = sorted(n for c in picks for n in c.raw), tuple(c.anchors[0] for c in picks)
    else:
        planned = _anchors(picks[:len(starts)])
        earlier = {w: _anchors(part_picks.get((rw.bar, w), ())) for w in range(rw.w)}
        notes = today_notes(rw, shift, opening, limit, anchors=planned if starts else None,
                            earlier_anchors=earlier) if rw.bounds[0] < limit else []
        said = _said(rw=rw, shift=shift, opening=opening, planned=planned, count=len(starts))
    notes = sorted(notes + ([] if breath is None else [n for n in breath.notes if rw.bounds[0] <= n[0] < rw.bounds[1]]),
                   key=lambda n: n[0])
    if breath is not None and breath.touch.runner_mode == BREATH_MODE_HOLD:
        notes = list(continue_hold(notes, limit))
    role = next(s.role for s in frame.texture.seats if s.klass == SEAT_CLASS_RUNNER)
    return PlannedWindow(
        klass=SEAT_CLASS_RUNNER, role=role, win_start=rw.bounds[0], win_end=rw.bounds[1], line=None,
        notes=tuple(notes), runner=RunnerPlan(
            seat_midi=frame.pos_midi(seat(rw, shift)), shift=shift, opening=opening if starts else None,
            statements=said if starts else ()), breath=None if breath is None else breath.touch)


def _said(*, rw: RunnerWindow, shift: int, opening: int, planned: tuple[int, ...] | None,
          count: int) -> tuple[int, ...]:
    """The anchors the plan records for the *count* statements starting before the limit: a develop window's first, the
    planned ones, or -- unplanned -- today's rotation's."""
    if not count:
        return ()
    if rw.frame.spec.spun_develop:
        return (first_anchor(rw, shift, opening),)
    if planned is not None:
        return planned
    rot = rotation(rw, shift, opening)
    return tuple(rot[s % len(rot)] for s in range(count))  # lawcheck: L028 a statement index cycling the rotation's rungs
