"""Tower-plan bridge for the FortspinnungModel registry wrapper.

The fortspinnung tower composes a full prelude as a self-contained
``list[PeriodEvent]`` + ``PlanStep`` stream (figuration/fortspinnung/
full_prelude.py), never through ``compose()``. This module is the model
layer's read-only bridge to it: it runs the tower once for a brief and exposes
the derived quantities the registry seams need -- the per-step onsets (from the
pure ``step_spans`` clock, prelude_planner_design.md), the per-step spans, and
the sounded end offset. Nothing here mutates the tower (A009 downward import,
composition_model -> fortspinnung); the run is deterministic per (home, seed)
(A005), so the three seams that call it independently agree.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import ResolvedBrief
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key, key_from_name
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.prelude import step_spans

# The fortspinnung genre's prelude recipe (forms.yaml; operator ruling 2026-07-05):
# the `concert` register (soprano ~ C4-C6, bass ~ E2-B3 as soft targets), the
# tightening-swap climax leg. final_repeats=1 keeps the dominant climax approach a
# little shorter ("a bit long" at 2). The engine re-gates the head per seed.
PRELUDE_FORM: str = "concert"
PRELUDE_FINAL_REPEATS: int = 1


def compose_tower(home: Key, seed: int) -> tuple[
    list[PeriodEvent], tuple[PlanStep, ...], HeadGesture, Fraction,
]:
    """The wrapper's one fortspinnung tower call -- kept in ONE place so
    render_tower and the total_bars pre-compute (fortspinnung_compose) stay in
    sync. bass_climax (fix A) + applied (fix C) + voiced=False (2-voice, finding
    0128); the ``concert`` form carries the register and the tightening-swap
    climax; the seed picks among the gate-passing heads (a different seed is a
    different prelude)."""
    return compose_full_prelude(
        home=home, voiced=False, bass_climax=True, applied=True,
        form=load_form(PRELUDE_FORM), final_repeats=PRELUDE_FINAL_REPEATS, seed=seed)


@dataclass(frozen=True)
class TowerRender:
    """One deterministic run of the fortspinnung tower for a brief: its events,
    the PlanStep stream, and the per-step timing derived from step_spans (the
    one clock the executor and any window analysis share)."""

    events: list[PeriodEvent]
    plan: tuple[PlanStep, ...]
    onsets: tuple[Fraction, ...]     # whole-note start offset of each PlanStep
    spans: tuple[Fraction, ...]      # whole-note span of each PlanStep
    end: Fraction                    # offset just past the final close


def render_tower(brief: ResolvedBrief) -> TowerRender:
    """Run the tower for ``brief`` (compose_tower) -- the concert-form prelude in
    the brief's home key, the seed picking the head. Deterministic per (home,
    seed), so plan_spine, build_sections and render_body each call it and get the
    same events, plan and timing; a different seed is a different prelude."""
    events, plan, head, end = compose_tower(key_from_name(brief.home_key), brief.seed)
    spans: tuple[Fraction, ...] = step_spans(plan, head)
    onsets: list[Fraction] = []
    t: Fraction = Fraction(0)
    for s in spans:
        onsets.append(t)
        t += s
    return TowerRender(
        events=events, plan=plan, onsets=tuple(onsets), spans=spans, end=end,
    )
