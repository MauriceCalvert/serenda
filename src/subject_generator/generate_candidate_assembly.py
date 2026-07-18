"""The tail of the per-candidate cascade: CS2 solve, finalise (codetta +
catalogue/tables + episode/invention gates), and the ``_try_candidate``
orchestrator that threads the phases.

Split out of ``subject_generator.generate`` (M008); the front of the cascade
(setup, answer, CS1 gate) lives in ``generate_candidate_cascade``. The phases
thread state as explicit keyword args and return explicit values (or None to
REJECT), preserving the inline control flow and the shared-rng draw order
(CS1 -> CS2 -> codetta) exactly. No monkeypatched module state.

Logging stays on the original ``subject_generator.generate`` logger name so the
split moves no diagnostic record to a new logger.
"""

import logging
from fractions import Fraction

from common.domain import (
    CellTables,
    ContinuationCandidate,
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)
from subject_generator.cell_tables import build_cell_tables
from subject_generator.cells import (
    CellCatalogue,
    build_cell_catalogue,
)
from subject_generator.codetta import generate_codetta
from subject_generator.countersubject import generate_countersubject
from subject_generator.subject_stretto import select_stretto_offset
from theory.metre import build_onset_list
from subject_generator.solver import FixedVoice

from subject_generator.generate_seed_context import _SeedContext
from subject_generator.generate_candidate_cascade import (
    _cand_answer,
    _cand_cs1_gate,
    _cand_setup,
)


# The cascade logs on the facade's logger name so the split does not move any
# record to a new logger (a caplog test pins the facade logger by name).
_LOGGER_NAME: str = "subject_generator.generate"
_logger: logging.Logger = logging.getLogger(_LOGGER_NAME)


def _cand_cs2(
    cand: ContinuationCandidate,
    ctx: _SeedContext,
    brief: ResolvedBrief,
    zones: SubjectZones,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    fixed_subject: FixedVoice,
    cs1_degrees: list[int],
    cs1_pitch_levels: list[int],
    cs1_durations: list[Fraction],
    zone_bounds: dict[str, tuple[int, int]],
    catalogue: CellCatalogue,
) -> tuple[
    list[int] | None, list[int] | None, list[Fraction] | None, str | None,
    CellCatalogue,
] | None:
    """Phase-5 CS2 solve (only when voice_count >= 3 and a second inversion
    distance is set). Returns (cs2_degrees, cs2_pitch_levels, cs2_durations,
    cs2_transform, catalogue) -- the catalogue rebuilt when cs2 solved -- or
    None to REJECT (#0076: a >=3-voice genre whose cs2 solve failed)."""
    # Phase 5: CS2 (if needed)
    cs2_degrees: list[int] | None = None
    cs2_pitch_levels: list[int] | None = None
    cs2_durations: list[Fraction] | None = None
    cs2_transform: str | None = None
    if brief.voice_count >= 3 and len(brief.inversion_distances) >= 2:
        cs1_onsets: list[Fraction] = build_onset_list(durations=cs1_durations)
        fixed_cs1: FixedVoice = FixedVoice(
            degrees=cs1_degrees,
            durations=cs1_durations,
            onsets=cs1_onsets,
            distance=brief.inversion_distances[1],
            pitch_levels=(
                list(cs1_pitch_levels) if cand.gesture is not None else []
            ),
        )
        cs2_gen: tuple[list[int], list[int], list[Fraction], str] | None = generate_countersubject(
            brief=brief,
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            km_degrees=cand.km_degrees,
            km_durations=cand.km_durations,
            fixed_voices=[fixed_subject, fixed_cs1],
            harmonic_slots=ctx.harmonic_slots,
            objective_weights=ctx.objective_weights,
            max_leap_diatonic=ctx.max_leap_diatonic,
            rng=ctx.rng,
            zones=zones,
            stretto_offset=cand.km_stretto_offset,
        )
        if cs2_gen is not None:
            cs2_degrees, cs2_pitch_levels, cs2_durations, cs2_transform = cs2_gen
            catalogue = build_cell_catalogue(
                subject_degrees=subject_degrees,
                subject_durations=subject_durations,
                cs_degrees=cs1_degrees,
                cs_durations=cs1_durations,
                answer_degrees=cs2_degrees,
                answer_durations=cs2_durations,
                zone_boundaries=zone_bounds,
            )
        # #0076: a voice_count >= 3 genre needs cs2 for its third voice
        # (the three_part_exposition recipe states counter_subject_2). A
        # candidate whose cs2 solve failed cannot satisfy it, so REJECT it
        # and keep searching -- mirroring the cs1-infeasible skip above --
        # rather than returning a pair the recipe will abort on downstream
        # (D010 prevent at source, not a downstream patch). Two-voice genres
        # never enter the cs2 block, so this is inert for them.
        if cs2_degrees is None:
            _logger.debug(
                "  cs2 infeasible for voice_count=%d subject %s, skipping",
                brief.voice_count, cand.km_degrees,
            )
            return None
    return cs2_degrees, cs2_pitch_levels, cs2_durations, cs2_transform, catalogue


def _cand_finalise(
    cand: ContinuationCandidate,
    ctx: _SeedContext,
    brief: ResolvedBrief,
    seed: int,
    zones: SubjectZones,
    zone_bounds: dict[str, tuple[int, int]],
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    answer_type: str,
    answer_degrees: list[int],
    answer_durations: list[Fraction],
    cs1_degrees: list[int],
    cs1_pitch_levels: list[int],
    cs1_durations: list[Fraction],
    cs1_transform: str,
    cs2_degrees: list[int] | None,
    cs2_pitch_levels: list[int] | None,
    cs2_durations: list[Fraction] | None,
    cs2_transform: str | None,
) -> GeneratedSubjectPair | None:
    """Phase-6 finalise: codetta draw, the answer-aware catalogue rebuild, the
    cell tables, and the episode-fit / invention gates. Returns the assembled
    `GeneratedSubjectPair`, or None to REJECT (< 2 episode-fit cells, or an
    invention with no step-sequence cell pair)."""
    generate_codetta(
        brief=brief,
        kadenz_last_degree=subject_degrees[-1],
        answer_opening_degree=answer_degrees[0],
        rng=ctx.rng,
    )
    # Final catalogue rebuild with answer
    catalogue: CellCatalogue = build_cell_catalogue(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs1_degrees,
        cs_durations=cs1_durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        zone_boundaries=zone_bounds,
        bar_length=ctx.bl,
        metre=brief.metre,
    )
    # Build cell tables (vertical + horizontal)
    tables: CellTables = build_cell_tables(
        cells=list(catalogue.cells),
        inversion_distances=brief.inversion_distances,
        metre=brief.metre,
        bar_length=ctx.bl,
    )
    # Rejection: at least 2 episode-fit cells
    if len(tables.episode_fit_cells) < 2:
        _logger.warning(
            "  REJECTED: episode_fit_cells=%d < 2 for subject %s",
            len(tables.episode_fit_cells),
            subject_degrees,
        )
        return None
    # Inventions: at least one pair clean at transposition +/-1
    if brief.genre == "invention":
        has_step_seq: bool = any(
            entry.transposition in (-1, 1)
            for elist in tables.vertical.values()
            for entry in elist
        )
        if not has_step_seq:
            _logger.warning(
                "  REJECTED: no step-sequence cell pair for invention, subject %s",
                subject_degrees,
            )
            return None
    _logger.info("Seed %d: subject passed all gates", seed)
    if cand.gesture is not None:
        _logger.info("  kopfmotiv seeded by head gesture %r", cand.gesture)
    # Use a stretto delay that is clean BY CONSTRUCTION (no parallels, no struck
    # dissonance across the FULL subject and its answer) rather than the raw
    # kopfmotiv length, which can clang in the tail (#stretto-consonance). None
    # when the subject strettos cleanly at no delay -- the entry planner then
    # states it plainly instead of forcing a dissonant overlap.
    stretto_offset: Fraction | None = select_stretto_offset(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        metre=brief.metre,
        key=brief.home_key,
    )
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        answer_type=answer_type,
        cs1_degrees=cs1_degrees,
        cs1_durations=cs1_durations,
        cs2_degrees=cs2_degrees,
        cs2_durations=cs2_durations,
        subject_pitch_levels=cand.pitch_levels,
        cs1_pitch_levels=cs1_pitch_levels,
        cs2_pitch_levels=cs2_pitch_levels,
        zones=zones,
        home_key=brief.home_key,
        metre=brief.metre,
        stretto_offset=stretto_offset,
        cs1_transform=cs1_transform,
        cs2_transform=cs2_transform,
        cell_catalogue=catalogue,
        cell_tables=tables,
        gesture=cand.gesture,
    )


def _try_candidate(
    cand: ContinuationCandidate,
    ctx: _SeedContext,
    brief: ResolvedBrief,
    seed: int,
) -> GeneratedSubjectPair | None:
    """Run the per-candidate accept/reject cascade for one continuation
    candidate (answer -> #0056 dud filter -> CS1 -> cell catalogue ->
    pair-quality gate -> CS2 -> codetta -> genre/episode gates).

    Returns the assembled pair when the candidate clears every gate, or
    None to REJECT it (the loop then advances to the next candidate -- the
    natural early-return shape of the former `continue`s). Inter-stage
    state is threaded through the phase helpers here as explicit keyword
    args; nothing shared is mutated. The shared `ctx.rng` is the one
    exception by design -- the CS/codetta draws advance it in place so the
    burned-seed sequence stays byte-identical to the inline loop."""
    setup = _cand_setup(cand=cand, brief=brief)
    if setup is None:
        return None
    zones, subject_degrees, subject_durations, fixed_subject = setup
    answer = _cand_answer(
        cand=cand, brief=brief, seed=seed,
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        fixed_subject=fixed_subject,
    )
    if answer is None:
        return None
    answer_type, answer_degrees, answer_durations, fixed_answer = answer
    cs1 = _cand_cs1_gate(
        cand=cand, ctx=ctx, brief=brief, zones=zones,
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        fixed_subject=fixed_subject, fixed_answer=fixed_answer,
    )
    if cs1 is None:
        return None
    (
        cs1_degrees, cs1_pitch_levels, cs1_durations, cs1_transform,
        zone_bounds, catalogue,
    ) = cs1
    cs2 = _cand_cs2(
        cand=cand, ctx=ctx, brief=brief, zones=zones,
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        fixed_subject=fixed_subject, cs1_degrees=cs1_degrees,
        cs1_pitch_levels=cs1_pitch_levels, cs1_durations=cs1_durations,
        zone_bounds=zone_bounds, catalogue=catalogue,
    )
    if cs2 is None:
        return None
    cs2_degrees, cs2_pitch_levels, cs2_durations, cs2_transform, catalogue = cs2
    return _cand_finalise(
        cand=cand, ctx=ctx, brief=brief, seed=seed, zones=zones,
        zone_bounds=zone_bounds, subject_degrees=subject_degrees,
        subject_durations=subject_durations, answer_type=answer_type,
        answer_degrees=answer_degrees, answer_durations=answer_durations,
        cs1_degrees=cs1_degrees, cs1_pitch_levels=cs1_pitch_levels,
        cs1_durations=cs1_durations, cs1_transform=cs1_transform,
        cs2_degrees=cs2_degrees, cs2_pitch_levels=cs2_pitch_levels,
        cs2_durations=cs2_durations, cs2_transform=cs2_transform,
    )
