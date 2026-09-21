"""Assemble a `ModelPlan` from the RULES rather than from a named Bach file (R10 S9/S10 wiring).

    rules_plan(slice_name=..., seed=..., mode=..., home_key=..., key_path=..., metre=..., model=...)

What the Form already reads is a `ModelPlan`, so this returns one -- S6.2's "a new builder returning
the same aggregate", which S6.4 found to be only half possible. It is now three quarters: the FORM
is the archetype's and the DEVICES are the device grammar's, and what remains borrowed from `model`
is the five surface tables plus three small per-piece facts (the close's final intervals, the apex's
climb, `block_tile_end`). Those are exactly S6.4's list minus `devices` and `phase_degrees`, and S4
and S5 are the work that finishes it.

THE ARCH IS THE ARCHETYPE'S PHASES COALESCED. The engine's coarse vocabulary is `opening`,
`excursion`, `home_stretch`, `pedal_block`, `close`, and the archetype's kinds map onto it directly
-- a travelling spin and a sequence are both an excursion, a home spin is a home stretch. Adjacent
phases of one arch type become one arch span, which is what makes `phase_degrees` still resolve.
"""
from __future__ import annotations

import random

from common.domain import ModelPlan
from common.domain_archetype import (CLOSE, HOME_SPIN, OPENING, PEDAL, SEQUENCE, TRAVEL_SPIN,
                                     ArchetypeLayout)
from common.domain_form_rules import FormRules
from common.domain_model_parts import PlanApex, PlanBars, PlanClose, PlanPhase
from composition_model import solo_line_plan_parts as part
from composition_model.solo_line_bass_grammar import model_bass, model_clock
from composition_model.solo_line_devices import draw_devices
from composition_model.solo_line_figure import model_figure
from composition_model.solo_line_rules_parts import pedals, regions
from composition_model.solo_line_top_grammar import model_top
from composition_model.solo_line_weave_grammar import model_weave

# The archetype's phase kinds, mapped onto the engine's coarse arch vocabulary.
_ARCH: dict[str, str] = {OPENING: "opening", TRAVEL_SPIN: "excursion", SEQUENCE: "excursion",
                         HOME_SPIN: "home_stretch", PEDAL: "pedal_block", CLOSE: "close"}
# This plan's own RNG stream, kept apart from the archetype's and the synthesis's.
_PLAN_RNG_SALT = 5519


def _arch(*, layout: ArchetypeLayout) -> tuple[PlanBars, ...]:
    """Adjacent phases of one coarse type become one arch span."""
    spans: list[PlanBars] = []
    for phase in layout.phases:
        name = _ARCH[phase.kind]
        if spans and spans[-1].name == name:
            spans[-1] = PlanBars(name=name, first_bar=spans[-1].first_bar, last_bar=phase.last_bar)
            continue
        spans.append(PlanBars(name=name, first_bar=phase.first_bar, last_bar=phase.last_bar))
    return tuple(spans)


def _phases(*, layout: ArchetypeLayout) -> tuple[PlanPhase, ...]:
    return tuple(PlanPhase(name=phase.kind, first_bar=phase.first_bar, last_bar=phase.last_bar,
                           arch=(_ARCH[phase.kind],))
                 for phase in layout.phases)


def _apex(*, rules: FormRules, block, where: str) -> PlanApex:
    """The ceiling pitch, sounding inside the dominant pedal -- the law places it, nothing draws it."""
    return PlanApex(pitch_class=rules.apex_midi % 12,  # lawcheck: L028 pitch-class fold
                    model_midi=rules.apex_midi, bars=(block.first_bar,),
                    climb=part.need({"climb": "step"}, "climb", str, where),
                    climb_start_bar=max(1, block.first_bar - 1), climb_semitones=1, climb_bars=1)


def _close(*, layout: ArchetypeLayout, model: dict, where: str) -> PlanClose:
    """The closing phase, with the final chord's intervals still the model's (S6.4's residue)."""
    borrowed = part.close(model, where)
    return PlanClose(first_bar=layout.phases[-1].first_bar, last_bar=layout.bars,
                     final_bar=layout.bars, final_intervals=borrowed.final_intervals)


def rules_plan(*, slice_name: str, seed: int, mode: str, home_key: str, key_path: list[str],
               metre: tuple[int, int], itinerary: tuple[str, ...], layout: ArchetypeLayout,
               rules: FormRules, model: dict) -> ModelPlan:
    """The drawn archetype in the drawn key, with the surface still read from `model`."""
    where = f"archetype:{layout.archetype}#{slice_name},seed={seed},{mode}"
    rng = random.Random(seed + _PLAN_RNG_SALT)
    blocks, block = pedals(rng=rng, rules=rules, layout=layout, bars=layout.bars)
    spans = regions(rng=rng, rules=rules, itinerary=itinerary, key_path=key_path, bars=layout.bars)
    return ModelPlan(
        model=where, metre=tuple(metre), bars=layout.bars, home_key=home_key, transpose=0,
        arch=_arch(layout=layout), phases=_phases(layout=layout),
        regions=spans,
        pedals=blocks, block=block, block_tile_end=part.block(model, part.pedals(model, 0, where),
                                                              where)[1],
        apex=_apex(rules=rules, block=blocks[block], where=where),
        close=_close(layout=layout, model=model, where=where),
        devices=draw_devices(rng=rng, slice_name=slice_name, archetype=layout.archetype,
                             regions=spans),
        phase_degrees=_phase_degrees(layout=layout),
        bass=model_bass(model=model, where=where), top=model_top(model=model, where=where),
        clock=model_clock(model=model, where=where), figure=model_figure(model=model, where=where),
        weave=model_weave(model=model, where=where))


def _phase_degrees(*, layout: ArchetypeLayout) -> tuple[tuple[str, tuple[str, ...]], ...]:
    """Which degrees each coarse span keeps to. The pedal block stands on the dominant, the close on
    the tonic -- both already laws (S3.1), so neither is drawn."""
    present = {_ARCH[phase.kind] for phase in layout.phases}
    stated = {"pedal_block": ("V", "I"), "close": ("I",)}
    return tuple((name, degrees) for name, degrees in sorted(stated.items()) if name in present)
