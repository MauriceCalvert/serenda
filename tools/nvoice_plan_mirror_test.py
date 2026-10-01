"""tools/nvoice_plan_mirror: the plan mirror's printer (docs/Tier3_Design/figure_memory.md S3.5, S8.1; A.0 R25).

No plan is built (a test never composes, and the mirror is proved by its confirming composes): `PlanRead` fixtures
stand for `plan_read`'s outcomes. Pinned: the plan line is `mirror_run.py`'s, byte for byte; a built plan with no door
(a non-spun plan) counts zeros; a door's windows are counted per class, with the shifted runner windows and the
principal's departures and residuals; a refused plan prints its stage and message on the plan line and no counts.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_mirror as mirror  # noqa: E402
from common.constants_texture import (  # noqa: E402
    SEAT_CLASS_PRINCIPAL,
    SEAT_CLASS_RUNNER,
    SEAT_ROLE_COMPANION,
    SEAT_ROLE_RUNNER,
)
from common.domain_line_plan import Departure, LinePlan, MemberRef, PlannedWindow, Residual, RunnerPlan  # noqa: E402
from common.testing.dto_builders import a_figuration_spec, a_plan, a_variant  # noqa: E402
from nvoice_plan_read import DONE, PlanRead, Refusal  # noqa: E402

_ZEROS = "  lines runner=0 principal=0 shifted=0 departures=0 residuals=0"
_MEMBER = MemberRef(onset=Fraction(1, 2), voices=(0, 1), pitches=(74, 50, 76, 52))


def _read(*, plan, stage: str = DONE, refusal: Refusal | None = None) -> PlanRead:
    return PlanRead(genre="fixture", seed=3, home_key=None, stage_reached=stage, refusal=refusal, brief=None,
                    scoring=None, model=None, pair=None, plan=plan, trace=())


def _runner(bar: int, shift: int) -> PlannedWindow:
    return PlannedWindow(klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=Fraction(bar - 1),
                         win_end=Fraction(bar), notes=((Fraction(bar - 1), Fraction(1), 72, 1),), line=None,
                         runner=RunnerPlan(seat_midi=72, shift=shift, opening=2, statements=(9,)))


def _principal(bar: int, line: LinePlan) -> PlannedWindow:
    start = Fraction(bar - 1)
    return PlannedWindow(klass=SEAT_CLASS_PRINCIPAL, role=SEAT_ROLE_COMPANION, win_start=start, win_end=Fraction(bar),
                         notes=((start, Fraction(1, 2), 48, 1), (start + Fraction(1, 2), Fraction(1, 2), 52, 3)),
                         runner=None, line=line)


def check_a_built_plan_prints_mirror_runs_line_and_zero_counts_without_a_door() -> None:
    """A non-spun plan (no span carries a door): `mirror_run.py`'s line, then zeros."""
    assert mirror.plan_lines(_read(plan=a_plan())) == ["fixture 3 None done turns= textured=0 ", _ZEROS]


def check_a_door_is_counted_per_class() -> None:
    """Two runner windows (one on an octave shift) and two principal windows (L's departure and residual)."""
    departed = LinePlan(family="spun_dialogue", solver="planned", residuals=(), departures=(
        Departure(onset=Fraction(1, 2), reference_midi=50, planned_midi=52, cures=(_MEMBER,)),))
    left = LinePlan(family="spun_dialogue", solver="planned", departures=(),
                    residuals=(Residual(member=_MEMBER, blocked_by="lane"), Residual(member=_MEMBER, blocked_by="apex")))
    door = {0: {(1, 0): _runner(1, 0), (2, 0): _runner(2, -1)}, 1: {(1, 0): _principal(1, departed),
                                                                    (2, 0): _principal(2, left)}}
    spec = a_figuration_spec(bars=2, gait_variant=replace(a_variant(), line_plan=door))
    got = mirror.plan_lines(_read(plan=a_plan(figurations=[spec, replace(spec, start_bar=3, gait_variant=None)])))
    assert got[1] == "  lines runner=2 principal=2 shifted=1 departures=1 residuals=2"


def check_a_refused_plan_prints_its_stage_and_no_counts() -> None:
    refusal = Refusal(stage="lines", type="AssertionError", message_first_line="second_voice v1 bar 4 onset 3/4",
                      raised_at="src/planner/spun_lines.py:1")
    assert mirror.plan_lines(_read(plan=a_plan(), stage="lines", refusal=refusal)) == [
        "fixture 3 None lines turns= textured=0 lines second_voice v1 bar 4 onset 3/4"]
