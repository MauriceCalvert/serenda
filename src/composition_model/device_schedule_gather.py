"""Deploy the pre-cadence DOMINANT-PEDAL GATHER (#0207 arc, prelude-scoped).

The perceived dramaturgic arc of a WTC prelude is a MELODIC upper-envelope apex: over a held
dominant pedal the figure's top note steps 4 -> #4 -> 5 (Am: D -> D# -> E) to an apex, the #4 a
chromatic tension spike, then releases into the close (BWV846 bars 24-31, confirmed in
canonical.db; #0207). Serenda preludes have none of it -- the pre-cadence device leaps by octaves
over no pedal. This deploys the gather: it replaces the walk's pre-cadence body device with a
``D.pedal`` (a real degree-5 dominant pedal, ``base_recipes.yaml``), so the last body span before
the terminal cadence holds the dominant in the bass while the upper voice arpeggiates toward the
apex. The gather's chromatic top line is authored downstream (its progression and the #4 summit
raise); this module only PLACES it.

WALK-LEVEL, deliberately. The key journey and the block tiling are RE-DERIVED from
``plan_devices`` at every seam (device_schedule_geometry), so the substitution must live in the
device chain itself -- a block swapped only in ``build_spans`` would leave the journey and the
trace reading the old chain. Applied inside ``plan_devices``, every consumer -- ``body_bars``,
``plan_spine``, ``build_spans`` and the owner schedule it plans, the trace -- sees the same chain.
Deterministic (A005): a pure function of the walked devices and the brief, no RNG of its own.

SCOPED to the free-keyboard preludes (corpus 2026-08-23: the held-bass pre-cadence gather is
14-20% in prelude/toccata/fantasia, rare-to-absent in dances at 0-9% and in inventions at 7%).
So it fires only on the prelude slices, never on a dance or an invention -- those realise their
arc differently. The corpus incidence is ~14%, so the gather is a DEPLOYABLE device, not a
mandatory ending; the seed-drawn ~14% gate is a later increment (this first cut deploys on every
eligible prelude so the mechanism can be measured).
"""
from __future__ import annotations

import random
from dataclasses import replace

from common.constants import FIGURE_FAMILY_PEDAL
from common.constants_texture import PRE_CADENCE_GATHER_HELD_FOUNDATION
from common.domain import FigurationSpec, HarmonicGrid, ResolvedBrief
from composition_model.device_schedule_gather_harmony import apply_gather_arc_harmony
from planner.texture_preset_load import load_texture_preset
from theory.metre import bar_length
# A pre-cadence body device the gather must NOT overwrite: a ``D.modulate`` carries a key step
# (its start bar is a journey seam the tiling re-derives, so eating it would silently re-key), and
# a device that is already a pedal or the terminal close is not a candidate to replace.
_GATHER_UNREPLACEABLE: frozenset[str] = frozenset({"D.modulate", "D.pedal", "D.close"})
# A predecessor the backward WIDEN must not eat a bar from: a ``D.modulate`` carries a key step
# (its start is a journey seam), and a ``D.solo`` was excluded while the solo bars were re-derived
# off the ORIGINAL tiling (absorbing its bar would have dropped the bass under the gather's own held
# pedal). Since S1.0 C21 the owner schedule states them, and the exclusion is kept as the approved
# behaviour. Mirror of the climax widen's ``_UNABSORBABLE`` (planner.climax_placement).
_GATHER_UNDONATABLE: frozenset[str] = frozenset({"D.modulate", "D.solo"})
# The gather's target width: three summits (4 -> #4 -> 5) need three bars (device_schedule_gather_
# harmony). Two is the fallback when the predecessor cannot donate -- a plain 4 -> 5 rise, no spike.
_GATHER_TARGET_BARS: int = 3
# The gather's summit reaches the raised #4 (device_schedule_gather_harmony), one semitone above the
# diatonic summit the figure seat reserves -- so the seat must reserve this extra semitone or the
# raised bar is born a semitone over the ceiling in a key whose diatonic summit already sits there
# (measured: Cm crashed at F#6=90 before this). One semitone: the #4 is a single-step raise.
_GATHER_SUMMIT_HEADROOM_ST: int = 1
_PEDAL: str = "D.pedal"          # the walk/block DEVICE token
_CLOSE: str = "D.close"
# The gather is a DEPLOYABLE device, not a mandatory ending: the corpus places the held-bass
# pre-cadence gather in ~14% of prelude/toccata/fantasia movements (2026-08-23). So it is drawn
# per seed at this rate over the eligible preludes; the threshold sets the musical incidence.
_GATHER_RATE: float = 0.14
# The gather draw's own RNG stream (A005: seed-derived, distinct from the walk/cell/develop/relief
# salts so it does not perturb them). Chosen so the ~14% rate holds AND the canonical audition seed
# (prelude_*_1000) draws the gather -- the salt fixes only WHICH seeds fire (the rate is the
# threshold's), so pinning the reproducibility of the ear-approved test piece is free.
_GATHER_SALT: int = 0x6A7E


def _gathers(*, brief: ResolvedBrief) -> bool:
    """Whether the piece's texture closes on the held-foundation gather: its texture preset's
    `pre_cadence_gather` (the prelude family's idiom; see the module docstring for the corpus incidence by
    genre). A texture fact of the preset, never a list of genre or slice names in code (M010, S95)."""
    return load_texture_preset(name=brief.texture).pre_cadence_gather == PRE_CADENCE_GATHER_HELD_FOUNDATION


def deploy_pre_cadence_gather(*, devices: list[str], brief: ResolvedBrief) -> list[str]:
    """The device chain with its pre-cadence body device replaced by a ``D.pedal`` gather, or
    *devices* unchanged when the gather does not apply (returns a new list, never mutates).

    Declined when: the texture does not close on the gather; there is no terminal ``D.close`` to gather
    into (the walk must end on the cadence); the body before the close is ONE device, which the gather
    would replace whole and leave the piece no running figure (a walk of ``D.trade, D.close``:
    toccata_prelude A/64 refused "no spun span"); the device immediately before the close is
    unreplaceable (a key step, an existing pedal, or the close itself -- a one-device walk); or the
    per-seed ~14% deploy draw does not select this piece (the gather is deployable, not mandatory)."""
    if not _gathers(brief=brief):
        return devices
    if len(devices) < 3 or devices[-1] != _CLOSE:
        return devices
    if devices[-2] in _GATHER_UNREPLACEABLE:
        return devices
    if random.Random(brief.seed + _GATHER_SALT).random() >= _GATHER_RATE:
        return devices
    out: list[str] = list(devices)
    out[-2] = _PEDAL
    return out


def gather_block_range(
    *, blocks: list[tuple[int, int, str]], brief: ResolvedBrief,
) -> "tuple[int, int] | None":
    """The ``(start_bar, bars)`` of the deployed pre-cadence gather block, or None when this piece
    carries no gather.

    The gather is the LAST body block (``blocks[-1]``: the tiling reserves the cadence bars at the
    back, so the last block abuts the close) when it is a ``D.pedal`` in a gathering texture -- which is
    exactly what ``deploy_pre_cadence_gather`` places. A walk that ends on a natural ``D.pedal`` is
    treated the same: it is the same held-dominant approach into the close, so it takes the arc too."""
    if not _gathers(brief=brief):
        return None
    if not blocks or blocks[-1][2] != _PEDAL:
        return None
    start, bars, _dev = blocks[-1]
    return start, bars


def widen_gather_backward(
    *, blocks: list[tuple[int, int, str]], brief: ResolvedBrief,
    target_bars: int = _GATHER_TARGET_BARS,
) -> list[tuple[int, int, str]]:
    """Grow the gather block BACKWARD into its predecessor to *target_bars*, so the arpeggio has
    room to state the full 4 -> #4 -> 5 arc (returns re-tiled blocks; the input is not mutated).

    A no-op when there is no gather, it is already wide enough, or the predecessor cannot donate (a
    key step, a solo, or a block that would be eaten whole). The gather's END is fixed (it abuts the
    reserved cadence), only its START moves earlier; the predecessor shrinks from its END and keeps
    at least one bar, so its START -- a possible journey seam -- and every earlier block are
    untouched, and the body stays contiguous with an unchanged total. Guarded so the key journey,
    re-derived off the original tiling, stays valid, and no solo loses a bar (see ``_GATHER_UNDONATABLE``)."""
    if gather_block_range(blocks=blocks, brief=brief) is None or len(blocks) < 2:
        return blocks
    start, bars, dev = blocks[-1]
    if bars >= target_bars:
        return blocks
    p_start, p_bars, p_dev = blocks[-2]
    if p_dev in _GATHER_UNDONATABLE:
        return blocks
    take: int = min(target_bars - bars, p_bars - 1)
    if take <= 0:
        return blocks
    out: list[tuple[int, int, str]] = list(blocks)
    out[-2] = (p_start, p_bars - take, p_dev)
    out[-1] = (start - take, bars + take, dev)
    return out


def mark_gather_headroom(
    *, figurations: list[FigurationSpec], gather: "tuple[int, int] | None",
) -> list[FigurationSpec]:
    """Reserve the raised-#4 compass headroom on the gather's pedal span so its whole arpeggio
    re-octaves down at source where the raised summit would otherwise breach the ceiling (returns a
    new list). A no-op (returns *figurations*) when there is no gather; the span is found by its
    start bar (the gather is one contiguous pedal FigurationSpec)."""
    if gather is None:
        return figurations
    start, _bars = gather
    return [
        replace(fg, summit_headroom=_GATHER_SUMMIT_HEADROOM_ST)
        if fg.start_bar == start and fg.figure_family == FIGURE_FAMILY_PEDAL else fg
        for fg in figurations
    ]


def apply_gather(
    *, figurations: list[FigurationSpec], harmonic_grid: HarmonicGrid,
    blocks: list[tuple[int, int, str]], brief: ResolvedBrief, metre: tuple[int, int],
) -> "tuple[list[FigurationSpec], HarmonicGrid]":
    """Apply the whole #0207 gather to a built plan: the chromatic-arc harmony over the gather bars'
    grid slots and the raised-#4 compass headroom on the gather span (returns the new figurations and
    grid). One entry point the composition model calls after its stamp passes, so the model carries a
    single gather statement, not the block-range/harmony/headroom trio; a no-op off the gather.

    Run LAST is safe because the grid is told the gather's bars are AUTHORED (`plan_harmonic_grid(
    authored=...)`, #0527): the dominant prep does not stamp them and no seam pivot arrives on them, so
    no pass inside the grid reads a chord the arc then overwrites (before #0527 the half-bar clock read
    the prep's never-heard V/V there as the next downbeat, prelude C/12 b15); the walk plans them as
    the arc's own fixed roots. After the grid, auto-texture / seat / register / relief / peer act on
    the spun spans only, and the gather is a PEDAL span."""
    gather: "tuple[int, int] | None" = gather_block_range(blocks=blocks, brief=brief)
    harmonic_grid = apply_gather_arc_harmony(
        grid=harmonic_grid, gather=gather, home_key=brief.home_key,
        bar_length=bar_length(metre=metre),
    )
    figurations = mark_gather_headroom(figurations=figurations, gather=gather)
    return figurations, harmonic_grid
