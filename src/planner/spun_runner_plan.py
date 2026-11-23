"""FILL 1 of the line plan: the RUNNER (docs/Tier3_Design/figure_memory.md S3.1, S3.5).

`plan_spun_runners` writes one `PlannedWindow` per runner window of every spun span -- per part, keyed (bar, w),
exactly the domain `spun_line_door.spun_windows` names -- and stamps the door (`GaitVariant.line_plan`). Each window
holds its SOUNDING runner notes (the strong-beat snap and the weave applied on an elaborate span: the notes the
render emits) and its `RunnerPlan`: the planned seat (the window's trajectory seat plus the bar's shift), the
opening member and the anchor each starting statement opens on. A tail window starts none.

The figure is CARRIED (stage M1c, figure memory, after M1w planned the second voice): every statement of a part is
chosen over the piece before any window is built (`planner.spun_runner_carry`) -- LINE, the approved voice-led entry
generalised to every statement -- on the register's
per-bar decision, *seats*; each window then sounds its carried statements (`planner.spun_runner_window`). Planning
it here, before any note is rendered, is what lets fill 2 plan the second voice against a fixed runner (S4) and the
render emit the plan (S6).

The PHRASE BREATHS (stage BR, the BR design's S4, S6) are built here at source: every window a breath touches -- it
overlaps [P, barline) -- holds its carried figure built with its limit at P (a window starting at or after P holds
the breath alone), the runner's part of the breath from P (`planner.phrase_breath_runner`, reading the carry's shift
and opening through `Carry.entries`), its hold written as its own strike continued, and the breath's `BreathTouch`;
its `RunnerPlan` records only the statements starting before P. The carry prices no barline a breath frees.

It refuses (L030) a runner-alone span of the parallel family: its figure opens on the root for its shadow's sake and
its runner-alone option is unstated.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from common.constants_figuration import FIGURE_FAMILY_PARALLEL, SPUN_FIGURE_FAMILIES
from common.constants_texture import SEAT_CLASS_RUNNER
from common.domain import FigurationSpec, HarmonicGrid, ResolvedBrief, Scoring
from common.domain_breath import PhraseBreath
from common.domain_register import RegisterFrame
from planner.figure_register_trajectory import BarSeat
from planner.phrase_breath_runner import runner_breath, touches
from planner.register_joint_spun import admit_joint_runner_register
from planner.spun_line_door import assert_filled, stamp_door
from planner.spun_runner_carry import plan_carry
from planner.spun_runner_geometry import RunnerWindow, runner_frame, runner_window
from planner.spun_runner_window import carried_window
from planner.texture_preset_load import load_texture_preset
from register.chord_window import bar_windows
from register.span_frame import texture_of
from theory.metre import bar_length


def plan_spun_runners(*, figurations: list[FigurationSpec], harmonic_grid: HarmonicGrid, scoring: Scoring,
                      brief: ResolvedBrief, seats: Mapping[int, BarSeat],
                      breaths: Sequence[PhraseBreath], register_frame: RegisterFrame | None = None) -> list[FigurationSpec]:
    """*figurations* with fill 1 on the door, every runner window of every spun span planned (S3.5) and every phrase
    breath of *breaths* (the plan's, `planner.phrase_breath_plan`) built in the windows it touches; *seats* is each
    spun bar's register decision as `stamp_figure_register` returned it, which every carried shift is taken off."""
    bar_len = bar_length(metre=brief.metre)
    if register_frame is not None:
        figurations, seats = admit_joint_runner_register(
            figurations=figurations, seats=seats, scoring=scoring, grid=harmonic_grid,
            metre=brief.metre, frame=register_frame)
    parts = runner_windows(figurations=figurations, grid=harmonic_grid, scoring=scoring, metre=brief.metre)
    carry = plan_carry(parts=parts, figurations=figurations, preset=load_texture_preset(name=brief.texture),
                       seats=seats, metre=brief.metre, breaths=breaths, bar_length=bar_len)
    door = {part: {(rw.bar, rw.w): carried_window(rw=rw, part_picks=carry.picks[part],
                                                  shift=carry.shifts.get(rw.bar, 0)) for rw in rws
                   if (rw.bar, rw.w) not in carry.touched[part]}
            for part, rws in parts.items()}
    for breath in breaths:
        got = runner_breath(breath=breath, parts=parts, entries=carry.entries)
        door[got.part].update({(rw.bar, rw.w): carried_window(rw=rw, part_picks=carry.picks[got.part],
                                                              shift=carry.shifts.get(rw.bar, 0), breath=got)
                               for rw in parts[got.part] if touches(breath, rw)})
    out = stamp_door(figurations=figurations, door=door)
    assert_filled(door=door, figurations=out, klass=SEAT_CLASS_RUNNER, harmonic_grid=harmonic_grid, bar_length=bar_len)
    return out


def runner_windows(*, figurations: list[FigurationSpec], grid: HarmonicGrid, scoring: Scoring,
                   metre: tuple[int, int]) -> dict[int, list[RunnerWindow]]:
    """Each runner part's windows in time order (S3.1)."""
    bar_len, out = bar_length(metre=metre), {}
    for fg in sorted((fg for fg in figurations if fg.figure_family in SPUN_FIGURE_FAMILIES), key=lambda f: f.start_bar):
        parallel, texture = fg.figure_family == FIGURE_FAMILY_PARALLEL, texture_of(spec=fg)
        assert not (parallel and texture.runner_alone), (
            f"the D.solo span at bar {fg.start_bar} is a {FIGURE_FAMILY_PARALLEL} span: its figure opens on the root "
            f"for its shadow's sake (#0329) and its runner-alone option is unstated -- refused at plan (S3.5)")
        frame = runner_frame(spec=fg, scoring=scoring, metre=metre)
        out.setdefault(texture.runner, []).extend(
            runner_window(frame=frame, part=texture.runner, bar=bar, w=w, windows=windows, bar_len=bar_len)
            for bar in range(fg.start_bar, fg.start_bar + fg.bars)
            for windows in [bar_windows(bar=bar, bar_length=bar_len, grid=grid)] for w in range(len(windows)))
    return out
