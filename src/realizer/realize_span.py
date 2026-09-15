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
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from emission.emit import RawVoices
from register.skeleton import key_pos_midi, pedal_midi
from common import voice_layout
from register.span_frame import SpanRoles, _bar_base_positions, span_roles
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

from realizer.realize_broken_chord import arpeggio_summit_offset, cadence_arch
from realizer.realize_subject import subject_span
from realizer.realize_carrier import CarrierToken, fresh_token
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_companion_draw import draw_companion
from realizer.realize_companion_table import companion_of
from realizer.realize_roles import LineRoles

# Each companion's declared intensity (the closed set in realize_companion_ctx): the walk
# TILES its window with a moving chord tone, the drone re-strikes a fixed pitch.
_COMPANION_INTENSITY: dict[str, str] = {
    "walk": "moving", "drone": "drone", "root_kick": "sparse", "tacet": "tacet"}
from realizer.realize_context import Locus, RealizeCtx, RealizeRoles
from realizer.realize_contract import assert_run_realizes
from realizer.realize_emit import emit_span
from realizer.realize_pack import pack_runs
from realizer.realize_plan import STATE_SUBJECT, ResolvedPlan, SpanRecipe
from realizer.realize_recipe import MinedFigureRecipe
from realizer.realize_seam import SpanCarry, empty_carry, next_carry, seam_faults
from realizer.realize_spun_delegate import spun_span_notes
from realizer.spun_carry import SpunCarry
from realizer.realize_table import realize_figure

_LOG = logging.getLogger(__name__)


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


def _realize_bar(*, sc: _SpanCtx, bar: int, bar_idx: int, run_ordinal: int,
                 token: CarrierToken) -> tuple[list, list, int]:
    """One bar: the runner's tiled figuration (contract-checked) + the DISPATCHED holder bar."""
    bar_start = (bar - 1) * sc.bar_length
    bar_end = bar * sc.bar_length
    # Reserve the arpeggio's TRUE summit reach for THIS bar's chord ladder, not a fixed offset: the
    # cadence_arch funnel climbs to the top rung of a span that tiles a triad and a seventh in a
    # different number of rungs, so a constant seat headroom overshoots the compass on the wider
    # ladder (#0298). Sized off the bar's slot so the seat re-octaves down at source (never a clamp).
    # The compass reservation: a SUBJECT span reserves the statement's own diatonic span (a scale
    # run climbs, its inversion descends, seated lowest-note-at-root); every other span reserves the
    # arpeggio's summit reach (#0298).
    subject = sc.spec.spun_cell if sc.spec.subject_line else None
    max_offset = (
        subject_span(intervals=subject.intervals) if subject is not None
        else arpeggio_summit_offset(slot=slot_at(grid=sc.harmonic_grid, onset=bar_start))
    )
    slot, fig_base_pos, _walk = _bar_base_positions(
        bar=bar, roles=sc.roles, scoring=sc.scoring, bar_length=sc.bar_length,
        harmonic_grid=sc.harmonic_grid, frame_key=sc.spec.from_key, max_offset=max_offset,
        summit_headroom=sc.spec.summit_headroom,
    )
    recipe = sc.recipes[sc.recipe_bars.figure_bars[bar_idx]]
    drive = bar_idx == sc.spec.bars - 1        # the gather's final bar drives into the close (16ths)
    ctx = RealizeCtx(
        recipe=recipe, slot=slot, bar_start=bar_start, bar_end=bar_end, metre=sc.metre,
        frame_key=sc.spec.from_key, locus=sc.locus, roles=sc.realize_roles,
        fig_base_pos=fig_base_pos, run_ordinal0=run_ordinal, bar_ordinal0=run_ordinal,
        drive_to_finest=drive, anchor_root=sc.spec.anchor_root, subject_cell=subject,
        register_octave=sc.spec.register_octave, breathe=sc.spec.breathe,
    )
    bespoke = sc.spec.anchor_root or subject is not None
    if drive and recipe.realize == "broken_chord" and not bespoke:
        runner_bar, n_runs = cadence_arch(ctx=ctx), 1   # the gather's final bar funnels into the close
    else:
        runner_bar, n_runs = pack_runs(ctx=ctx, make_run=realize_figure)
    # The bespoke single-voice figures (bariolage, subject) do NOT re-detect as the monotonic
    # F.arpeggio -- they are unmined, so the mine-consistency contract does not describe them
    # (s/violin-capriccio).
    if not bespoke:
        assert_run_realizes(figure=recipe.realize, bar_notes=runner_bar, slot=slot, metre=sc.metre)
    # THE TWO TABLES, JOINED (T7). The holder was `drone_bar` called directly -- a drone 100%
    # of the time, decided by the call site. It is now DISPATCHED from `_COMPANIONS`, and
    # WHICH companion is drawn from the mined 93/7 split (realize_companion_draw, cited to
    # planner_authority_measurements.md S9). Deterministic: a Dist walked by stream_index,
    # never RNG (A005).
    # A span may PIN its companion (`spec.companion`; the excised rondo perpetuo pinned `tacet`,
    # and no producer sets one today, corrected 2026-09-15); otherwise
    # WHICH companion is drawn from the mined 93/7 split. A pin overrides the draw so a genre that
    # needs a specific bass (the moving root) is not left to the pedal split.
    name = sc.spec.companion or draw_companion(locus=sc.locus, ordinal=bar_idx)
    holder_bar = companion_of(name)(_companion_ctx(
        sc=sc, slot=slot, bar_start=bar_start, bar_end=bar_end, runner_bar=runner_bar,
        token=token, intensity=_COMPANION_INTENSITY[name],
    ))
    return runner_bar, holder_bar, n_runs


def _companion_ctx(
    *, sc: _SpanCtx, slot: HarmonicSlot, bar_start: Fraction, bar_end: Fraction,
    runner_bar: list[RawNote], token: CarrierToken, intensity: str,
) -> CompanionCtx:
    """One bar's companion context. The runner is committed FIRST, in `placed`, because the
    walk vetoes its own side against it (`clean_own_side`) -- a companion that could not see
    the lead would be choosing blind."""
    holder = sc.roles.walk_voice
    return CompanionCtx(
        slot=slot, win_start=bar_start, win_end=bar_end,
        roles=LineRoles(
            voice=holder, is_upper=holder < sc.roles.fig_voice,
            partner_voices=(sc.roles.fig_voice,), tradeable=False, yields_on_parallel=True,
        ),
        placed={sc.roles.fig_voice: tuple(runner_bar)},
        carry=token, intensity=intensity,
        seat_hint=sc.pedal_pitch, band=None,
    )


def realize_span(
    *, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid, carry: SpanCarry,
    spun_carry: "SpunCarry | None" = None, tracer: Tracer = NULL_TRACER,
) -> tuple[list[Note], SpanCarry]:
    """Realize one VM span; return its spelled Notes + the updated seam carry."""
    # WHOLE-SPAN DELEGATION (T9, S5.6, D2). A spin span's figure is `state_subject`, and the
    # VM owns the DISPATCH rather than the note-making: the ear-tuned spun engine renders it
    # unchanged. Re-deriving that surface would risk the one thing the operator has approved
    # by ear, and D2 rules it moves intact.
    #
    # It returns SPELLED Notes, not RawNotes, so it bypasses this module's emit tail -- which
    # is what "whole-span" means here and why it sits before the bar loop.
    figure_bars = resolved.span_recipes[spec.start_bar].figure_bars
    if figure_bars and figure_bars[0] == STATE_SUBJECT:
        return spun_span_notes(
            spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=harmonic_grid, spun_carry=spun_carry, tracer=tracer,
        ), empty_carry()
    sc = _build_span_ctx(
        spec=spec, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid,
    )
    raw: RawVoices = {sc.roles.fig_voice: [], sc.roles.walk_voice: []}
    run_ordinal = 0
    # The holder's memory, threaded bar to bar so a WALKING companion actually walks: each
    # bar's chord tone is chosen nearest the previous one. Seeded with the planned pedal
    # pitch, which is the low seat a pedal span starts from.
    token: CarrierToken = replace(fresh_token(), low_seat=sc.pedal_pitch)
    for bar_idx in range(spec.bars):
        runner_bar, holder_bar, n_runs = _realize_bar(
            sc=sc, bar=spec.start_bar + bar_idx, bar_idx=bar_idx, run_ordinal=run_ordinal,
            token=token,
        )
        raw[sc.roles.fig_voice].extend(runner_bar)
        raw[sc.roles.walk_voice].extend(holder_bar)
        if holder_bar:
            token = replace(token, low_seat=holder_bar[-1][2])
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
