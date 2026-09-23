"""Assemble a `ModelPlan` from the RULES rather than from a named Bach file (R10 S9/S10 wiring).

    rules_plan(slice_name=..., seed=..., mode=..., home_key=..., key_path=..., metre=...,
               itinerary=..., layout=..., archetype=..., rules=..., model=...)

What the Form already reads is a `ModelPlan`, so this returns one -- S6.2's "a new builder returning
the same aggregate", which S6.4 found to be only half possible. It is now three quarters: the FORM
is the archetype's and the DEVICES are the device grammar's, and what remains borrowed from `model`
is the five surface tables plus three small per-piece facts (the close's final intervals, the apex's
climb, `block_tile_end`). Those are exactly S6.4's list minus `devices` and `phase_degrees`, and S4
and S5 are the work that finishes it.

THE REGIONS ARE TILED BEFORE THE PEDALS, because a block stands on a degree of the key it OPENS IN
and there is no such key until the regions exist.

THE ARCH IS THE ARCHETYPE'S PHASES COALESCED. The engine's coarse vocabulary is `opening`,
`excursion`, `home_stretch`, `pedal_block`, `close`, and the archetype's kinds map onto it directly
-- a travelling spin and a sequence are both an excursion, a home spin is a home stretch. Adjacent
phases of one arch type become one arch span.

WITH ONE CUT, AND IT IS THE MODEL'S OWN. The arch's `close` is where the final cadence ARRIVES
(`solo_line_walk_anchors`: the tonic on its first bar, the dominant on the bar before). A form that
closes over the dominant opens its closing phase on a dominant pedal, so calling that whole phase
the close narrows one bar to the tonic and to the dominant at once and the walk refuses. BWV 1007's
own model file makes exactly this cut -- one `dominant_pedal_to_close` phase carrying
`arch: [pedal_block, close]`, its arch rows splitting 37-41 from 42 -- so the closing phase is cut
where its pedal block ends and the tail is the close.
"""
from __future__ import annotations

import random

from common.domain import ModelPlan
from common.domain_archetype import (CLOSE, HOME_SPIN, OPENING, PEDAL, SEQUENCE, TRAVEL_SPIN,
                                     Archetype, ArchetypeLayout)
from common.domain_form_rules import FormRules
from common.domain_model_parts import (PlanApex, PlanBars, PlanClose, PlanPedal, PlanPhase,
                                       PlanRegion)
from composition_model import solo_line_plan_parts as part
from composition_model.solo_line_bass_grammar import model_bass, model_clock
from composition_model.solo_line_devices import draw_devices
from composition_model.solo_line_figure import model_figure
from composition_model.solo_line_rules_parts import regions
from composition_model.solo_line_rules_pedals import pedals
from composition_model.solo_line_top_grammar import model_top
from composition_model.solo_line_walk_anchors import pinned_bars
from composition_model.solo_line_weave_grammar import model_weave

# The archetype's phase kinds, mapped onto the engine's coarse arch vocabulary.
_PEDAL_BLOCK: str = "pedal_block"
_ARCH: dict[str, str] = {OPENING: "opening", TRAVEL_SPIN: "excursion", SEQUENCE: "excursion",
                         HOME_SPIN: "home_stretch", PEDAL: _PEDAL_BLOCK, CLOSE: "close"}
# This plan's own RNG stream, kept apart from the archetype's and the synthesis's.
_PLAN_RNG_SALT = 5519


def _coarse(*, layout: ArchetypeLayout, spans: tuple[PlanRegion, ...],
            block: PlanPedal) -> list[tuple[str, int, int]]:
    """The coarse spans before they are coalesced: every phase by its TONAL ROLE, with the
    home-dominant BLOCK overlaid wherever it actually sits."""
    found = [(_role(phase=phase, spans=spans), phase.first_bar, phase.last_bar)
             for phase in layout.phases]
    assert block.last_bar < layout.bars, (
        f"the home-dominant block runs to bar {block.last_bar} of {layout.bars}, leaving the arch no "
        f"close for the cadence to arrive on")
    out: list[tuple[str, int, int]] = []
    for name, first, last in found:
        for cut in ((name, first, min(last, block.first_bar - 1)),
                    (_PEDAL_BLOCK, max(first, block.first_bar), min(last, block.last_bar)),
                    (name, max(first, block.last_bar + 1), last)):
            if cut[1] <= cut[2]:
                out.append(cut)
    return out


def _role(*, phase, spans: tuple[PlanRegion, ...]) -> str:
    """One phase's coarse type. A PEDAL phase is NOT `pedal_block` -- it takes its tonal role.

    Both model files say so and neither is ambiguous: BWV 1007's own `pedal_on_I` (bars 16-18) and
    its `upper_reiterated_pedal_on_II` (31-36) carry arch `home_stretch`, and the ONLY span either
    file names `pedal_block` is the home-dominant block itself. Reading the phase KIND as the arch
    type instead put `pedal_block` where no pedal was, and `line_cells.yaml`'s `pedal_block` entries
    are the leap-heavy arpeggiation Bach writes OVER a pedal -- 47 of that cell's 57 shapes are one
    of two leaping four-note figures. Handing that vocabulary to a narrow window with no pedal under
    it is a window the family cannot fill."""
    if phase.kind != PEDAL:
        return _ARCH[phase.kind]
    home = spans[0].degree
    return _ARCH[HOME_SPIN] if _degree_at(spans=spans, bar=phase.first_bar) == home \
        else _ARCH[TRAVEL_SPIN]


def _degree_at(*, spans: tuple[PlanRegion, ...], bar: int) -> str:
    return next(region.degree for region in spans if region.first_bar <= bar <= region.last_bar)


def _arch(*, layout: ArchetypeLayout, spans: tuple[PlanRegion, ...],
          block: PlanPedal) -> tuple[PlanBars, ...]:
    """Adjacent spans of one coarse type become one arch span."""
    out: list[PlanBars] = []
    for name, first, last in _coarse(layout=layout, spans=spans, block=block):
        if out and out[-1].name == name:
            out[-1] = PlanBars(name=name, first_bar=out[-1].first_bar, last_bar=last)
            continue
        out.append(PlanBars(name=name, first_bar=first, last_bar=last))
    return tuple(out)


def _phases(*, layout: ArchetypeLayout, spans: tuple[PlanRegion, ...]) -> tuple[PlanPhase, ...]:
    return tuple(PlanPhase(name=phase.kind, first_bar=phase.first_bar, last_bar=phase.last_bar,
                           arch=(_role(phase=phase, spans=spans),))
                 for phase in layout.phases)


def _apex(*, block, where: str) -> PlanApex:
    """The apex BAR, inside the dominant pedal -- the law places it, nothing draws it. Its pitch is its
    chord's, read once the walk has one (`solo_line_windows.apex_seat`)."""
    return PlanApex(bars=(block.first_bar,),
                    climb=part.need({"climb": "step"}, "climb", str, where),
                    climb_start_bar=max(1, block.first_bar - 1), climb_semitones=1, climb_bars=1)


def _close(*, layout: ArchetypeLayout, model: dict, where: str) -> PlanClose:
    """The closing phase, with the final chord's intervals still the model's (S6.4's residue)."""
    borrowed = part.close(model, where)
    return PlanClose(first_bar=layout.phases[-1].first_bar, last_bar=layout.bars,
                     final_bar=layout.bars, final_intervals=borrowed.final_intervals)


def rules_plan(*, slice_name: str, seed: int, mode: str, home_key: str, key_path: list[str],
               metre: tuple[int, int], itinerary: tuple[str, ...], layout: ArchetypeLayout,
               archetype: Archetype, rules: FormRules, model: dict) -> ModelPlan:
    """The drawn archetype in the drawn key, with the surface still read from `model`."""
    assert archetype.name == layout.archetype, (
        f"the layout realises {layout.archetype} and the shape handed in is {archetype.name}")
    where = f"archetype:{layout.archetype}#{slice_name},seed={seed},{mode}"
    rng = random.Random(seed + _PLAN_RNG_SALT)
    spans = regions(rng=rng, rules=rules, itinerary=itinerary, key_path=key_path, bars=layout.bars)
    blocks, block = pedals(rng=rng, rules=rules, archetype=archetype, layout=layout, spans=spans,
                           home_key=home_key, bars=layout.bars)
    # The ARCH and the PEDALS are built before the devices because a run may not be seated across a
    # bar whose root they have already decided -- `solo_line_walk_anchors.pinned_bars` is the one
    # authority for which bars those are, and reading it is what stops the walk refusing the piece.
    arch = _arch(layout=layout, spans=spans, block=blocks[block])
    return ModelPlan(
        model=where, metre=tuple(metre), bars=layout.bars, home_key=home_key,
        arch=arch,
        phases=_phases(layout=layout, spans=spans),
        regions=spans,
        pedals=blocks, block=block, block_tile_end=part.block(model, part.pedals(model, 0, where),
                                                              where)[1],
        apex=_apex(block=blocks[block], where=where),
        close=_close(layout=layout, model=model, where=where),
        devices=draw_devices(rng=rng, slice_name=slice_name, archetype=layout.archetype,
                             regions=spans,
                             pinned=pinned_bars(arch=arch, pedals=blocks, block=block,
                                                bars=layout.bars)),
        # NO phase_degrees. It narrows which roots an arch span admits, S6.4 records that it has no
        # piece-free source, and the two the first build stated were a guess: `close: (I,)` holds a
        # whole 8-10 bar closing phase on the tonic chord, which BWV 1009's own close does not do
        # (I 0.75, III 0.125, IV 0.125). The cadence anchors already fix what matters -- the tonic
        # on the close's first bar and on the last, the dominant before it and over the block.
        phase_degrees=(),
        bass=model_bass(model=model, where=where), top=model_top(model=model, where=where),
        clock=model_clock(model=model, where=where), figure=model_figure(model=model, where=where),
        weave=model_weave(model=model, where=where))


