"""Tower-plan bridge for the FortspinnungModel registry wrapper.

The fortspinnung tower composes a full prelude as a self-contained
``list[PeriodEvent]`` + ``PlanStep`` stream (figuration/fortspinnung/), now split
into a cheap PLAN phase (``plan_full_prelude`` -> ``TowerPlan``) and a RENDER phase
(``render_full_prelude``). This module is the model layer's bridge to it: it PLANS
the tower for a brief -- deterministic per (home, seed), A005 -- and exposes the
plan to the registry seams, which read the length, key journey and modulating grid
off it; only ``render_body`` renders notes (``render_tower_notes``). Nothing here
mutates the tower (A009 downward import, composition_model -> figuration). The plan
is cheap, so the three planning seams recompute it (like RitornelloModel) rather
than reverse-engineering it from a render -- planning precedes rendering (A008).
"""

import math
from fractions import Fraction

from common.domain import ResolvedBrief
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.full_prelude import plan_full_prelude
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key, key_from_name
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.tower import TowerPlan, render_full_prelude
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


def _plan(home: Key, seed: int, bass_idiom: str = "none") -> TowerPlan:
    """The wrapper's one fortspinnung PLAN call -- kept in ONE place so plan_tower,
    compose_tower and emergent_total_bars stay in sync. bass_climax (fix A) +
    applied (fix C) + voiced=False (2-voice, finding 0128); the seed picks the FORM
    (prelude_form) and, within it, the gate-passing head -- a different seed is a
    different prelude, down to the harmonic gait of its legs. ``bass_idiom``
    (default "none" = byte-identical) threads the Rameau pedal_leap low carrier.
    No render."""
    return plan_full_prelude(
        home=home, voiced=False, bass_climax=True, applied=True,
        form=load_form(prelude_form(seed)), final_repeats=PRELUDE_FINAL_REPEATS,
        seed=seed, bass_idiom=bass_idiom)


def plan_tower(brief: ResolvedBrief) -> TowerPlan:
    """Plan the tower for ``brief`` (no note render) -- the prelude in the brief's
    home key, the seed picking the form AND the head. Deterministic per (home,
    seed), so plan_spine, build_sections and render_body each call it and get the
    same plan, timing and grid; only render_body then renders (render_tower_notes).
    ``brief.bass_idiom`` threads the Rameau pedal_leap low carrier ("none" =
    byte-identical)."""
    return _plan(key_from_name(brief.home_key), brief.seed, brief.bass_idiom)


def render_tower_notes(tp: TowerPlan) -> list[PeriodEvent]:
    """The tower's events for a planned ``tp`` -- the SINGLE note render, called
    only by render_body. The pitches/onsets/durations/voices are the tower's
    verbatim (byte-for-byte); the grid is not consulted here."""
    return render_full_prelude(tp)


def compose_tower(home: Key, seed: int) -> tuple[
    list[PeriodEvent], tuple[PlanStep, ...], HeadGesture, Fraction,
]:
    """Plan AND render the tower in one call: (events, plan, head, end). The bridge
    seams no longer use this (they plan cheaply and render only in render_body); it
    is the one-shot convenience the audition / leg-engine tests compare against."""
    tp: TowerPlan = _plan(home, seed)
    return render_full_prelude(tp), tp.plan, tp.head, tp.end


def emergent_total_bars(brief: ResolvedBrief) -> int:
    """The whole-bar count the spun tour occupies (rounded up) -- fortspinnung's
    OWN length, emergent from (home_key, seed), read off the PLAN (no render). The
    model self-sizes to this and IGNORES any requested total_bars (operator ruling
    2026-07-06: fortspinnung naturally has N bars; other genres use total_bars). One
    source: every seam (FortspinnungModel.resolve_total_bars, the plan_spine
    coverage assert) reads the same number, so the frame can never diverge from the
    tour it holds."""
    return math.ceil(plan_tower(brief).end / bar_length(metre=brief.metre))
