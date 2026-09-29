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
from register.skeleton import key_pos_midi, pedal_midi
from common.domain_span_texture import SpanTexture
from register.span_frame import _bar_base_positions, texture_of
from theory.grid_harmony import slot_at
from tracer import NULL_TRACER, Tracer

from realizer.realize_broken_chord import arpeggio_summit_offset, cadence_arch
from realizer.realize_subject import subject_span
from realizer.realize_carrier import CarrierToken, fresh_token
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_companion_draw import HOLDER_DRONE, HOLDER_WALK
from realizer.realize_companion_table import companion_of
from realizer.companion_state import EMPTY_COMPANION_STATE, NONE, CompanionSeed, CompanionState
from realizer.realize_roles import LineRoles

# Each holder class's declared intensity (the closed set in realize_companion_ctx): the walk TILES
# its window with a moving chord tone, the drone re-strikes a fixed pitch. These are the classes a plan
# can name (`planned_holders`); `root_kick` and `tacet` lost their one producer, the pin, at S1.0 C6.
_COMPANION_INTENSITY: dict[str, str] = {HOLDER_WALK: "moving", HOLDER_DRONE: "drone"}
from realizer.realize_context import Locus, RawNote, RealizeCtx, RealizeRoles
from realizer.realize_contract import assert_run_realizes
from realizer.realize_emit import emit_span
from realizer.realize_pack import pack_runs
from realizer.realize_plan import STATE_SUBJECT, ResolvedPlan, SpanRecipe, span_locus
from realizer.realize_recipe import MinedFigureRecipe
from realizer.realize_spun_delegate import spun_span_notes
from realizer.realize_table import realize_figure
from realizer.seam_carry import SeamCarry, seam_faults, spun_prior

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
    slot, fig_base_pos = _bar_base_positions(
        bar=bar, fig_voice=sc.texture.runner, scoring=sc.scoring, bar_length=sc.bar_length,
        harmonic_grid=sc.harmonic_grid, frame_key=sc.spec.from_key, max_offset=max_offset,
        fig_target=sc.texture.runner_target, summit_headroom=sc.spec.summit_headroom,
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
        seat_hint=sc.pedal_pitch, band=None,
    )


def realize_span(
    *, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid, carry: SeamCarry, seed: CompanionSeed,
    tracer: Tracer = NULL_TRACER,
) -> tuple[list[Note], CompanionState]:
    """Realize one VM span; return its spelled Notes + the companion state it hands the next span. *carry* is
    REQUIRED (L031): the previous span's close (`realizer.seam_carry.span_close`, which the span-render loop builds
    from the notes that span rendered) or `empty_carry` at the piece's start -- a spun span reads it through
    `spun_prior`, a pedal span logs its seam against it. *seed* is REQUIRED (L031): the principal's companion seed,
    which the span-render loop computed (`realizer.companion_state.companion_seed`, prelude_voices.md S10 S1.5a) --
    `NO_SEED` where nothing threads."""
    # WHOLE-SPAN DELEGATION (T9, S5.6, D2). A spin span's figure is `state_subject`, and the
    # VM owns the DISPATCH rather than the note-making: the ear-tuned spun engine renders it
    # unchanged. Re-deriving that surface would risk the one thing the operator has approved
    # by ear, and D2 rules it moves intact.
    #
    # It returns SPELLED Notes, not RawNotes, so it bypasses this module's emit tail -- which
    # is what "whole-span" means here and why it sits before the bar loop. It reads only a spun close
    # (`spun_prior`): a pedal close hands a spun span nothing (S10 S1.1b).
    figure_bars = resolved.span_recipes[spec.start_bar].figure_bars
    if figure_bars and figure_bars[0] == STATE_SUBJECT:
        return spun_span_notes(
            spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
            harmonic_grid=harmonic_grid, carry=spun_prior(carry=carry), seed=seed, tracer=tracer,
        )
    # A PEDAL span neither takes a companion seed nor leaves a companion close: the thread runs spun span to spun
    # span only (prelude_voices.md S10 S1.5a) -- `companion_seed` declines a span with no spun cell, and the span
    # after this one starts unseeded. Whether a spun principal after it is ever seeded is the operator's question.
    assert seed.decision == NONE, (
        f"the pedal span at bar {spec.start_bar} was handed a companion seed ({seed.decision!r}): the companion "
        f"thread runs spun span to spun span only (S1.5a) -- companion_seed declines a span with no spun cell")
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
    notes = emit_span(
        raw=raw, harmonic_grid=harmonic_grid, scoring=scoring, spec=spec, bar_length=bar_length,
        runner_voice=sc.texture.runner, holder_voice=sc.texture.principal, pedal_pitch=sc.pedal_pitch,
        walk_bars=tuple(spec.start_bar + i for i, h in enumerate(sc.holders) if h != HOLDER_DRONE),
    )
    # The seam against the previous span's close is LOGGED, never vetoed: `seam_faults` reads a pedal close only,
    # and the checker's `parallel_perfect` warning is the backstop (prelude_voices.md S4.7 "One seam carry").
    for fault in seam_faults(
        notes=notes, carry=carry, runner_voice=sc.texture.runner, holder_voice=sc.texture.principal,
    ):
        _LOG.warning("realizer cross-span seam parallel at onset %s: %s", fault.onset, fault.detail)
    tracer.trace_decision(
        f"L2v realizer VM gather bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{spec.from_key}: F.arpeggio (v{sc.texture.runner}) over held pedal degree "
        f"{spec.pedal_degree} (v{sc.texture.principal})"
    )
    return notes, EMPTY_COMPANION_STATE
