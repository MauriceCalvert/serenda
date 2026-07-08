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

import math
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
from theory.metre import bar_length

# The fortspinnung genre's prelude recipes (forms.yaml), BOTH ear-approved
# equals (operator 2026-07-05: "all 3 are nice, i can't say X is better than
# Y"), so the SEED picks the form as well as the head -- seed variety reaches
# the harmonic gait (the per-leg motor), not just the melody (operator ruling:
# surface variety is not real variety). `seed % len(...)` is deterministic
# (A005) and keeps the canonical even seeds (42) on `concert`, so the approved
# fortspinnung_*_42 renders are unchanged. Both forms share the `concert`
# register and the tightening-swap climax leg; final_repeats=1 keeps the
# dominant climax approach short ("a bit long" at 2).
PRELUDE_FORMS: tuple[str, ...] = ("concert", "concert_step")
PRELUDE_FINAL_REPEATS: int = 1


def prelude_form(seed: int) -> str:
    """The form this ``seed`` composes: a deterministic, uniform pick over the
    ear-approved pool (even -> concert, odd -> concert_step today)."""
    return PRELUDE_FORMS[seed % len(PRELUDE_FORMS)]


def compose_tower(home: Key, seed: int) -> tuple[
    list[PeriodEvent], tuple[PlanStep, ...], HeadGesture, Fraction,
]:
    """The wrapper's one fortspinnung tower call -- kept in ONE place so
    render_tower and emergent_total_bars stay in sync. bass_climax (fix A) +
    applied (fix C) + voiced=False (2-voice, finding
    0128); the seed picks the FORM (prelude_form) and, within it, the
    gate-passing head -- a different seed is a different prelude, down to the
    harmonic gait of its legs."""
    return compose_full_prelude(
        home=home, voiced=False, bass_climax=True, applied=True,
        form=load_form(prelude_form(seed)), final_repeats=PRELUDE_FINAL_REPEATS,
        seed=seed)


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
    """Run the tower for ``brief`` (compose_tower) -- the prelude in the brief's
    home key, the seed picking the form AND the head. Deterministic per (home,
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


def emergent_total_bars(brief: ResolvedBrief) -> int:
    """The whole-bar count the spun tour occupies (rounded up) -- fortspinnung's
    OWN length, emergent from (home_key, seed). The model self-sizes to this and
    IGNORES any requested total_bars (operator ruling 2026-07-06: fortspinnung
    naturally has N bars; other genres use total_bars). One source: every seam
    (FortspinnungModel.resolve_total_bars, the plan_spine coverage assert) reads
    the same number, so the frame can never diverge from the tour it holds."""
    return math.ceil(render_tower(brief).end / bar_length(metre=brief.metre))
