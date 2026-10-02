"""Fill 2, the principal line plan (planner/spun_lines.py, planner/spun_line_span.py;
docs/Tier3_Design/figure_memory.md S3.5 "Fill 2", S4.1-S4.3).

- The IDENTITY on a plan with no spun span (none at all, or a pedal span alone): the same object back.
- On a real plan (a prelude whose spans run the peer, the held support, the suspension and the shadow): every spun
  span whose principal sounds gets exactly one principal window per (bar, w) -- the door's own completeness assert --
  beside fill 1's runner windows, one read-only door on every span. The adapter families' windows are PLANNED (L
  priced), the fixed families' (the suspension, the shadow) GREEDY with neither departure nor residual; fill 2
  refuses to run twice on its own output.
- The span seam: an adjacent spun span's close, per part, in natural pitches; EMPTY at the piece's start, after a
  pedal span and across a gap.
- The driver plans the lines right after the register plan, nothing but comments between.
- MUST-REJECT (#0381, P7): a spun span with no root-pin rule, or no cell, is refused; and a plan whose spans carry
  no fill-1 door is refused as a planner-order defect.
- The phrase breath (stage BR.1): every principal window carries fill 1's breath at its key; the window writer
  continues a comma's lower hold over its own same-pitch note into P (must reject the re-strike), leaves an upper
  principal's and a plain breath's notes as G planned them, and refuses a principal that does not land jointly --
  silent at the landing, broken before the release, sounding into it.
"""
import dataclasses
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from brief.brief_resolver import resolve
from common.constants import ROOT_PIN_WINDOW_EVERY
from common.constants_breath import BREATH_MODE_APPROACH
from common.constants_figuration import (FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_PARALLEL, FIGURE_FAMILY_PEDAL,
                                         FIGURE_FAMILY_SUSPENSION, SPUN_FIGURE_FAMILIES)
from common.domain import FigurationSpec, FormalPlan, GestureCell, RootPinRule
from common.domain_line_plan import PlannedWindow
from common.domain_span_texture import seated_texture
from common.testing.dto_builders import a_brief, a_figuration_spec, a_grid, a_plan, a_slot, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from common.testing.spun_plans import genres_on
from composition_model import get_model
from composition_model.device_schedule_model import DeviceScheduleModel
from driver_pipeline import _draw_pair
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR, resolve_tension_curve
from planner import formal_planner
from planner.register_driver_step import attach_register_plan
from planner.spun_line_span import SpanLine, span_seeds
from planner.spun_lines import _window, plan_spun_lines
from register.span_frame import texture_of
from tests.breath_window_fixture import COMMA, HOLDS, PLAIN, a_touch
from tracer import NullTracer

_CELL: GestureCell = GestureCell(intervals=(1, 1), durations=(Fraction(1, 16),) * 3)
_PIN: RootPinRule = RootPinRule(voice=1, windows=ROOT_PIN_WINDOW_EVERY)


def _spun(start: int, bars: int = 1, *, runner: int = 0, pin: bool = True, cell: bool = True) -> FigurationSpec:
    texture = seated_texture(runner=runner, principal=1 - runner, family=FIGURE_FAMILY_GESTURE, cause="spin",
                             principal_tacet=False, runner_target=72, principal_target=48, runner_above=runner == 0)
    return replace(a_figuration_spec(start_bar=start, bars=bars, gait_variant=a_variant()),
                   figure_family=FIGURE_FAMILY_GESTURE, texture=texture, root_pin=_PIN if pin else None,
                   spun_cell=_CELL if cell else None)


def _pedal(start: int) -> FigurationSpec:
    return replace(a_figuration_spec(start_bar=start, bars=1), figure_family=FIGURE_FAMILY_PEDAL)


def _lines(plan: FormalPlan) -> FormalPlan:
    return plan_spun_lines(plan=plan, scoring=a_keyboard_scoring(), brief=a_brief())


@pytest.mark.parametrize("figurations", [[], [_pedal(1)]], ids=["none", "pedal"])
def check_a_plan_with_no_spun_span_is_returned_unchanged(figurations: list[FigurationSpec]) -> None:
    plan = a_plan(figurations=figurations)
    assert _lines(plan) is plan


@pytest.mark.parametrize("span, match", [
    (_spun(1, pin=False), r"bar\(s\) \[1\] carry no root-pin rule or no cell.*#0381"),
    (_spun(1, cell=False), r"bar\(s\) \[1\] carry no root-pin rule or no cell.*#0381"),
    (_spun(1), "fill 1 \\(planner.spun_runner_plan\\) runs in the model's build_spans")], ids=["pin", "cell", "door"])
def check_fill_2_refuses(span: FigurationSpec, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        _lines(a_plan(figurations=[span]))


# ---- the span seam -----------------------------------------------------------------------------------------------

_Q: Fraction = Fraction(1, 4)


def _sounded() -> dict:
    """Bar 1: the runner (part 0) five eighths up the scale, the principal (part 1) one held C."""
    return {0: {(1, 0): tuple((i * _Q / 2, _Q / 2, m, 1) for i, m in enumerate((72, 74, 76, 77, 79)))},
            1: {(1, 0): ((Fraction(0), Fraction(1), 48, 1),)}}


@pytest.mark.parametrize("before", [None, _pedal(1), _spun(1)], ids=["start", "pedal", "gap"])
def check_the_seam_reads_empty_at_the_start_after_a_pedal_and_across_a_gap(before: FigurationSpec | None) -> None:
    spec = _spun(3 if before is not None and before.figure_family != FIGURE_FAMILY_PEDAL else 2)
    seeds = span_seeds(before=before, spec=spec, sounded=_sounded(), plan=a_plan())
    assert seeds.voices == ((), ())


def check_the_seam_reads_each_part_s_planned_close() -> None:
    """Each part's last planned notes of the adjacent span before, in NATURAL pitches (the planned MIDI, never a
    spelling): the runner's tail of four, the principal's one held C."""
    plan = a_plan(harmonic_grid=a_grid(slots=(a_slot(end=Fraction(3)),)))
    seeds = span_seeds(before=_spun(1), spec=_spun(2), sounded=_sounded(), plan=plan)
    assert [(n.pitch, n.voice) for n in seeds.tail(voice=0)] == [(74, 0), (76, 0), (77, 0), (79, 0)]
    assert [(n.pitch, n.voice) for n in seeds.tail(voice=1)] == [(48, 1)]


# ---- a real plan -------------------------------------------------------------------------------------------------

def _real_plan(*, genre: str, seed: int) -> tuple[FormalPlan, object, object]:
    """compose's plan prefix (the plan mirror's chain): fill 1 runs in build_spans, then the register plan."""
    request: dict[str, object] = {"genre": genre, "seed": seed}
    brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=request)
    scoring = _resolve_scoring(brief=brief, humanise_profile=None)[0]
    model = get_model(brief.composition_model)
    pair = _draw_pair(model=model, brief=brief, tracer=NullTracer())
    brief = dataclasses.replace(brief, schedule_bars=None)
    plan = formal_planner.plan(brief=brief, pair=pair, scoring=scoring, tracer=NullTracer(), model=model,
                               tension_curve=resolve_tension_curve(brief_dict=request, affect=brief.affect))
    return attach_register_plan(plan=plan, scoring=scoring, brief=brief, tracer=NullTracer(), pair=pair,
                                final_request=model.final_cadence_request(brief=brief, scoring=scoring)), scoring, brief


_FIXED: frozenset[str] = frozenset({FIGURE_FAMILY_SUSPENSION, FIGURE_FAMILY_PARALLEL})


# The seed the real-plan checks read: one whose device-schedule plans breathe (BR.1's Q1: both roster genres do).
_SEED: int = 8


def _breathes(planned: FormalPlan) -> bool:
    door = planned.figurations[0].gait_variant.line_plan
    return any(w.breath is not None for windows in door.values() for w in windows.values())


@pytest.fixture(scope="module")
def prelude_8() -> tuple[FormalPlan, FormalPlan, object, object]:
    """Of the live device-schedule genres of the roster (M010: never a named genre), the plan at `_SEED` that breathes
    and sounds the most spun principal families (the roster's order breaking a tie), so neither the family checks nor
    the breath checks below are vacuous."""
    plans = [got for got in map(_planned, genres_on(DeviceScheduleModel.name)) if _breathes(got[1])]
    assert plans, f"no live device-schedule genre breathes at seed {_SEED}: pick a seed whose plan breathes"
    return max(plans, key=lambda got: len(_sounding(got[1])))


def _sounding(planned: FormalPlan) -> set[str]:
    return {fg.figure_family for fg in planned.figurations
            if fg.figure_family in SPUN_FIGURE_FAMILIES and not texture_of(spec=fg).runner_alone}


def _planned(genre: str) -> tuple[FormalPlan, FormalPlan, object, object]:
    plan, scoring, brief = _real_plan(genre=genre, seed=_SEED)
    return plan, plan_spun_lines(plan=plan, scoring=scoring, brief=brief), scoring, brief


def check_fill_2_plans_every_sounding_principal_once(prelude_8: tuple) -> None:
    _plan, planned, _scoring, _brief = prelude_8
    door = planned.figurations[0].gait_variant.line_plan
    assert all(fg.gait_variant.line_plan is door for fg in planned.figurations)
    spans = [fg for fg in planned.figurations if fg.figure_family in SPUN_FIGURE_FAMILIES]
    sounding = {fg.figure_family for fg in spans if not texture_of(spec=fg).runner_alone}
    principal = [(part, key, w) for part, windows in door.items() for key, w in windows.items()
                 if w.klass == "principal"]
    assert {w.line.family for _p, _k, w in principal} == sounding and len(sounding) == 4, sounding
    assert all(w.line.solver == ("greedy" if w.line.family in _FIXED else "planned") for _p, _k, w in principal)
    assert all(not w.line.departures and not w.line.residuals for _p, _k, w in principal if w.line.solver == "greedy")
    for fg in (fg for fg in spans if not texture_of(spec=fg).runner_alone):
        part = texture_of(spec=fg).principal
        bars = {bar for _p, (bar, _w), _win in principal if _p == part and fg.start_bar <= bar < fg.start_bar + fg.bars}
        assert bars == set(range(fg.start_bar, fg.start_bar + fg.bars))


def check_fill_2_runs_once(prelude_8: tuple) -> None:
    _plan, planned, scoring, brief = prelude_8
    with pytest.raises(AssertionError, match="fill 2 runs once, on fill 1's runner door"):
        plan_spun_lines(plan=planned, scoring=scoring, brief=brief)


def _between(source: str) -> list[str]:
    """The lines between the driver's register plan and its fill-2 call, which must be one, unconditional."""
    attach = source.index("plan = attach_register_plan(")
    fill = source.index("    plan = plan_spun_lines(plan=plan, scoring=scoring, brief=brief)\n")
    assert attach < fill and source.count("plan_spun_lines(") == 1
    return source[source.index("scoring=scoring))\n", attach) + len("scoring=scoring))\n"):fill].splitlines()


def _comments_only(lines: list[str]) -> bool:
    return all(line.strip().startswith("#") or not line.strip() for line in lines)


def check_the_driver_plans_the_lines_right_after_the_register_plan() -> None:
    """Must-reject: a gate (or any statement) between the register plan and fill 2."""
    source = (Path(__file__).resolve().parents[1] / "src" / "driver.py").read_text(encoding="utf-8")
    assert _comments_only(_between(source)), "only comments may stand between the register plan and fill 2"
    gated = ("    plan = attach_register_plan(plan=plan, scoring=scoring))\n    # fill 2\n    if planned:\n"
             "    plan = plan_spun_lines(plan=plan, scoring=scoring, brief=brief)\n")
    assert not _comments_only(_between(gated))


def check_the_door_note_is_natural(prelude_8: tuple) -> None:
    _plan, planned, _scoring, _brief = prelude_8
    door = planned.figurations[0].gait_variant.line_plan
    assert all(type(m) is int for windows in door.values() for w in windows.values() for _o, _d, m, _g in w.notes)


# ---- the phrase breath (stage BR.1) -------------------------------------------------------------------------------

def check_every_principal_window_carries_the_runners_breath_at_its_key(prelude_8: tuple) -> None:
    """Fill 2 copies fill 1's `BreathTouch` onto the principal's window at the same key, so both parts of every
    window a breath touches carry the one fact (and the principal's landing window lands jointly, asserted by
    `PlannedWindow`)."""
    _plan, planned, _scoring, _brief = prelude_8
    door = planned.figurations[0].gait_variant.line_plan
    by_key: dict[tuple[int, int], list] = {}
    for windows in door.values():
        for key, w in windows.items():
            by_key.setdefault(key, []).append(w.breath)
    touched = {key: touches for key, touches in by_key.items() if any(t is not None for t in touches)}
    assert touched, "the plan breathes nowhere, so the copy is unexercised: pick a plan that breathes"
    assert all(len(touches) == 2 and touches[0] is touches[1] for touches in touched.values())


_BREATH_LINE = SpanLine(part=1, family=FIGURE_FAMILY_GESTURE, role="H", texture=_spun(1).texture, fixed=False,
                        notes={}, bounds={(2, 0): (Fraction(3, 4), Fraction(3, 2)), (2, 1): (Fraction(3, 2),
                                                                                             Fraction(2))}, layers=())
_HOLD: tuple[tuple[Fraction, Fraction, int, int], ...] = (
    (Fraction(3, 4), Fraction(1, 8), 50, 2), (Fraction(7, 8), Fraction(1, 8), 43, 5), (Fraction(1), Fraction(1, 2), 43, 5))


def _written(*, line: SpanLine, key: tuple[int, int], notes: tuple, kind: str = COMMA,
             mode: str = BREATH_MODE_APPROACH) -> PlannedWindow:
    return _window(line=line, key=key, notes=notes, departures=(), residuals=(), breath=a_touch(kind=kind, mode=mode),
                   mark=None)


def check_the_window_writer_copies_the_breath_and_continues_a_commas_lower_hold() -> None:
    """The lower principal's G2 sounding into P = 1, then its hold G2 struck at P: one G2 from 7/8 (critique 2 music
    m1). Must reject the re-strike: an upper principal, or a plain breath, is written as G planned it."""
    held = _written(line=_BREATH_LINE, key=(2, 0), notes=_HOLD)
    assert held.breath is not None and held.notes == (_HOLD[0], (Fraction(7, 8), Fraction(5, 8), 43, 5))
    upper = replace(_BREATH_LINE, texture=_spun(1, runner=1).texture)
    assert _written(line=upper, key=(2, 0), notes=_HOLD, mode=HOLDS).notes == _HOLD
    assert _written(line=_BREATH_LINE, key=(2, 0), notes=_HOLD, kind=PLAIN).notes == _HOLD


_LANDING = "does not sound there unbroken to the release"
_LANDS = [
    ("silent at the landing", ((Fraction(13, 8), Fraction(1, 4), 48, 1),)),
    ("broken before the release", ((Fraction(3, 2), Fraction(1, 4), 48, 1),)),
    ("sounding in the release", ((Fraction(3, 2), Fraction(1, 2), 48, 1),)),
]


@pytest.mark.parametrize("notes", [n for _, n in _LANDS], ids=[i for i, _ in _LANDS])
def check_the_window_writer_refuses_a_principal_that_does_not_land_jointly(notes: tuple) -> None:
    """The window holding the comma's landing (3/2, released at 15/8) must land there; must reject a principal that
    is silent at the landing, breaks before the release or sounds into it."""
    assert _written(line=_BREATH_LINE, key=(2, 1), notes=((Fraction(3, 2), Fraction(3, 8), 48, 1),))
    with pytest.raises(AssertionError, match=_LANDING):
        _written(line=_BREATH_LINE, key=(2, 1), notes=notes)
