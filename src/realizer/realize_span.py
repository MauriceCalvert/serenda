"""The realizer driver -- one FigurationSpec span (recipe_driven_realizer.md S4.6).

`realize_span` is the `render_body` seam replacement for one VM-eligible span. Phase 1 realizes the
pedal-GATHER: the upper voice runs `F.arpeggio` (broken_chord) tiled to the bar budget over the planned
holder in the low voice (`texture.holder_by_bar`: a walk or a drone per bar); both voices are spelled ONCE
per span (A007) and the opening is seam-checked against the prior pedal span's close -- LOGGED, never
vetoed (`realizer.seam_carry.seam_faults`, prelude_voices.md S4.7). It drives the correct law-checked
layers verbatim (texture_of, _bar_base_positions, key_pos_midi, pedal_midi, spell_and_emit,
find_pair_parallels) and makes ONLY the middle: which notes, at which values, in which shape.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Note, Scoring
from emission.emit import RawVoices
from register.skeleton import key_pos_midi, pedal_midi, voice_base_fits
from common.domain_span_texture import SpanTexture
from register.span_frame import _bar_base_positions, texture_of
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

from realizer.realize_arpeggio_seat import rotated_ladder
from realizer.realize_broken_chord import arpeggio_floor_lift, arpeggio_span_rungs, arpeggio_summit_offset, cadence_arch
from realizer.realize_subject import subject_span
from realizer.realize_carrier import CarrierToken, fresh_token
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_companion_draw import HOLDER_DRONE, HOLDER_WALK
from realizer.realize_companion_table import companion_of
from realizer.realize_roles import LineRoles

# Each holder class's declared intensity (the closed set in realize_companion_ctx): the walk TILES
# its window with a moving chord tone, the drone re-strikes a fixed pitch. These are the classes a plan
# can name (`planned_holders`); `root_kick` and `tacet` lost their one producer, the pin, at S1.0 C6.
_COMPANION_INTENSITY: dict[str, str] = {HOLDER_WALK: "moving", HOLDER_DRONE: "drone"}
from common.domain_line_plan import RawNote
from realizer.realize_context import Locus, RealizeCtx, RealizeRoles
from realizer.realize_contract import assert_run_realizes
from realizer.realize_emit import emit_span
from realizer.realize_pack import pack_runs
from realizer.realize_plan import STATE_SUBJECT, ResolvedPlan, SpanRecipe, span_locus
from realizer.realize_recipe import MinedFigureRecipe
from realizer.realize_spun_delegate import spun_span_notes
from realizer.spun_request import SpunEmit
from realizer.realize_table import realize_figure
from realizer.seam_carry import SeamCarry, seam_faults

_LOG = logging.getLogger(__name__)


@dataclass(frozen=True)
class _SpanCtx:
    """Per-span invariants, built once so the bar loop stays small (M001/M008)."""
    spec: FigurationSpec
    recipe_bars: SpanRecipe
    scoring: Scoring
    bar_length: Fraction
    metre: tuple[int, int]
    harmonic_grid: HarmonicGrid
    texture: SpanTexture                # the planned texture: runner, principal, side (S03, K5)
    realize_roles: RealizeRoles
    locus: Locus
    recipes: dict[str, MinedFigureRecipe]
    pedal_pitch: int
    holders: tuple[str, ...]            # the planned holder class per bar (texture.holder_by_bar, C6)


def _build_span_ctx(
    *, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring,
    bar_length: Fraction, metre: tuple[int, int], harmonic_grid: HarmonicGrid,
) -> _SpanCtx:
    """Resolve the span's register roles, drone pitch and position axes once."""
    sr = resolved.span_recipes[spec.start_bar]
    texture = texture_of(spec=spec)
    assert (texture.phrase_index, texture.drawn_at_bar) == (
        sr.phrase_index, spec.start_bar) and len(texture.holder_by_bar) == spec.bars, (
        f"the pedal span at bar {spec.start_bar} must carry its planned holder per bar, drawn at the render's "
        f"phrase index {sr.phrase_index} and start bar {spec.start_bar}: texture {texture!r}. A span list that "
        f"changed between plan and render (a span inserted, split, moved or reordered after plan_texture) "
        f"re-indexes every later span")
    runner_inst = scoring.assignments[texture.runner]
    holder_inst = scoring.assignments[texture.principal]
    realize_roles = RealizeRoles(
        pos_midi=key_pos_midi(key=spec.from_key), inst_high=runner_inst.sounding_high,
    )
    pedal_pitch = pedal_midi(
        key=spec.from_key, degree=spec.pedal_degree, target_midi=texture.principal_target,
        inst_low=holder_inst.sounding_low, inst_high=holder_inst.sounding_high,
    )
    locus = span_locus(spec=spec, phrase_index=sr.phrase_index, base_subdivision=sr.base_subdivision)
    return _SpanCtx(
        spec=spec, recipe_bars=sr, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, texture=texture, realize_roles=realize_roles, locus=locus,
        recipes=resolved.recipes, pedal_pitch=pedal_pitch, holders=texture.holder_by_bar,
    )


def _realize_bar(*, sc: _SpanCtx, bar: int, bar_idx: int, run_ordinal: int,
                 token: CarrierToken) -> tuple[list, list, int]:
    """One bar: the runner's tiled figuration (contract-checked) + the DISPATCHED holder bar."""
    bar_start, bar_end = (bar - 1) * sc.bar_length, bar * sc.bar_length
    # Reserve the arpeggio's TRUE summit reach for THIS bar's chord ladder, not a fixed offset: the
    # cadence_arch funnel climbs to the top rung of a span that tiles a triad and a seventh in a
    # different number of rungs, so a constant seat headroom overshoots the compass on the wider
    # ladder (#0298). Sized off the bar's slot so the seat re-octaves down at source (never a clamp).
    # The compass reservation: a SUBJECT span reserves the statement's own diatonic span (a scale
    # run climbs, its inversion descends, seated lowest-note-at-root); every other span reserves the
    # arpeggio's summit reach (#0298).
    subject = sc.spec.spun_cell if sc.spec.subject_line else None
    slot = slot_at(grid=sc.harmonic_grid, onset=bar_start)
    recipe = sc.recipes[sc.recipe_bars.figure_bars[bar_idx]]
    max_offset = (
        subject_span(intervals=subject.intervals) if subject is not None
        else arpeggio_summit_offset(slot=slot)
    )
    plain_arch = recipe.realize == "broken_chord" and subject is None and not sc.spec.anchor_root
    floor_lift = arpeggio_floor_lift(slot=slot, frame_key=sc.spec.from_key) if plain_arch else 0
    instrument = sc.scoring.assignments[sc.texture.runner]
    seat = sc.spec.gather_seats[bar_idx] if sc.spec.gather_seats else None
    if seat is not None:
        base, first, land = seat.base, seat.start, seat.land
    elif plain_arch and not sc.spec.summit_headroom and not voice_base_fits(
        slot=slot, frame_key=sc.spec.from_key, max_offset=max_offset,
        inst_low=instrument.sounding_low - floor_lift, inst_high=instrument.sounding_high,
    ):
        base, first, land = rotated_ladder(
            slot=slot, frame_key=sc.spec.from_key, instrument=instrument,
            root_target=sc.texture.runner_target, rung_count=arpeggio_span_rungs(slot, include_root=True))
    else:
        _slot, base = _bar_base_positions(
            bar=bar, fig_voice=sc.texture.runner, scoring=sc.scoring, bar_length=sc.bar_length,
            harmonic_grid=sc.harmonic_grid, frame_key=sc.spec.from_key, max_offset=max_offset,
            fig_target=sc.texture.runner_target, summit_headroom=sc.spec.summit_headroom,
            floor_lift=floor_lift,
        )
        first, land = 0, 1
    drive = bar_idx == sc.spec.bars - 1        # the gather's final bar drives into the close (16ths)
    ctx = RealizeCtx(
        recipe=recipe, slot=slot, bar_start=bar_start, bar_end=bar_end, metre=sc.metre,
        frame_key=sc.spec.from_key, locus=sc.locus, roles=sc.realize_roles,
        fig_base_pos=base, run_ordinal0=run_ordinal, bar_ordinal0=run_ordinal,
        arpeggio_start=first, arpeggio_land=land, arpeggio_count=seat.count if seat else 0,
        drive_to_finest=drive, anchor_root=sc.spec.anchor_root, subject_cell=subject,
        register_octave=sc.spec.register_octave, breathe=sc.spec.breathe,
    )
    bespoke = sc.spec.anchor_root or subject is not None
    runner_bar, n_runs = (
        (cadence_arch(ctx=ctx), 1) if drive and recipe.realize == "broken_chord" and not bespoke
        else pack_runs(ctx=ctx, make_run=realize_figure)
    )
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
    # Since S1.0 C6 the PLANNER draws it (`texture.holder_by_bar`, the same pick at the same Locus
    # index) and the render reads the plan; the pin `spec.companion` retired with no producer (RQ7).
    name = sc.holders[bar_idx]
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
    the lead would be choosing blind. The holder is the planned texture's principal, the UPPER line where the
    runner does not sit above it (`SpanTexture.runner_above`, S4.5; nvoice_parts.md S76)."""
    holder = sc.texture.principal
    is_upper: bool = not sc.texture.runner_above
    return CompanionCtx(
        slot=slot, win_start=bar_start, win_end=bar_end,
        roles=LineRoles(
            voice=holder, is_upper=is_upper,
            partner_voices=(sc.texture.runner,),
        ),
        placed={sc.texture.runner: tuple(runner_bar)},
        carry=token, intensity=intensity,
        seat_hint=sc.pedal_pitch, band=sc.scoring.voice_compass()[holder],
    )


def plan_pedal_notes(
    *, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring,
    bar_length: Fraction, metre: tuple[int, int], harmonic_grid: HarmonicGrid,
) -> tuple[Note, ...]:
    """Spell the VM's pedal material for physical and register admission."""
    sc = _build_span_ctx(
        spec=spec, resolved=resolved, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid,
    )
    raw: RawVoices = {sc.texture.runner: [], sc.texture.principal: []}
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
        raw[sc.texture.runner].extend(runner_bar)
        raw[sc.texture.principal].extend(holder_bar)
        if holder_bar:
            token = replace(token, low_seat=holder_bar[-1][2])
        run_ordinal += n_runs
    return tuple(emit_span(
        raw=raw, harmonic_grid=harmonic_grid, scoring=scoring, spec=spec, bar_length=bar_length,
        runner_voice=sc.texture.runner, holder_voice=sc.texture.principal, pedal_pitch=sc.pedal_pitch,
        walk_bars=tuple(spec.start_bar + i for i, h in enumerate(sc.holders) if h != HOLDER_DRONE),
    ))


def realize_span(
    *, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid, carry: SeamCarry, tracer: Tracer = NULL_TRACER,
) -> SpunEmit:
    """Realize one VM span; return its emit -- the spelled Notes and the S7.5 trace lines a spun span's line plan
    writes (`realizer.spun_plan_trace`; a pedal span writes none). *carry* is REQUIRED (L031): the previous span's
    close (`realizer.seam_carry.span_close`, which the span-render loop builds from the notes that span rendered) or
    `empty_carry` at the piece's start. Only a PEDAL span reads it, to LOG its seam (`seam_faults`); a spun span
    emits its line plan and reads no carry (figure_memory.md S6)."""
    # WHOLE-SPAN DELEGATION (T9, S5.6, D2). A spin span's figure is `state_subject`, and the VM owns the DISPATCH
    # rather than the note-making: the spun span is emitted from the line plan its fills wrote at plan time
    # (realizer.realize_spun_delegate). It returns SPELLED Notes, not RawNotes, so it bypasses this module's emit
    # tail -- which is what "whole-span" means here and why it sits before the bar loop.
    figure_bars = resolved.span_recipes[spec.start_bar].figure_bars
    if figure_bars and figure_bars[0] == STATE_SUBJECT:
        return spun_span_notes(spec=spec, scoring=scoring, metre=metre, harmonic_grid=harmonic_grid, tracer=tracer)
    notes = spec.pedal_notes or plan_pedal_notes(
        spec=spec, resolved=resolved, scoring=scoring, bar_length=bar_length,
        metre=metre, harmonic_grid=harmonic_grid,
    )
    texture = texture_of(spec=spec)
    # The seam against the previous span's close is LOGGED, never vetoed: `seam_faults` reads a pedal close only,
    # and the checker's `parallel_perfect` warning is the backstop (prelude_voices.md S4.7 "One seam carry").
    for fault in seam_faults(
        notes=list(notes), carry=carry, runner_voice=texture.runner, holder_voice=texture.principal,
    ):
        _LOG.warning("realizer cross-span seam parallel at onset %s: %s", fault.onset, fault.detail)
    tracer.trace_decision(
        f"L2v realizer VM gather bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{spec.from_key}: F.arpeggio (v{texture.runner}) over held pedal degree "
        f"{spec.pedal_degree} (v{texture.principal})"
    )
    return SpunEmit(notes=tuple(notes), lines=())
