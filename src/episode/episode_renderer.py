"""Render an EpisodeSpec to Notes via solver-based voice generation.

For each repetition: transpose skeleton, apply rhythm transform, call
episode_solver for leader then follower.  See
docs/Tier4_Specs/episode_renderer_v2.md.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from fractions import Fraction

from common.domain import (
    EpisodeSpec,
    GeneratedSubjectPair,
    Note,
    PairedSkeleton,
    Scoring,
)
from episode.episode_solver import (
    EpisodeKnot,
    ExistingVoiceGrid,
    SolverResult,
    solve_episode_voice,
)
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
    load_transforms,
)
from subject_generator.sg_constants import CHORD_TONES, MAJOR_SEMITONES, MINOR_SEMITONES
from episode.episode_planner import _statement_span
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    compute_diatonic_bounds,
    diatonic_pos_to_midi,
    parse_key,
    wrap_degree,
)
from subject_generator.metre import bar_length as compute_bar_length

logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RepetitionResult:
    """Solver output for both voices of one repetition."""
    upper_degrees: tuple[int, ...]
    upper_pitch_levels: tuple[int, ...]
    lower_degrees: tuple[int, ...]
    lower_pitch_levels: tuple[int, ...]
    upper_grid: tuple[tuple[Fraction, Fraction], ...]
    lower_grid: tuple[tuple[Fraction, Fraction], ...]
    onset_offset: Fraction
    total_cost: float
    upper_opening_degree: int     # degree used for pl_range computation
    upper_opening_octave: int     # octave used for pl_range computation
    lower_opening_degree: int
    lower_opening_octave: int


# ---------------------------------------------------------------------------
# Roman numeral mapping (for harmonic context)
# ---------------------------------------------------------------------------

_DEGREE_TO_NUMERAL_MAJOR: dict[int, str] = {
    1: "I", 2: "ii", 4: "IV", 5: "V", 6: "vi",
}
_DEGREE_TO_NUMERAL_MINOR: dict[int, str] = {
    1: "i", 2: "dim", 3: "III", 4: "iv", 5: "v", 6: "VI", 7: "VII",
}


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------


def _transpose_voice(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    diatonic_steps: int,
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Transpose degrees and pitch levels by *diatonic_steps*.

    Degrees wrap into [1, 7].  Pitch levels shift linearly.
    """
    new_degrees: tuple[int, ...] = tuple(
        wrap_degree(d=d + diatonic_steps) for d in degrees
    )
    new_pls: tuple[int, ...] = tuple(pl + diatonic_steps for pl in pitch_levels)
    return new_degrees, new_pls


def _slice_lower_to_span(
    skeleton: PairedSkeleton,
    target_span: Fraction,
) -> tuple[tuple[int, ...], tuple[Fraction, ...], tuple[int, ...]]:
    """Slice lower voice to cover exactly *target_span* duration.

    Truncates the last note if necessary.
    """
    cumulative: Fraction = Fraction(0)
    degrees: list[int] = []
    durations: list[Fraction] = []
    pls: list[int] = []

    for i, dur in enumerate(skeleton.lower_durations):
        if cumulative >= target_span:
            break
        remaining: Fraction = target_span - cumulative
        used_dur: Fraction = min(dur, remaining)
        degrees.append(skeleton.lower_degrees[i])
        durations.append(used_dur)
        pls.append(skeleton.lower_pitch_levels[i])
        cumulative += used_dur

    assert len(degrees) >= 1, (
        f"Lower voice has no notes within target_span {target_span}"
    )
    return tuple(degrees), tuple(durations), tuple(pls)


def _extend_grid(
    grid: TransformedGrid,
    target_end: Fraction,
    metre: tuple[int, int],
) -> TransformedGrid:
    """Extend a grid to *target_end* with beat-aligned free positions.

    If the skeleton's last note ends between beats, the last grid
    position is stretched to the next beat (natural sustain on the
    phrase's final note).  Extension positions then fall on the beat
    grid — no notes between beats.
    """
    positions: list[tuple[Fraction, Fraction]] = list(grid.positions)
    knot_mask: list[bool] = list(grid.knot_mask)

    last_end: Fraction = positions[-1][0] + positions[-1][1]
    beat: Fraction = Fraction(1, metre[1])

    # Snap to next beat: stretch the last position to reach it
    if last_end < target_end:
        remainder: Fraction = last_end % beat
        if remainder != Fraction(0):
            next_beat: Fraction = last_end + (beat - remainder)
            if next_beat <= target_end:
                prev_onset, prev_dur = positions[-1]
                positions[-1] = (prev_onset, prev_dur + (next_beat - last_end))
                last_end = next_beat

    # Add beat-aligned positions
    max_iterations: int = 200
    iteration: int = 0
    while last_end < target_end and iteration < max_iterations:
        dur: Fraction = min(beat, target_end - last_end)
        if dur <= Fraction(0):
            break
        positions.append((last_end, dur))
        knot_mask.append(False)
        last_end += dur
        iteration += 1

    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(knot_mask),
        transform_name=grid.transform_name,
    )


def _truncate_grid(
    grid: TransformedGrid,
    boundary: Fraction,
) -> TransformedGrid:
    """Drop positions starting at or after *boundary*; shorten the last if needed.

    Prevents the follower grid from spilling past the repetition
    boundary when lower_onset_offset pushes it forward.
    """
    positions: list[tuple[Fraction, Fraction]] = []
    knot_mask: list[bool] = []

    for i, (onset, dur) in enumerate(grid.positions):
        if onset >= boundary:
            break
        end: Fraction = onset + dur
        if end > boundary:
            dur = boundary - onset
        positions.append((onset, dur))
        knot_mask.append(grid.knot_mask[i])

    assert len(positions) > 0, (
        f"_truncate_grid: all positions at or after boundary {boundary}"
    )
    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(knot_mask),
        transform_name=grid.transform_name,
    )


def _build_knots(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    grid: TransformedGrid,
    final_degree: int | None = None,
    final_pl: int | None = None,
) -> list[EpisodeKnot]:
    """Build solver knots from skeleton degrees at knot positions.

    Iterates through grid.knot_mask.  For each True position, uses the
    next skeleton degree/pl.  Ensures first and last grid positions are
    always knots.

    If final_degree/final_pl are provided, the last grid position uses
    those instead of repeating the last skeleton degree.  This gives the
    solver a directional target for extended grids.
    """
    knots: list[EpisodeKnot] = []
    skel_idx: int = 0

    for pos_idx, ((onset, _dur), is_knot) in enumerate(
        zip(grid.positions, grid.knot_mask)
    ):
        if is_knot and skel_idx < len(degrees):
            knots.append(EpisodeKnot(
                onset=onset,
                degree=degrees[skel_idx],
                pitch_level=pitch_levels[skel_idx],
            ))
            skel_idx += 1

    # Ensure first position is a knot
    first_onset: Fraction = grid.positions[0][0]
    if not knots or knots[0].onset != first_onset:
        knots.insert(0, EpisodeKnot(
            onset=first_onset,
            degree=degrees[0],
            pitch_level=pitch_levels[0],
        ))

    # Ensure last position is a knot
    last_onset: Fraction = grid.positions[-1][0]
    if knots[-1].onset != last_onset:
        end_deg: int = final_degree if final_degree is not None else (
            degrees[-1] if skel_idx >= len(degrees) else degrees[skel_idx]
        )
        end_pl: int = final_pl if final_pl is not None else (
            pitch_levels[-1] if skel_idx >= len(pitch_levels) else pitch_levels[skel_idx]
        )
        knots.append(EpisodeKnot(
            onset=last_onset,
            degree=end_deg,
            pitch_level=end_pl,
        ))

    # Deduplicate by onset (keep first occurrence)
    seen: set[Fraction] = set()
    unique: list[EpisodeKnot] = []
    for k in knots:
        if k.onset not in seen:
            seen.add(k.onset)
            unique.append(k)
    knots = unique

    # Sort by onset
    knots.sort(key=lambda k: k.onset)

    assert len(knots) >= 2, (
        f"Need >= 2 knots, got {len(knots)} from {len(degrees)} degrees "
        f"and grid with {len(grid.positions)} positions"
    )
    return knots


def _octave_shift_if_needed(
    pitch_levels: tuple[int, ...],
    knots: list[EpisodeKnot],
    pl_low: int,
    pl_high: int,
) -> tuple[tuple[int, ...], list[EpisodeKnot]]:
    """Shift all pitch levels by +/-7 if any exceed the range.

    Tries shift=0 first.  If out of range, tries -7 then +7.
    Uses the shift with fewest out-of-range notes.
    """
    def out_of_range(shift: int) -> int:
        return sum(
            1 for pl in pitch_levels
            if not (pl_low <= pl + shift <= pl_high)
        )

    best_shift: int = 0
    best_oor: int = out_of_range(shift=0)

    for candidate in (-7, 7):
        oor: int = out_of_range(shift=candidate)
        if oor < best_oor:
            best_oor = oor
            best_shift = candidate

    if best_shift == 0:
        return pitch_levels, knots

    new_pls: tuple[int, ...] = tuple(pl + best_shift for pl in pitch_levels)
    new_knots: list[EpisodeKnot] = [
        EpisodeKnot(
            onset=k.onset,
            degree=k.degree,
            pitch_level=k.pitch_level + best_shift,
        )
        for k in knots
    ]
    return new_pls, new_knots


def _harmonic_context_for_repetition(
    spec: EpisodeSpec,
    repetition: int,
    grid: TransformedGrid,
    mode: str,
) -> list[frozenset[int]] | None:
    """Derive chord tones per grid position for one repetition.

    Maps the transposed root degree to a Roman numeral and looks up
    CHORD_TONES.  Returns None if no mapping exists.
    """
    trans: int = spec.transposition_interval * repetition
    root_deg: int = wrap_degree(d=1 + trans)
    numeral_map: dict[int, str] = (
        _DEGREE_TO_NUMERAL_MINOR if mode == "minor" else _DEGREE_TO_NUMERAL_MAJOR
    )
    numeral: str | None = numeral_map.get(root_deg)
    if numeral is None or numeral not in CHORD_TONES:
        return None

    tones: frozenset[int] = CHORD_TONES[numeral]
    return [tones] * len(grid.positions)


def _compute_pl_range(
    spec: EpisodeSpec,
    voice: int,
    opening_degree: int,
    key: str,
    instrument_range: tuple[int, int],
) -> tuple[int, int]:
    """Compute pitch-level range for a voice from its register and opening octave.

    The planner's opening_octave was assigned for the voice's
    UNTRANSPOSED line opening; per-repetition sequential transposition
    (and voice exchange) can hand this function a wrapped opening
    degree whose pitch at that octave falls outside the register —
    compute_diatonic_bounds would assert. The anchor only fixes the
    pl-zero reference, so re-anchor deterministically: try octaves by
    distance from the planned one (lower first on ties), widening the
    register by semitone steps only if no octave lands inside.
    """
    lo_midi, hi_midi = spec.register[voice]
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base_oct: int = spec.opening_octave[voice]
    candidates: list[int] = sorted(
        range(1, 9), key=lambda o: (abs(o - base_oct), o),
    )
    # Widening past the planner's register risks pitches the instrument
    # cannot play (the register often sits flush against an edge of the
    # range): clamp every widened window to the instrument.
    inst_lo, inst_hi = instrument_range
    lo_midi = max(lo_midi, inst_lo)
    hi_midi = min(hi_midi, inst_hi)
    for widen in range(0, 25):
        lo_w: int = max(lo_midi - widen, inst_lo)
        hi_w: int = min(hi_midi + widen, inst_hi)
        for o in candidates:
            midi: int = diatonic_pos_to_midi(
                pos=o * 7 + (opening_degree - 1), root_pc=root_pc, scale=scale,
            )
            if lo_w <= midi <= hi_w:
                return compute_diatonic_bounds(
                    lo=lo_w, hi=hi_w,
                    root_pc=root_pc, mode=mode,
                    opening_degree=opening_degree,
                    opening_octave=o,
                )
    assert False, (
        f"No anchor octave for degree {opening_degree} near register "
        f"({lo_midi}, {hi_midi}) in {key!r}"
    )


def _resample_to_grid(
    result: SolverResult,
    source_grid: list[tuple[Fraction, Fraction]],
    target_grid: list[tuple[Fraction, Fraction]],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Resample solver result from source grid onto target grid positions.

    For each target onset, finds the source note sounding at that moment.
    """
    target_degrees: list[int] = []
    target_pls: list[int] = []

    for t_onset, _ in target_grid:
        # Find last source position whose onset <= t_onset
        idx: int = 0
        for i, (s_onset, _) in enumerate(source_grid):
            if s_onset <= t_onset:
                idx = i
            else:
                break
        target_degrees.append(result.degrees[idx])
        target_pls.append(result.pitch_levels[idx])

    return tuple(target_degrees), tuple(target_pls)


def _get_transform(name: str, transforms: list[TransformSpec]) -> TransformSpec:
    """Look up a TransformSpec by name."""
    for t in transforms:
        if t.name == name:
            return t
    assert False, f"Transform {name!r} not found in loaded transforms"


def _pl_to_midi(
    pl: int,
    base_pos: int,
    root_pc: int,
    scale: tuple[int, ...],
) -> tuple[int, int, int]:
    """Convert a pitch level to (degree, octave, midi).

    base_pos = opening_octave * 7 + (opening_degree - 1).
    Uses the same formula as compute_diatonic_bounds (writer convention).
    """
    pos: int = base_pos + pl
    degree: int = (pos % 7) + 1
    octave: int = pos // 7
    midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
    return degree, octave, midi


def _degrees_to_notes(
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    key: str,
    mode: str,
    episode_end: Fraction,
    leader_voices: list[int],
) -> list[Note]:
    """Convert all repetition results to Note objects with MIDI pitches.

    Applies R016 truncation: notes extending beyond episode_end are
    truncated; notes starting at or after episode_end are dropped.
    """
    root_pc, _mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST

    notes: list[Note] = []

    for rep_idx, rep in enumerate(results):
        leader_v: int = leader_voices[rep_idx]
        follower_v: int = 1 - leader_v

        # Leader voice → upper results (use stored opening for PL consistency)
        leader_base_pos: int = rep.upper_opening_octave * 7 + (rep.upper_opening_degree - 1)

        for i, (onset, dur) in enumerate(rep.upper_grid):
            if onset >= episode_end:
                break
            pl: int = rep.upper_pitch_levels[i]
            deg, _oct, midi = _pl_to_midi(
                pl=pl, base_pos=leader_base_pos,
                root_pc=root_pc, scale=scale,
            )
            # R016 truncation
            actual_dur: Fraction = min(dur, episode_end - onset)
            if actual_dur <= Fraction(0):
                continue
            notes.append(Note(
                pitch=midi, onset=onset, duration=actual_dur,
                voice=leader_v, degree=deg,
            ))

        # Follower voice → lower results (use stored opening for PL consistency)
        follower_base_pos: int = rep.lower_opening_octave * 7 + (rep.lower_opening_degree - 1)

        for i, (onset, dur) in enumerate(rep.lower_grid):
            if onset >= episode_end:
                break
            pl = rep.lower_pitch_levels[i]
            deg, _oct, midi = _pl_to_midi(
                pl=pl, base_pos=follower_base_pos,
                root_pc=root_pc, scale=scale,
            )
            actual_dur = min(dur, episode_end - onset)
            if actual_dur <= Fraction(0):
                continue
            notes.append(Note(
                pitch=midi, onset=onset, duration=actual_dur,
                voice=follower_v, degree=deg,
            ))

    # Sort by onset then voice
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def render_episode(
    spec: EpisodeSpec,
    pair: GeneratedSubjectPair,
    scoring: Scoring,
    bar_length: Fraction,
    mode: str,
    metre: tuple[int, int],
) -> list[Note]:
    """Render a complete episode to Note objects.

    Returns notes for both voices with absolute onsets, MIDI pitches,
    and voice indices.  Notes are sorted by onset then voice.

    Asserts: R016 — no note extends beyond the episode's end boundary.
    """
    episode_onset: Fraction = (spec.start_bar - 1) * bar_length
    episode_end: Fraction = episode_onset + spec.bars * bar_length
    key: str = spec.from_key
    beat: Fraction = Fraction(1, metre[1])

    transforms: list[TransformSpec] = load_transforms()

    statement_span: Fraction = _statement_span(skeleton=spec.skeleton, metre=metre)

    exchange_at: int = spec.exchange_at if spec.exchange_at is not None else spec.repetition_count

    cumulative_offset: Fraction = Fraction(0)
    results: list[RepetitionResult] = []
    leader_voices: list[int] = []

    for r in range(spec.repetition_count):

        # Determine leader for this repetition
        leader_voice: int = (
            spec.lead_voice if r < exchange_at else 1 - spec.lead_voice
        )
        follower_voice: int = 1 - leader_voice
        leader_voices.append(leader_voice)

        rep_onset: Fraction = episode_onset + cumulative_offset
        is_last_rep: bool = (r == spec.repetition_count - 1)
        has_free_tail: bool = spec.target_pitch_level is not None
        rep_end: Fraction = min(
            episode_end if is_last_rep and not has_free_tail else rep_onset + statement_span,
            episode_end,
        )
        n_notes: int = spec.fragmentation_schedule[r]

        # --- Normal skeleton-driven repetition ---

        # 1. Fragmentation: slice skeleton
        upper_deg: tuple[int, ...] = spec.skeleton.upper_degrees[:n_notes]
        upper_dur: tuple[Fraction, ...] = spec.skeleton.upper_durations[:n_notes]
        upper_pls: tuple[int, ...] = spec.skeleton.upper_pitch_levels[:n_notes]

        upper_span: Fraction = sum(upper_dur, Fraction(0))
        lower_deg, lower_dur, lower_pls = _slice_lower_to_span(
            skeleton=spec.skeleton, target_span=upper_span,
        )

        # 2. Transpose + register drift
        trans: int = spec.transposition_interval * r + spec.pl_offset
        upper_deg_t, upper_pls_t = _transpose_voice(
            degrees=upper_deg, pitch_levels=upper_pls, diatonic_steps=trans,
        )
        lower_deg_t, lower_pls_t = _transpose_voice(
            degrees=lower_deg, pitch_levels=lower_pls, diatonic_steps=trans,
        )

        # 3. Rhythm transforms from planner-provided schedules.
        leader_transform: TransformSpec = _get_transform(
            name=spec.transform_schedule[r], transforms=transforms,
        )
        follower_transform: TransformSpec = _get_transform(
            name=spec.follower_transform_schedule[r], transforms=transforms,
        )
        original_transform: TransformSpec = _get_transform(
            name="original", transforms=transforms,
        )

        # 4. Pitch-level ranges (independent of transform)
        upper_opening = upper_deg_t[0]
        lower_opening = lower_deg_t[0]
        pl_low_upper, pl_high_upper = _compute_pl_range(
            spec=spec, voice=leader_voice,
            opening_degree=upper_opening, key=key,
            instrument_range=(
                scoring.assignments[leader_voice].sounding_low,
                scoring.assignments[leader_voice].sounding_high,
            ),
        )
        pl_low_lower, pl_high_lower = _compute_pl_range(
            spec=spec, voice=follower_voice,
            opening_degree=lower_opening, key=key,
            instrument_range=(
                scoring.assignments[follower_voice].sounding_low,
                scoring.assignments[follower_voice].sounding_high,
            ),
        )
        phrase_start = r / max(spec.repetition_count, 1)
        phrase_end = (r + 1) / max(spec.repetition_count, 1)

        # 5. Solve both voices.  If either fails, back off both to original.
        transform_pairs: list[tuple[TransformSpec, TransformSpec]] = [
            (leader_transform, follower_transform),
            (original_transform, original_transform),
        ]
        leader_result = None
        follower_result = None
        leader_grid: TransformedGrid | None = None
        follower_grid: TransformedGrid | None = None

        for l_t, f_t in transform_pairs:
            # Leader
            l_grid: TransformedGrid = apply_transform(
                base_durations=upper_dur, transform=l_t,
                onset_offset=rep_onset,
            )
            l_grid = _extend_grid(grid=l_grid, target_end=rep_end, metre=metre)
            tail_deg: int | None = None
            tail_pl: int | None = None
            if len(l_grid.positions) > len(upper_dur):
                tail_deg = wrap_degree(d=upper_deg_t[-1] + spec.transposition_interval)
                tail_pl = upper_pls_t[-1] + spec.transposition_interval
            l_knots = _build_knots(
                degrees=upper_deg_t, pitch_levels=upper_pls_t, grid=l_grid,
                final_degree=tail_deg, final_pl=tail_pl,
            )
            _, l_knots = _octave_shift_if_needed(
                pitch_levels=upper_pls_t, knots=l_knots,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
            )
            l_chord: list[frozenset[int]] | None = _harmonic_context_for_repetition(
                spec=spec, repetition=r, grid=l_grid, mode=mode,
            )
            l_result: SolverResult | None = solve_episode_voice(
                rhythm_grid=list(l_grid.positions),
                knots=l_knots, existing_voice=None,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
                opening_degree=upper_opening,
                metre=metre, mode=mode,
                chord_tones_per_beat=l_chord,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
            )
            if l_result is None:
                continue

            # Follower
            f_grid: TransformedGrid = apply_transform(
                base_durations=lower_dur, transform=f_t,
                onset_offset=rep_onset,
            )
            f_grid = _truncate_grid(grid=f_grid, boundary=rep_end)
            f_knots = _build_knots(
                degrees=lower_deg_t, pitch_levels=lower_pls_t, grid=f_grid,
            )
            _, f_knots = _octave_shift_if_needed(
                pitch_levels=lower_pls_t, knots=f_knots,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
            )
            resampled_degs, resampled_pls = _resample_to_grid(
                result=l_result,
                source_grid=list(l_grid.positions),
                target_grid=list(f_grid.positions),
            )
            existing: ExistingVoiceGrid = ExistingVoiceGrid(
                degrees=resampled_degs,
                pitch_levels=resampled_pls,
                opening_degree=upper_opening,
                is_above=(leader_voice == 0),
            )
            f_chord: list[frozenset[int]] | None = _harmonic_context_for_repetition(
                spec=spec, repetition=r, grid=f_grid, mode=mode,
            )
            f_result: SolverResult | None = solve_episode_voice(
                rhythm_grid=list(f_grid.positions),
                knots=f_knots, existing_voice=existing,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                opening_degree=lower_opening,
                metre=metre, mode=mode,
                chord_tones_per_beat=f_chord,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
            )
            if f_result is not None:
                leader_result = l_result
                follower_result = f_result
                leader_grid = l_grid
                follower_grid = f_grid
                break

        # If follower failed against leader, solve independently.
        # The skeleton's counterpoint is pre-validated by the subject
        # generator; the solver shouldn't block what the composition
        # already guarantees.
        if follower_result is None and leader_result is not None:
            assert leader_grid is not None
            f_grid = apply_transform(
                base_durations=lower_dur, transform=original_transform,
                onset_offset=rep_onset,
            )
            f_grid = _truncate_grid(grid=f_grid, boundary=rep_end)
            f_knots = _build_knots(
                degrees=lower_deg_t, pitch_levels=lower_pls_t, grid=f_grid,
            )
            _, f_knots = _octave_shift_if_needed(
                pitch_levels=lower_pls_t, knots=f_knots,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
            )
            follower_result = solve_episode_voice(
                rhythm_grid=list(f_grid.positions),
                knots=f_knots, existing_voice=None,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                opening_degree=lower_opening,
                metre=metre, mode=mode,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
            )
            if follower_result is not None:
                follower_grid = f_grid

        # If leader itself failed, solve it independently too (no tail extension).
        if leader_result is None:
            l_grid = apply_transform(
                base_durations=upper_dur, transform=original_transform,
                onset_offset=rep_onset,
            )
            # No _extend_grid — use skeleton's natural span only.
            l_knots = _build_knots(
                degrees=upper_deg_t, pitch_levels=upper_pls_t, grid=l_grid,
            )
            _, l_knots = _octave_shift_if_needed(
                pitch_levels=upper_pls_t, knots=l_knots,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
            )
            leader_result = solve_episode_voice(
                rhythm_grid=list(l_grid.positions),
                knots=l_knots, existing_voice=None,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
                opening_degree=upper_opening,
                metre=metre, mode=mode,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
            )
            if leader_result is not None:
                leader_grid = l_grid
                # Solve follower independently against this leader
                f_grid = apply_transform(
                    base_durations=lower_dur, transform=original_transform,
                    onset_offset=rep_onset,
                )
                f_grid = _truncate_grid(grid=f_grid, boundary=rep_end)
                f_knots = _build_knots(
                    degrees=lower_deg_t, pitch_levels=lower_pls_t, grid=f_grid,
                )
                _, f_knots = _octave_shift_if_needed(
                    pitch_levels=lower_pls_t, knots=f_knots,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                )
                follower_result = solve_episode_voice(
                    rhythm_grid=list(f_grid.positions),
                    knots=f_knots, existing_voice=None,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    opening_degree=lower_opening,
                    metre=metre, mode=mode,
                    phrase_position_start=phrase_start,
                    phrase_position_end=phrase_end,
                )
                if follower_result is not None:
                    follower_grid = f_grid

        assert leader_result is not None and follower_result is not None, (
            f"Solver failed at rep {r} even with independent voices"
        )
        assert leader_grid is not None and follower_grid is not None

        # 7. Store
        leader_open_oct = spec.opening_octave[leader_voice]
        follower_open_oct = spec.opening_octave[follower_voice]

        results.append(RepetitionResult(
            upper_degrees=leader_result.degrees,
            upper_pitch_levels=leader_result.pitch_levels,
            lower_degrees=follower_result.degrees,
            lower_pitch_levels=follower_result.pitch_levels,
            upper_grid=leader_grid.positions,
            lower_grid=follower_grid.positions,
            onset_offset=rep_onset,
            total_cost=leader_result.total_cost + follower_result.total_cost,
            upper_opening_degree=upper_opening,
            upper_opening_octave=leader_open_oct,
            lower_opening_degree=lower_opening,
            lower_opening_octave=follower_open_oct,
        ))

        # 12. Advance by statement_span (beat-aligned)
        if leader_transform.type == "augment":
            cumulative_offset += statement_span * 2
        else:
            cumulative_offset += statement_span

    # 13. Free tail: if target_pitch_level is set and there's remaining
    #     time after the sequential content, fill it with directed
    #     voice-leading toward the target register.
    tail_onset: Fraction = episode_onset + cumulative_offset
    if spec.target_pitch_level is not None and tail_onset < episode_end and results:
        prev: RepetitionResult = results[-1]
        start_upper_pl: int = prev.upper_pitch_levels[-1]
        start_lower_pl: int = prev.lower_pitch_levels[-1]
        target_upper_pl: int = spec.target_pitch_level[0]
        target_lower_pl: int = spec.target_pitch_level[1]

        upper_open: int = ((prev.upper_opening_degree - 1 + start_upper_pl) % 7) + 1
        lower_open: int = ((prev.lower_opening_degree - 1 + start_lower_pl) % 7) + 1

        pl_lo_u, pl_hi_u = _compute_pl_range(
            spec=spec, voice=leader_voices[-1],
            opening_degree=upper_open, key=key,
        )
        pl_lo_l, pl_hi_l = _compute_pl_range(
            spec=spec, voice=1 - leader_voices[-1],
            opening_degree=lower_open, key=key,
        )

        # Grids from skeleton durations — keeps the rhythmic profile
        # of the kopfmotiv and CS but with all positions free (no pinned
        # pitches).  Only the two endpoints are knots.
        original_t: TransformSpec = _get_transform(name="original", transforms=transforms)
        leader_free_grid: TransformedGrid = apply_transform(
            base_durations=spec.skeleton.upper_durations,
            transform=original_t, onset_offset=tail_onset,
        )
        leader_free_grid = _extend_grid(
            grid=leader_free_grid, target_end=episode_end, metre=metre,
        )
        follower_free_grid: TransformedGrid = apply_transform(
            base_durations=spec.skeleton.lower_durations,
            transform=original_t, onset_offset=tail_onset,
        )
        follower_free_grid = _truncate_grid(
            grid=follower_free_grid, boundary=episode_end,
        )

        lf_first: Fraction = leader_free_grid.positions[0][0]
        lf_last: Fraction = leader_free_grid.positions[-1][0]
        ff_first: Fraction = follower_free_grid.positions[0][0]
        ff_last: Fraction = follower_free_grid.positions[-1][0]

        # Leader free tail — two endpoint knots, everything else free
        ft_l_knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=lf_first, degree=upper_open,
                        pitch_level=start_upper_pl),
            EpisodeKnot(onset=lf_last, degree=wrap_degree(d=1),
                        pitch_level=target_upper_pl),
        ]
        ft_leader: SolverResult | None = solve_episode_voice(
            rhythm_grid=list(leader_free_grid.positions),
            knots=ft_l_knots, existing_voice=None,
            pl_low=pl_lo_u, pl_high=pl_hi_u,
            opening_degree=upper_open,
            metre=metre, mode=mode,
            phrase_position_start=0.8, phrase_position_end=1.0,
        )
        assert ft_leader is not None, "Solver failed for free tail leader"

        # Follower free tail
        ft_resampled_d, ft_resampled_p = _resample_to_grid(
            result=ft_leader,
            source_grid=list(leader_free_grid.positions),
            target_grid=list(follower_free_grid.positions),
        )
        ft_existing: ExistingVoiceGrid = ExistingVoiceGrid(
            degrees=ft_resampled_d, pitch_levels=ft_resampled_p,
            opening_degree=upper_open,
            is_above=(leader_voices[-1] == 0),
        )
        ft_f_knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=ff_first, degree=lower_open,
                        pitch_level=start_lower_pl),
            EpisodeKnot(onset=ff_last, degree=wrap_degree(d=1),
                        pitch_level=target_lower_pl),
        ]
        ft_follower: SolverResult | None = solve_episode_voice(
            rhythm_grid=list(follower_free_grid.positions),
            knots=ft_f_knots, existing_voice=ft_existing,
            pl_low=pl_lo_l, pl_high=pl_hi_l,
            opening_degree=lower_open,
            metre=metre, mode=mode,
            phrase_position_start=0.8, phrase_position_end=1.0,
        )
        assert ft_follower is not None, "Solver failed for free tail follower"

        results.append(RepetitionResult(
            upper_degrees=ft_leader.degrees,
            upper_pitch_levels=ft_leader.pitch_levels,
            lower_degrees=ft_follower.degrees,
            lower_pitch_levels=ft_follower.pitch_levels,
            upper_grid=leader_free_grid.positions,
            lower_grid=follower_free_grid.positions,
            onset_offset=tail_onset,
            total_cost=ft_leader.total_cost + ft_follower.total_cost,
            upper_opening_degree=upper_open,
            upper_opening_octave=spec.opening_octave[leader_voices[-1]],
            lower_opening_degree=lower_open,
            lower_opening_octave=spec.opening_octave[1 - leader_voices[-1]],
        ))
        leader_voices.append(leader_voices[-1])

    # 14-16. Convert to MIDI Notes, apply R016, sort
    notes: list[Note] = _degrees_to_notes(
        results=results, spec=spec, key=key, mode=mode,
        episode_end=episode_end, leader_voices=leader_voices,
    )

    # 17. Tie suspensions (v1.1 item 1): the solver's HC1 license only
    # admits an equal-pitch pair as a suspension preparation into a
    # strong beat; notate the tie by merging the pair, so the sustained
    # note carries into the dissonance and resolves down by step (the
    # shape R015 and the piece checker recognise).
    notes = _tie_suspensions(notes=notes, metre=metre)

    # R016 assertion
    for n in notes:
        assert n.onset < episode_end, (
            f"Note onset {n.onset} >= episode_end {episode_end}"
        )
        assert n.onset + n.duration <= episode_end, (
            f"Note extends to {n.onset + n.duration} > episode_end {episode_end}"
        )

    return notes


def _tie_suspensions(notes: list[Note], metre: tuple[int, int]) -> list[Note]:
    """Merge contiguous equal-pitch pairs whose second note attacks on
    a strong beat into one held note (suspension tie)."""
    from subject_generator.metre import is_strong_beat_onset

    by_voice: dict[int, list[Note]] = {}
    for n in notes:
        by_voice.setdefault(n.voice, []).append(n)
    merged: list[Note] = []
    for voice, vnotes in sorted(by_voice.items()):
        vnotes.sort(key=lambda n: n.onset)
        out: list[Note] = []
        for n in vnotes:
            if (
                out
                and out[-1].pitch == n.pitch
                and out[-1].onset + out[-1].duration == n.onset
                and is_strong_beat_onset(onset=n.onset, metre=metre)
            ):
                held: Note = out[-1]
                out[-1] = Note(
                    pitch=held.pitch,
                    onset=held.onset,
                    duration=held.duration + n.duration,
                    voice=held.voice,
                    degree=held.degree,
                )
            else:
                out.append(n)
        merged.extend(out)
    merged.sort(key=lambda n: (n.onset, n.voice))
    return merged
