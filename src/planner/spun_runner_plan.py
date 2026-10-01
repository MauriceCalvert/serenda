"""FILL 1 of the line plan: the RUNNER (docs/Tier3_Design/figure_memory.md S3.1, S3.5).

`plan_spun_runners` writes one `PlannedWindow` per runner window of every spun span -- per part, keyed (bar, w),
exactly the domain `spun_line_door.spun_windows` names -- and stamps the door (`GaitVariant.line_plan`). Each window
holds its SOUNDING runner notes (the strong-beat snap and the weave applied on an elaborate span: the notes the
render emits) and its `RunnerPlan`: the planned seat (the window's trajectory seat plus the bar's shift), the
opening member and the anchor each starting statement opens on. A tail window starts none.

The figure is TODAY's (his answer 2026-10-01, "Land without the carry": carrying the statement from bar to bar is
figure memory's, a later stage on a planned second voice, S0): the rotation, opening on the member the 2026-08-05
rule names (`realizer.spun_bar.entry_opening`), or, for a preset whose `figure_entry` is `voice_led`, the approved
voice-led entry (`planner.spun_runner_entry`: each whole runner-above bar's member and leash-admitted octave, chosen
over the piece on the register's per-bar decision, *seats*). Planning it here, before any note is rendered, is what
lets fill 2 plan the second voice against a fixed runner (S4) and the render emit the plan (S6).

The PHRASE BREATHS (stage BR, the BR design's S4, S6) are built here at source: every window a breath touches -- it
overlaps [P, barline) -- holds today's figure built with its limit at P (`today_notes`; a window starting at or
after P holds the breath alone), the runner's part of the breath from P (`planner.phrase_breath_runner`), its hold
written as its own strike continued (`phrase_breath_held.continue_hold`), and the breath's `BreathTouch`; its
`RunnerPlan` records only the statements starting before P. The voice-led entry prices no barline a breath frees.

It refuses (L030) a runner-alone span of the parallel family: its figure opens on the root for its shadow's sake and
its runner-alone option is unstated.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from common.constants_breath import BREATH_MODE_HOLD
from common.constants_figuration import FIGURE_FAMILY_PARALLEL, SPUN_FIGURE_FAMILIES
from common.constants_texture import FIGURE_ENTRY_VOICE_LED, SEAT_CLASS_RUNNER
from common.domain import FigurationSpec, HarmonicGrid, ResolvedBrief, Scoring
from common.domain_breath import PhraseBreath
from common.domain_figure_entry import FigureEntry
from common.domain_line_plan import PlannedWindow, RunnerPlan
from planner.figure_register_trajectory import BarSeat
from planner.phrase_breath_approach import window_opening
from planner.phrase_breath_held import continue_hold
from planner.phrase_breath_runner import RunnerBreath, runner_breath, touches
from planner.spun_line_door import assert_filled, stamp_door
from planner.spun_runner_entry import plan_entries
from planner.spun_runner_geometry import RunnerWindow, first_anchor, rotation, runner_window, seat, today_notes
from planner.texture_preset_load import load_texture_preset
from realizer.spun_window import span_frame
from register.chord_window import bar_windows
from register.span_frame import texture_of
from theory.metre import bar_length


def plan_spun_runners(*, figurations: list[FigurationSpec], harmonic_grid: HarmonicGrid, scoring: Scoring,
                      brief: ResolvedBrief, seats: Mapping[int, BarSeat],
                      breaths: Sequence[PhraseBreath]) -> list[FigurationSpec]:
    """*figurations* with fill 1 on the door, every runner window of every spun span planned (S3.5) and every phrase
    breath of *breaths* (the plan's, `planner.phrase_breath_plan`) built in the windows it touches; *seats* is each
    spun bar's register decision as `stamp_figure_register` returned it, which the voice-led entry shifts off."""
    bar_len = bar_length(metre=brief.metre)
    parts = runner_windows(figurations=figurations, grid=harmonic_grid, scoring=scoring, metre=brief.metre)
    voice_led = load_texture_preset(name=brief.texture).figure_entry == FIGURE_ENTRY_VOICE_LED
    entries = plan_entries(parts=parts, seats=seats, metre=brief.metre, breaths=breaths) if voice_led else {}
    door = {part: {(rw.bar, rw.w): _today(rw=rw, entry=entries.get(rw.bar)) for rw in rws}
            for part, rws in parts.items()}
    for breath in breaths:
        got = runner_breath(breath=breath, parts=parts, entries=entries)
        door[got.part].update({(rw.bar, rw.w): _today(rw=rw, entry=entries.get(rw.bar), breath=got)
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
        frame = span_frame(spec=fg, scoring=scoring, metre=metre, opens_on_root=parallel)
        out.setdefault(texture.runner, []).extend(
            runner_window(frame=frame, part=texture.runner, bar=bar, w=w, windows=windows, bar_len=bar_len)
            for bar in range(fg.start_bar, fg.start_bar + fg.bars)
            for windows in [bar_windows(bar=bar, bar_length=bar_len, grid=grid)] for w in range(len(windows)))
    return out


def _today(*, rw: RunnerWindow, entry: FigureEntry | None, breath: RunnerBreath | None = None) -> PlannedWindow:
    """Today's window: the planned voice-led entry where the bar has one, else the rotation's own opening. A develop
    window records its first anchor alone (the rosalia marches on from it). Under a *breath*, today's figure stops at
    P and the breath's notes follow; only the statements starting before P are recorded."""
    frame = rw.frame
    shift = 0 if entry is None else entry.shift
    opening = window_opening(rw, entry)
    limit = rw.bar_end if breath is None else breath.touch.breath.approach
    starts = [s for s in rw.starts if s < limit]
    develop = bool(frame.spec.spun_develop)
    rot = [] if not starts else [first_anchor(rw, shift, opening)] if develop else rotation(rw, shift, opening)
    anchors = rot[:1] if develop else [rot[s % len(rot)] for s in range(len(starts))]
    role = next(s.role for s in frame.texture.seats if s.klass == SEAT_CLASS_RUNNER)
    notes = sorted((today_notes(rw, shift, opening, limit) if rw.bounds[0] < limit else []) + (
        [] if breath is None else [n for n in breath.notes if rw.bounds[0] <= n[0] < rw.bounds[1]]), key=lambda n: n[0])
    if breath is not None and breath.touch.runner_mode == BREATH_MODE_HOLD:
        notes = list(continue_hold(notes, limit))
    return PlannedWindow(
        klass=SEAT_CLASS_RUNNER, role=role, win_start=rw.bounds[0], win_end=rw.bounds[1], line=None,
        notes=tuple(notes), runner=RunnerPlan(
            seat_midi=frame.pos_midi(seat(rw, shift)), shift=shift, opening=opening if starts else None,
            statements=tuple(anchors)), breath=None if breath is None else breath.touch)
