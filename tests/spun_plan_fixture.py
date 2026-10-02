"""Plan-then-emit for hand-built spun spans (docs/Tier3_Design/figure_memory.md S3.5, S6): the two fills, then the
render, exactly as compose runs them -- for the render-level tests that state a span by hand (spun_runner_alone_test,
root_pin_test, texture_of_test).

`planned` runs fill 1 (`planner.spun_runner_plan.plan_spun_runners`, with no phrase breath: a hand-built span is far
shorter than 30 s of motion) over each spun bar seated at its stamped trajectory target with no other seat in its
compass, so the leash admits the trajectory's own root alone and every
window sits at shift 0 (`admitted_shifts`); then fill 2 (`planner.spun_lines.plan_spun_lines`) on a plan holding those
spans. The spans must carry what compose stamps before the fills: the texture, the root pin, the register trajectory
and -- for a sounding principal -- its lane door -- and the plan its register frame (the solved peer's apex cap reads it,
stage M1w). `emitted` renders one planned span through the delegate.
"""
from dataclasses import replace

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from common.testing.dto_builders import a_brief, a_plan
from planner.figure_register_trajectory import BarSeat
from planner.register_frame_draw import draw_frame
from planner.spun_lines import plan_spun_lines
from planner.spun_runner_plan import plan_spun_runners
from realizer.realize_spun_delegate import spun_span_notes
from theory.metre import bar_length

# The preset the hand-built spans plan under: the rotation, the upper runner opening on its third, the foundation on
# its root (the prelude's texture). A leaping-bass span plans under the praeludium's, whose voice-led entry chooses
# each whole runner-above bar's opening member (praeludium_figure_entry.md).
RUNNER_COMPANIONS: str = "runner_companions_2v"
LEAPING_BASS: str = "leaping_bass_2v"


def _trajectory_seats(figurations: list[FigurationSpec]) -> dict[int, BarSeat]:
    """Each spun bar's decision: its stamped trajectory target, the one seat, so no shift is admitted."""
    targets = figurations[0].gait_variant.register_targets
    bars = {bar for fg in figurations if fg.spun_cell is not None
            for bar in range(fg.start_bar, fg.start_bar + fg.bars)}
    return {bar: BarSeat(home=targets[bar - 1], seats=(targets[bar - 1],), chosen=targets[bar - 1]) for bar in bars}


def planned(*, figurations: list[FigurationSpec], grid: HarmonicGrid, scoring: Scoring, texture: str,
            metre: tuple[int, int] = (4, 4)) -> list[FigurationSpec]:
    """*figurations* after both fills, every span carrying the one door."""
    brief = replace(a_brief(metre=metre), texture=texture)
    runners = plan_spun_runners(figurations=figurations, harmonic_grid=grid, scoring=scoring, brief=brief,
                                seats=_trajectory_seats(figurations), breaths=())
    total = max(fg.start_bar + fg.bars - 1 for fg in figurations)
    plan = a_plan(figurations=runners, harmonic_grid=grid, total_bars=total, voice_count=len(scoring.assignments),
                  bar_length=bar_length(metre=metre))
    plan = replace(plan, register_frame=draw_frame(scoring=scoring, slice_name="preludes", total_bars=total, seed=1))
    return plan_spun_lines(plan=plan, scoring=scoring, brief=brief).figurations


def emitted(spec: FigurationSpec, *, grid: HarmonicGrid, scoring: Scoring,
            metre: tuple[int, int] = (4, 4)) -> list[Note]:
    """One planned span's spelled notes, as the delegate emits them."""
    return list(spun_span_notes(spec=spec, scoring=scoring, metre=metre, harmonic_grid=grid).notes)


def plan_and_emit(spec: FigurationSpec, *, grid: HarmonicGrid, scoring: Scoring, texture: str = RUNNER_COMPANIONS,
                  metre: tuple[int, int] = (4, 4)) -> list[Note]:
    """A lone hand-built span, planned and emitted."""
    (one,) = planned(figurations=[spec], grid=grid, scoring=scoring, texture=texture, metre=metre)
    return emitted(one, grid=grid, scoring=scoring, metre=metre)
