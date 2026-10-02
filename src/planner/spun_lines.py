"""FILL 2, the PRINCIPAL line plan (docs/Tier3_Design/figure_memory.md S3.5 "Fill 2", S4.1-S4.5): every spun
span's principal, planned per chord window into the line-plan door beside fill 1's runner, with `LinePlan`
provenance.

One function, `plan_spun_lines`, with three callers (S4.1, A-M17): `driver.compose` right after
`attach_register_plan`, the plan mirror's `lines` stage, the reporter. It writes no trace line. On a plan with no
spun span it returns the plan UNCHANGED. It reads fill 1's door as FIXED input (the layering contract, S4.5) and
refuses one with a principal window in it: fill 2 runs once, on fill 1's door.

The principal is planned in TIME ORDER, span by span over the whole piece (S4.2 "One chain in time"): G for every
family first (`spun_line_span.span_line`), each span's seeds G's own previous close in natural pitches (`span_seeds`,
S4.2 change 2), every family's D013 veto seeded across every spun seam (S4.2 change 3); then L, priced, one solve per
segment (`spun_line_solve`), on each span's G surface as the render's speller sounds it (A.0 R33).

#0381's guard lives here (P7): a spun span with no `root_pin` or no `spun_cell` is refused (L030), because the
per-window root pin (`spun_request.window_root_pin`) returns None on a None rule without a word.

The phrase breath (stage BR.1, the BR design's S5, S6): every adapter family is read through the breath
(`planner.phrase_breath_line.breathing`), and each principal window carries the `BreathTouch` of fill 1's runner window
at its key -- the one fact the trace, the gesture's assert and any later stage read; a window holding the landing
lands there jointly (`PlannedWindow`'s invariant). A comma's lower principal's hold continues its own strike of the
same pitch into P as one note (critique 2 music m1). The finished door is then refused (L030) wherever a breath's
gesture breaks the design (`planner.phrase_breath_assert.assert_breathed`, the BR design's S7.2).
"""
from collections.abc import Mapping
from dataclasses import replace

from common.constants_breath import BREATH_TIER_PLAIN
from common.constants_figuration import (FIGURE_FAMILY_CORUN, FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_LEAPBASS,
                                         SPUN_FIGURE_FAMILIES)
from common.constants_texture import SEAT_CLASS_PRINCIPAL, SEAT_CLASS_RUNNER
from common.domain import FigurationSpec, FormalPlan, ResolvedBrief, Scoring
from common.domain_breath import BreathTouch
from common.domain_line_plan import Departure, LinePlan, LinePlanDoor, PlannedWindow, RawNote, Residual, RunnerPlan
from planner.phrase_breath_assert import assert_breathed
from planner.phrase_breath_held import continue_hold
from planner.phrase_breath_line import breathing
from planner.spun_line_bass import bass_adapter
from planner.spun_line_chain import bind_solved, mark_solved, solve_alone, solve_chain
from planner.spun_corun_fill import plan_turn
from planner.spun_corun_plan import turn_marks
from planner.spun_line_door import assert_filled, stamp_door
from planner.spun_line_families import families
from planner.spun_line_peer import peer_adapter
from planner.spun_line_planned import planned_successors
from planner.spun_line_problem import Solved
from planner.spun_line_solve import Planned, plan_segment, segments
from planner.spun_line_span import Sounded, SpanLine, sounded_runners, span_line, span_seeds
from register.span_frame import texture_of


def _runner_door(spun: list[FigurationSpec]) -> LinePlanDoor:
    """Fill 1's door, the one every span's carrier holds: refused where it is missing, split, or already filled."""
    doors = [None if fg.gait_variant is None else fg.gait_variant.line_plan for fg in spun]
    door = doors[0]
    assert door is not None and all(d is door for d in doors), (
        f"fill 2 reads fill 1's line-plan door, one door on every spun span's carrier, and found "
        f"{sum(d is None for d in doors)} span(s) without it: fill 1 (planner.spun_runner_plan) runs in the model's "
        f"build_spans, before the register plan -- a planner-order defect, never a render fallback")
    filled = sorted((part, key) for part, windows in door.items() for key, w in windows.items()
                    if w.klass != SEAT_CLASS_RUNNER)
    assert not filled, f"fill 2 runs once, on fill 1's runner door; it already holds non-runner windows {filled}"
    return door


def _lines(*, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int],
           sounded: dict[int, dict[tuple[int, int], tuple[RawNote, ...]]], planned: Mapping[int, Mapping[int, int]],
           seed: int, marks: dict[tuple[int, int], tuple[RunnerPlan, str]]) -> dict[int, SpanLine]:
    """G over every span whose principal sounds, in time order, by start bar; *sounded* grows by each span's G. A
    dialogue span's peer, and a leaping bass under a drawn bar, is SOLVED first (stage M1w: `spun_line_chain`, a
    chain of known successors last-first) and G walks it the solved note first. The drawn bass is solved span by
    span, its close open (`solve_alone`), opening on the rock its earlier notes leave (`spun_line_ahead.rock_seed`).
    A CO-RUN turn is SOLVED once, at its first span (`spun_corun_fill.plan_turn`: its member's shape solved over the
    whole turn, A3b.3), and every span of it reads its solved, L-fixed line (`_corun_line`)."""
    grid = plan.harmonic_grid
    drawn: bool = any(f.leapbass_grammar is not None for f in plan.figurations)
    walks = breathing(table=families(grid=grid, peer=peer_adapter(grid=grid, frame=plan.register_frame),
                                     drawn_bass=bass_adapter(grid=grid) if drawn else None))
    ordered: list[FigurationSpec] = sorted(plan.figurations, key=lambda f: f.start_bar)
    ctx = {"plan": plan, "scoring": scoring, "metre": metre, "sounded": sounded}
    lines: dict[int, SpanLine] = {}
    solved: dict[int, Solved] = {}
    corun: dict[int, SpanLine] = {}
    for k, (before, spec) in enumerate(zip([None, *ordered], ordered)):
        if spec.figure_family not in SPUN_FIGURE_FAMILIES or texture_of(spec=spec).runner_alone:
            continue
        if spec.figure_family == FIGURE_FAMILY_CORUN:
            line: SpanLine = _corun_line(ordered=ordered, k=k, done=corun, marks=marks, planned=planned, seed=seed, **ctx)
            sounded.setdefault(line.part, {}).update(line.notes)
            lines[spec.start_bar] = line
            continue
        seeds = span_seeds(before=before, spec=spec, sounded=sounded, plan=plan)
        walk = walks[spec.figure_family]
        if spec.figure_family == FIGURE_FAMILY_DIALOGUE and spec.start_bar not in solved:
            solved.update(solve_chain(ordered=ordered, k=k, seeds=seeds, walk=walk, planned=planned, **ctx))
        if spec.figure_family == FIGURE_FAMILY_LEAPBASS and drawn:
            solved[spec.start_bar] = solve_alone(spec=spec, seeds=seeds, walk=walk, **ctx)
        mine: Solved | None = solved.get(spec.start_bar)
        line = span_line(spec=spec, scoring=scoring, plan=plan, metre=metre, sounded=sounded, seeds=seeds,
                                   walk=walk if mine is None else bind_solved(walk=walk, solved=mine))
        if mine is not None:
            line = mark_solved(line=line)
        sounded.setdefault(line.part, {}).update(line.notes)
        lines[spec.start_bar] = line
    return lines


def _corun_line(*, ordered: list[FigurationSpec], k: int, done: dict[int, SpanLine],
                marks: dict[tuple[int, int], tuple[RunnerPlan, str]], planned: Mapping[int, Mapping[int, int]],
                seed: int, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int], sounded: Sounded) -> SpanLine:
    """A co-run span's line: its turn solved once, at its first span, and every span of it reading its solved line."""
    spec = ordered[k]
    if spec.start_bar not in done:
        got = plan_turn(ordered=ordered, k=k, plan=plan, scoring=scoring, metre=metre, sounded=sounded, planned=planned,
                        seed=seed)
        marks.update(turn_marks(planned=got, pace=texture_of(spec=spec).corun.pace))
        done.update(got.lines)
    return done[spec.start_bar]


def _window(*, line: SpanLine, key: tuple[int, int], notes: tuple[RawNote, ...], departures: tuple[Departure, ...],
            residuals: tuple[Residual, ...], breath: BreathTouch | None,
            mark: tuple[RunnerPlan, str] | None) -> PlannedWindow:
    """The principal's window at *key*, carrying fill 1's *breath* there; at a comma the LOWER principal's hold,
    struck at P, continues its own note sounding the same pitch into P (`phrase_breath_held.continue_hold`)."""
    start, end = line.bounds[key]
    ordered: tuple[RawNote, ...] = tuple(sorted(notes, key=lambda n: n[0]))
    holds: bool = breath is not None and breath.breath.tier != BREATH_TIER_PLAIN and line.texture.runner_above
    return PlannedWindow(
        klass=SEAT_CLASS_PRINCIPAL, role=line.role, win_start=start, win_end=end,
        notes=continue_hold(ordered, breath.breath.approach) if holds else ordered, runner=None,
        line=LinePlan(family=line.family, solver="greedy" if line.fixed else "planned",
                      departures=departures, residuals=residuals, statement=None if mark is None else mark[0],
                      corun=None if mark is None else mark[1]), breath=breath)


def _principals(*, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int], door: LinePlanDoor,
                planned: Mapping[int, Mapping[int, int]], seed: int) -> dict[int, dict[tuple[int, int], PlannedWindow]]:
    """Every principal window: each segment's L over G (a fixed family's G stands)."""
    sounded = sounded_runners(door)
    marks: dict[tuple[int, int], tuple[RunnerPlan, str]] = {}
    lines: dict[int, SpanLine] = _lines(plan=plan, scoring=scoring, metre=metre, sounded=sounded, planned=planned,
                                        seed=seed, marks=marks)
    planned: dict[int, Planned] = {bar: (dict(line.notes), {}, {}) for bar, line in lines.items()}
    for run in segments(figurations=plan.figurations, lines=lines):
        solved: list[Planned] = plan_segment(run=run, sounded=sounded, metre=metre, grid=plan.harmonic_grid)
        planned.update((spec.start_bar, span) for (spec, _line), span in zip(run, solved))
    out: dict[int, dict[tuple[int, int], PlannedWindow]] = {}
    for bar, (notes, departs, left) in planned.items():
        line = lines[bar]
        out.setdefault(line.part, {}).update({key: _window(line=line, key=key, notes=found,
                                                           departures=departs.get(key, ()),
                                                           residuals=left.get(key, ()),
                                                           breath=door[line.texture.runner][key].breath,
                                                           mark=marks.get(key) if line.family == FIGURE_FAMILY_CORUN
                                                           else None)
                                              for key, found in notes.items()})
    return out


def plan_spun_lines(*, plan: FormalPlan, scoring: Scoring, brief: ResolvedBrief) -> FormalPlan:
    """Fill 2 (module docstring): *plan* with every spun span's principal windows in its line-plan door."""
    spun: list[FigurationSpec] = [fg for fg in plan.figurations if fg.figure_family in SPUN_FIGURE_FAMILIES]
    if not spun:
        return plan
    unpinned = [fg.start_bar for fg in spun if fg.root_pin is None or fg.spun_cell is None]
    assert not unpinned, (
        f"the spun span(s) at bar(s) {unpinned} carry no root-pin rule or no cell: the planner stamps both on EVERY "
        f"spun span (planner.root_pin.stamp_root_pins, whose family table names each family; the cell draw), and an "
        f"unstamped span would silently owe no root statement -- a degrade, not a default (#0381, L030)")
    grid, bar_length = plan.harmonic_grid, plan.bar_length
    door: LinePlanDoor = _runner_door(spun)
    assert_filled(door=door, figurations=plan.figurations, klass=SEAT_CLASS_RUNNER, harmonic_grid=grid,
                  bar_length=bar_length)
    planned = planned_successors(ordered=sorted(plan.figurations, key=lambda f: f.start_bar), plan=plan,
                                 scoring=scoring, brief=brief)
    principal = _principals(plan=plan, scoring=scoring, metre=brief.metre, door=door, planned=planned,
                            seed=brief.seed)
    full = {part: {**door.get(part, {}), **principal.get(part, {})} for part in sorted(set(door) | set(principal))}
    assert_filled(door=full, figurations=plan.figurations, klass=SEAT_CLASS_PRINCIPAL, harmonic_grid=grid,
                  bar_length=bar_length)
    stamped: list[FigurationSpec] = stamp_door(figurations=plan.figurations, door=full)
    assert_breathed(door=full, breaths=() if plan.breath_plan is None else plan.breath_plan.breaths,
                    figurations=stamped, harmonic_grid=grid, scoring=scoring, metre=brief.metre)
    return replace(plan, figurations=stamped)
