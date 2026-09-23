# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""A solo line's ARCHITECTURE, instantiated in the piece's own key (see common.domain facade).

The architecture is bar count, metre, phases, key itinerary, pedal runs, the dominant block, the apex
and its climb, the close, and the harmonic devices (chains and period-2 runs, S8.11). Ruling R4
(`docs/Tier3_Design/cello_prelude.md` S8.2) took it whole from ONE drawn Bach piece; R10 retired that
draw (`cello_prelude_rules_layer.md` S12.1), and the compose path now SYNTHESISES it from the family's
promoted rules (`solo_line_rules_draw.composed_plan`), reading only the surface tables from the model
file in the piece's own metre. `ModelPlan` is that architecture in the drawn key -- the plan layer
(S8.10) -- carried on `FormalPlan.model_plan` so the walk, the line and the close read it instead of
drawing it again (A005). Its parts live in `domain_model_parts`, and the bass clock in `domain_clock` (M008).

Every part checks its own shape at construction and the aggregate checks how they fit, so a model file
that parses into a malformed architecture fails here, naming the part, rather than as a wrong bar deep
in a later layer.
"""
from dataclasses import dataclass

from common.domain_bass import PlanBass
from common.domain_clock import PlanClock
from common.domain_top import PlanTop
from common.domain_weave import PlanWeave
from common.domain_figure import PlanFigure
from common.domain_model_parts import (PlanApex, PlanBars, PlanClose, PlanDevice, PlanPedal,
                                       PlanPhase, PlanRegion, assert_tiles)

_TILE_ENDS = ("start", "end")


@dataclass(frozen=True)
class ModelPlan:
    """A piece's architecture in its own key -- taken from one model file, or SYNTHESISED from the
    family's rules (R10). It carries no transposition: a synthesised plan has no source tonic to
    have risen from (S6.3), and the model path folds its own rise into the pitches it reads, so this
    aggregate states only where the music IS. `block` indexes the dominant block in `pedals`, and
    `block_tile_end` says which end of the figure tile its pedal occupies (S2.10). `devices` are in
    bar order and may overlap where Bach's do (a chain inside a sequence shares its links).
    `phase_degrees` names, per arch type, the degrees a span of that type keeps to (S8.11), and is
    EMPTY where no measurement supplies it rather than guessed. `bass` is the model's own free bass,
    the counts its bass anchors are drawn with (S8.13); `top` the counts its upper strand is drawn with and
    the band between the two (S13); `figure` its own tiles, the vocabulary its line is drawn from (S8.14)."""
    model:          str
    metre:          tuple[int, int]
    bars:           int
    home_key:       str
    arch:           tuple[PlanBars, ...]
    phases:         tuple[PlanPhase, ...]
    regions:        tuple[PlanRegion, ...]
    pedals:         tuple[PlanPedal, ...]
    block:          int
    block_tile_end: str
    apex:           PlanApex
    close:          PlanClose
    devices:        tuple[PlanDevice, ...]
    phase_degrees:  tuple[tuple[str, tuple[str, ...]], ...]
    bass:           PlanBass
    top:            PlanTop
    clock:          PlanClock
    figure:         PlanFigure
    weave:          PlanWeave

    def __post_init__(self) -> None:
        for spans, what in ((self.arch, "arch"), (self.phases, "phases"), (self.regions, "key regions")):
            assert_tiles(spans=spans, bars=self.bars, what=what)
        assert all(p.last_bar <= self.bars for p in self.pedals + self.devices), (
            f"{self.model}: a pedal run or a device runs past the piece")
        assert 0 <= self.block < len(self.pedals) and self.pedals[self.block].block, (
            f"{self.model}: the dominant block must index a pedal BLOCK, got {self.block}")
        assert self.block_tile_end in _TILE_ENDS, f"block_tile_end {self.block_tile_end!r}"
        assert max(self.apex.bars) <= self.bars, f"{self.model}: the apex falls past the piece"
        assert self.close.last_bar == self.close.final_bar == self.bars, (
            f"{self.model}: the close must end the piece with its final chord, got {self.close}")
        assert list(self.devices) == sorted(self.devices, key=lambda d: (d.first_bar, d.last_bar)), (
            f"{self.model}: the devices must be in bar order")
        assert all(name in {a.name for a in self.arch} and degrees for name, degrees in self.phase_degrees), (
            f"{self.model}: phase_degrees {self.phase_degrees} must name the arch's own types, each with degrees")
