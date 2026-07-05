"""Tower-plan bridge for the FortspinnungModel registry wrapper.

The fortspinnung tower composes a full prelude as a self-contained
``list[PeriodEvent]`` + ``PlanStep`` stream (figuration/fortspinnung/
full_prelude.py), never through ``compose()``. This module is the model
layer's read-only bridge to it: it runs the tower once for a brief and exposes
the derived quantities the registry seams need -- the per-step onsets (from the
pure ``step_spans`` clock, prelude_planner_design.md), the per-step spans, and
the sounded end offset. Nothing here mutates the tower (A009 downward import,
composition_model -> fortspinnung); the run is deterministic (A005), so the
three seams that call it independently agree byte-for-byte.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import ResolvedBrief
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key, key_from_name
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.prelude import step_spans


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
    """Run the tower for ``brief`` -- the grand form in the brief's home key,
    tower defaults otherwise (byte-identical to the shipped prelude). Pure and
    deterministic, so plan_spine, build_sections and render_body each call it
    and get the same events, plan and timing."""
    home: Key = key_from_name(brief.home_key)
    # voiced=False (the strict 2-voice stream, the plan's byte-identity anchor):
    # the voiced=True spine packs a SUSTAINED DYAD into the bass (the 846 "latent
    # inner line"), so voice 1 sounds two pitches at once -- a THIRD contrapuntal
    # strand the shared strict-monophonic-voice checker (D008) rejects. That inner
    # line is a 3-voice object, which this 2-voice refactor defers (finding 0128);
    # the wrapper renders the clean 2-voice prelude.
    # bass_climax=True (fix A, prelude_refactor_plan.md S12): the interior bass
    # transfers down an octave across the climax build, widening the span toward
    # the dominant -- the audible predictability-defeating trajectory.
    events, plan, head, end = compose_full_prelude(home=home, voiced=False, bass_climax=True)
    spans: tuple[Fraction, ...] = step_spans(plan, head)
    onsets: list[Fraction] = []
    t: Fraction = Fraction(0)
    for s in spans:
        onsets.append(t)
        t += s
    return TowerRender(
        events=events, plan=plan, onsets=tuple(onsets), spans=spans, end=end,
    )
