"""The realizer driver -- one FigurationSpec span (recipe_driven_realizer.md S4.6).

`realize_span` is the `render_body` seam replacement for one VM-eligible span. Phase 1 realizes the
pedal-GATHER: the upper voice runs `F.arpeggio` (broken_chord) tiled to the bar budget over a held
pedal DRONE in the low voice; both voices are spelled ONCE per span (A007) and the opening is
seam-vetoed against the prior VM span's close. It drives the correct law-checked layers verbatim
(span_roles, _bar_base_positions, key_pos_midi, pedal_midi, spell_and_emit, find_pair_parallels)
and makes ONLY the middle: which notes, at which values, in which shape.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from figuration._emit import RawVoices
from figuration._skeleton import key_pos_midi, pedal_midi
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, _bar_base_positions, span_roles
from tracer import NULL_TRACER, Tracer

from realizer.realize_broken_chord import cadence_arch
from realizer.realize_companion import drone_bar
from realizer.realize_context import Locus, RealizeCtx, RealizeRoles
from realizer.realize_contract import assert_run_realizes
from realizer.realize_emit import emit_span
from realizer.realize_pack import pack_runs
from realizer.realize_plan import ResolvedPlan, SpanRecipe
from realizer.realize_recipe import MinedFigureRecipe
from realizer.realize_seam import SpanCarry, next_carry, seam_faults
from realizer.realize_table import realize_figure

_LOG = logging.getLogger(__name__)
# The figure's register reservation. Must cover the broken_chord CASCADE's top rung (cascade window
# 3 + max arpeggio run 4 -> rung 5 -> offset 11); 12 keeps a margin. Above the legacy family std (9)
# so the climbing gather does not overflow the instrument (assert_in_range is the net).
_MAX_OFFSET: int = 12


def _is_minor(key: str) -> bool:
    """A minor key is a lowercase root + 'm' (CLAUDE.md notation). Inert in v1 (S2.3)."""
    return key.endswith("m")


@dataclass(frozen=True)
class _SpanCtx:
    """Per-span invariants, built once so the bar loop stays small (M001/M008)."""
    spec: FigurationSpec
    recipe_bars: SpanRecipe
    scoring: Scoring
    bar_length: Fraction
    metre: tuple[int, int]
    harmonic_grid: HarmonicGrid
    roles: SpanRoles
    realize_roles: RealizeRoles
    locus: Locus
    recipes: dict[str, MinedFigureRecipe]
    pedal_pitch: int


def _build_span_ctx(
    *, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring,
    bar_length: Fraction, metre: tuple[int, int], harmonic_grid: HarmonicGrid,
) -> _SpanCtx:
    """Resolve the span's register roles, drone pitch and position axes once."""
    sr = resolved.span_recipes[spec.start_bar]
    roles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    runner_inst = scoring.assignments[roles.fig_voice]
    holder_inst = scoring.assignments[roles.walk_voice]
    realize_roles = RealizeRoles(
        pos_midi=key_pos_midi(key=spec.from_key), inst_low=runner_inst.sounding_low,
        inst_high=runner_inst.sounding_high, runner_voice=roles.fig_voice,
        holder_voice=roles.walk_voice, lead_is_upper=roles.fig_is_upper,
    )
    pedal_pitch = pedal_midi(
        key=spec.from_key, degree=spec.pedal_degree, target_midi=roles.walk_target,
        inst_low=holder_inst.sounding_low, inst_high=holder_inst.sounding_high,
    )
    locus = Locus(
        phrase_index=sr.phrase_index, segment=sr.segment, span_start_bar=sr.span_start_bar,
        base_subdivision=sr.base_subdivision, is_minor=_is_minor(spec.from_key),
    )
    return _SpanCtx(
        spec=spec, recipe_bars=sr, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, roles=roles, realize_roles=realize_roles, locus=locus,
        recipes=resolved.recipes, pedal_pitch=pedal_pitch,
    )


def _realize_bar(*, sc: _SpanCtx, bar: int, bar_idx: int, run_ordinal: int) -> tuple[list, list, int]:
    """One bar: the runner's tiled figuration (contract-checked) + the drone holder bar."""
    bar_start = (bar - 1) * sc.bar_length
    bar_end = bar * sc.bar_length
    slot, fig_base_pos, _walk = _bar_base_positions(
        bar=bar, roles=sc.roles, scoring=sc.scoring, bar_length=sc.bar_length,
        harmonic_grid=sc.harmonic_grid, frame_key=sc.spec.from_key, max_offset=_MAX_OFFSET,
    )
    recipe = sc.recipes[sc.recipe_bars.figure_bars[bar_idx]]
    drive = bar_idx == sc.spec.bars - 1        # the gather's final bar drives into the close (16ths)
    ctx = RealizeCtx(
        recipe=recipe, slot=slot, bar_start=bar_start, bar_end=bar_end, metre=sc.metre,
        frame_key=sc.spec.from_key, locus=sc.locus, roles=sc.realize_roles,
        fig_base_pos=fig_base_pos, run_ordinal0=run_ordinal, bar_ordinal0=run_ordinal,
        drive_to_finest=drive,
    )
    if drive and recipe.realize == "broken_chord":
        runner_bar, n_runs = cadence_arch(ctx=ctx), 1   # the gather's final bar funnels into the close
    else:
        runner_bar, n_runs = pack_runs(ctx=ctx, make_run=realize_figure)
    assert_run_realizes(figure=recipe.realize, bar_notes=runner_bar, slot=slot, metre=sc.metre)
    holder_bar = drone_bar(
        bar_start=bar_start, bar_end=bar_end, pedal_pitch=sc.pedal_pitch,
        pedal_degree=sc.spec.pedal_degree,
    )
    return runner_bar, holder_bar, n_runs


def realize_span(
    *, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid, carry: SpanCarry,
    tracer: Tracer = NULL_TRACER,
) -> tuple[list[Note], SpanCarry]:
    """Realize one VM span; return its spelled Notes + the updated seam carry."""
    sc = _build_span_ctx(
        spec=spec, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid,
    )
    raw: RawVoices = {sc.roles.fig_voice: [], sc.roles.walk_voice: []}
    run_ordinal = 0
    for bar_idx in range(spec.bars):
        runner_bar, holder_bar, n_runs = _realize_bar(
            sc=sc, bar=spec.start_bar + bar_idx, bar_idx=bar_idx, run_ordinal=run_ordinal,
        )
        raw[sc.roles.fig_voice].extend(runner_bar)
        raw[sc.roles.walk_voice].extend(holder_bar)
        run_ordinal += n_runs
    notes = emit_span(
        raw=raw, harmonic_grid=harmonic_grid, scoring=scoring, spec=spec, bar_length=bar_length,
        runner_voice=sc.roles.fig_voice, holder_voice=sc.roles.walk_voice, drone_holder=True,
    )
    for fault in seam_faults(
        notes=notes, carry=carry, runner_voice=sc.roles.fig_voice, holder_voice=sc.roles.walk_voice,
    ):
        _LOG.warning("realizer cross-span seam parallel at onset %s: %s", fault.onset, fault.detail)
    tracer.trace_decision(
        f"L2v realizer VM gather bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{spec.from_key}: F.arpeggio (v{sc.roles.fig_voice}) over held pedal degree "
        f"{spec.pedal_degree} (v{sc.roles.walk_voice})"
    )
    return notes, next_carry(
        notes=notes, runner_voice=sc.roles.fig_voice, holder_voice=sc.roles.walk_voice,
    )
