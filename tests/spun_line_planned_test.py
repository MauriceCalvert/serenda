"""The planned successor (planner/spun_line_planned.py; figure_memory.md S4.x "M1w.2").

- Each voice's first note at the successor's start: the LOWEST where a voice strikes several together; a note
  attacked elsewhere (before, after) or held into the start is not a first note.
- On real plans: exactly the dialogue spans that run into an adjacent pedal span, or into the closing cadence, carry
  a planned successor -- never one whose successor is spun, or a gap; each names MIDI notes only, and the plan read
  has at least one of each kind across its seeds (else the check is vacuous).
"""
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec, FormalPlan
from common.testing.dto_builders import a_note
from common.testing.spun_plans import genres_on
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.prelude_arch import PreludeArchModel
from planner.spun_line_planned import _firsts, planned_successors
from tests.spun_lines_test import _real_plan

_START: Fraction = Fraction(3)
# Seeds whose device-schedule and arch plans run a dialogue span into a pedal span or the close (Q1, M1w.2's gate).
_SEEDS: tuple[int, ...] = (1011, 1022, 2366)
_PEDAL, _CLOSE = "pedal", "close"


def check_the_first_notes_are_each_voice_s_lowest_attack_at_the_start() -> None:
    notes = [a_note(pitch=64, onset=_START, voice=0), a_note(pitch=60, onset=_START, voice=0),
             a_note(pitch=48, onset=_START, voice=1), a_note(pitch=50, onset=_START + Fraction(1, 4), voice=1),
             a_note(pitch=55, onset=_START - Fraction(1, 4), duration=Fraction(1, 2), voice=2)]
    assert _firsts(notes=notes, start=_START) == {0: 60, 1: 48}


def _expected(plan: FormalPlan) -> dict[int, str]:
    ordered: list[FigurationSpec] = sorted(plan.figurations, key=lambda f: f.start_bar)
    out: dict[int, str] = {}
    for k, spec in enumerate(ordered):
        if spec.figure_family != FIGURE_FAMILY_DIALOGUE:
            continue
        end = spec.start_bar + spec.bars
        nxt = ordered[k + 1] if k + 1 < len(ordered) else None
        if nxt is not None and nxt.start_bar == end and nxt.figure_family == FIGURE_FAMILY_PEDAL:
            out[spec.start_bar] = _PEDAL
        if nxt is None and any(c.bar - c.bars + 1 == end for c in plan.cadences):
            out[spec.start_bar] = _CLOSE
    return out


@pytest.fixture(scope="module")
def plans() -> list[tuple[FormalPlan, object, object]]:
    return [_real_plan(genre=genre, seed=seed) for form in (DeviceScheduleModel.name, PreludeArchModel.name)
            for genre in genres_on(form) for seed in _SEEDS]


def check_only_spans_running_into_a_pedal_or_the_close_carry_one(plans: list) -> None:
    kinds: set[str] = set()
    for plan, scoring, brief in plans:
        ordered = sorted(plan.figurations, key=lambda f: f.start_bar)
        got = planned_successors(ordered=ordered, plan=plan, scoring=scoring, brief=brief)
        want = _expected(plan)
        assert set(got) == set(want), (plan.genre, sorted(got), sorted(want))
        assert all(firsts and all(0 <= m < 128 for m in firsts.values()) for firsts in got.values())
        kinds |= set(want.values())
    assert kinds == {_PEDAL, _CLOSE}, f"the seeds {_SEEDS} read only {kinds}: pick seeds that reach both kinds"
