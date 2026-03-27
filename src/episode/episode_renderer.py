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
from subject_generator.constants import CHORD_TONES, MAJOR_SEMITONES, MINOR_SEMITONES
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


def _base_octave_for(
    degree: int,
    key: str,
    register: tuple[int, int],
) -> int:
    """Find the octave placing *degree* nearest the register centre.

    Uses the same MIDI formula as compute_diatonic_bounds (writer
    convention: (octave+1)*12 + pc with wraparound).
    """
    lo, hi = register
    centre: float = (lo + hi) / 2.0
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    deg_idx: int = degree - 1

    best_oct: int = -1
    best_dist: float = float("inf")
    for o in range(0, 11):
        pos: int = o * 7 + deg_idx
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        if lo <= midi <= hi:
            dist: float = abs(midi - centre)
            if dist < best_dist or (dist == best_dist and o < best_oct):
                best_dist = dist
                best_oct = o

    assert best_oct >= 0, (
        f"No octave places degree {degree} within register ({lo}, {hi})"
    )
    return best_oct


def _compute_pl_range(
    spec: EpisodeSpec,
    voice: int,
    opening_degree: int,
    key: str,
) -> tuple[int, int]:
    """Compute pitch-level range for a voice from its register."""
    lo_midi, hi_midi = spec.register[voice]
    root_pc, mode = parse_key(key=key)
    opening_octave: int = _base_octave_for(
        degree=opening_degree, key=key, register=spec.register[voice],
    )
    return compute_diatonic_bounds(
        lo=lo_midi, hi=hi_midi,
        root_pc=root_pc, mode=mode,
        opening_degree=opening_degree,
        opening_octave=opening_octave,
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

    # Voice exchange: swap leader/follower at midpoint for 4+ bar episodes
    exchange_at: int = (
        spec.repetition_count // 2
        if spec.bars >= 4 and spec.repetition_count >= 2
        else spec.repetition_count
    )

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

        # 1. Fragmentation: slice skeleton
        n_notes: int = spec.fragmentation_schedule[r]
        upper_deg: tuple[int, ...] = spec.skeleton.upper_degrees[:n_notes]
        upper_dur: tuple[Fraction, ...] = spec.skeleton.upper_durations[:n_notes]
        upper_pls: tuple[int, ...] = spec.skeleton.upper_pitch_levels[:n_notes]

        upper_span: Fraction = sum(upper_dur, Fraction(0))
        lower_deg, lower_dur, lower_pls = _slice_lower_to_span(
            skeleton=spec.skeleton, target_span=upper_span,
        )

        # 2. Transpose
        trans: int = spec.transposition_interval * r
        upper_deg_t, upper_pls_t = _transpose_voice(
            degrees=upper_deg, pitch_levels=upper_pls, diatonic_steps=trans,
        )
        lower_deg_t, lower_pls_t = _transpose_voice(
            degrees=lower_deg, pitch_levels=lower_pls, diatonic_steps=trans,
        )

        # 3. Rhythm transform: leader gets the scheduled transform,
        #    follower keeps "original" — complementary density (D004).
        transform_name: str = spec.transform_schedule[r]
        leader_transform: TransformSpec = _get_transform(
            name=transform_name, transforms=transforms,
        )
        follower_transform: TransformSpec = _get_transform(
            name="original", transforms=transforms,
        )

        rep_onset: Fraction = episode_onset + cumulative_offset

        upper_grid: TransformedGrid = apply_transform(
            base_durations=upper_dur, transform=leader_transform,
            onset_offset=rep_onset,
        )
        lower_grid: TransformedGrid = apply_transform(
            base_durations=lower_dur, transform=follower_transform,
            onset_offset=rep_onset + spec.skeleton.lower_onset_offset,
        )

        # 3b. Extend leader grid to fill the statement span (or episode end
        #     on the last rep).  Every repetition occupies a metrically
        #     regular span; the solver fills the gap between the skeleton
        #     and the span boundary with free material on the beat grid.
        is_last_rep: bool = (r == spec.repetition_count - 1)
        rep_end: Fraction = episode_end if is_last_rep else rep_onset + statement_span
        rep_end = min(rep_end, episode_end)
        upper_grid = _extend_grid(grid=upper_grid, target_end=rep_end, metre=metre)

        leader_tail_deg: int | None = None
        leader_tail_pl: int | None = None
        if len(upper_grid.positions) > len(upper_dur):
            # Extension produced free positions — give the solver a target
            leader_tail_deg = wrap_degree(d=upper_deg_t[-1] + spec.transposition_interval)
            leader_tail_pl = upper_pls_t[-1] + spec.transposition_interval

        # 4. Build knots
        upper_knots: list[EpisodeKnot] = _build_knots(
            degrees=upper_deg_t, pitch_levels=upper_pls_t, grid=upper_grid,
            final_degree=leader_tail_deg, final_pl=leader_tail_pl,
        )
        lower_knots: list[EpisodeKnot] = _build_knots(
            degrees=lower_deg_t, pitch_levels=lower_pls_t, grid=lower_grid,
        )

        # 5. Compute pitch-level ranges
        upper_opening: int = upper_deg_t[0]
        lower_opening: int = lower_deg_t[0]

        pl_low_upper, pl_high_upper = _compute_pl_range(
            spec=spec, voice=leader_voice,
            opening_degree=upper_opening, key=key,
        )
        pl_low_lower, pl_high_lower = _compute_pl_range(
            spec=spec, voice=follower_voice,
            opening_degree=lower_opening, key=key,
        )

        # 6. Octave shift if needed
        upper_pls_t, upper_knots = _octave_shift_if_needed(
            pitch_levels=upper_pls_t, knots=upper_knots,
            pl_low=pl_low_upper, pl_high=pl_high_upper,
        )
        lower_pls_t, lower_knots = _octave_shift_if_needed(
            pitch_levels=lower_pls_t, knots=lower_knots,
            pl_low=pl_low_lower, pl_high=pl_high_lower,
        )

        # Clamp any remaining out-of-range knots
        upper_knots = [
            EpisodeKnot(
                onset=k.onset, degree=k.degree,
                pitch_level=max(pl_low_upper, min(pl_high_upper, k.pitch_level)),
            )
            for k in upper_knots
        ]
        lower_knots = [
            EpisodeKnot(
                onset=k.onset, degree=k.degree,
                pitch_level=max(pl_low_lower, min(pl_high_lower, k.pitch_level)),
            )
            for k in lower_knots
        ]

        # 7. Harmonic context
        chord_context: list[frozenset[int]] | None = _harmonic_context_for_repetition(
            spec=spec, repetition=r, grid=upper_grid, mode=mode,
        )

        # 8. Phrase position
        phrase_start: float = r / max(spec.repetition_count, 1)
        phrase_end: float = (r + 1) / max(spec.repetition_count, 1)

        # 9. Solve leader voice
        leader_grid: TransformedGrid = upper_grid
        leader_knots: list[EpisodeKnot] = upper_knots
        leader_opening_deg: int = upper_opening
        leader_pl_low: int = pl_low_upper
        leader_pl_high: int = pl_high_upper
        leader_chord: list[frozenset[int]] | None = chord_context

        follower_grid: TransformedGrid = lower_grid
        follower_knots: list[EpisodeKnot] = lower_knots
        follower_opening_deg: int = lower_opening
        follower_pl_low: int = pl_low_lower
        follower_pl_high: int = pl_high_lower
        follower_chord: list[frozenset[int]] | None = (
            _harmonic_context_for_repetition(
                spec=spec, repetition=r, grid=lower_grid, mode=mode,
            )
        )

        leader_result: SolverResult = solve_episode_voice(
            rhythm_grid=list(leader_grid.positions),
            knots=leader_knots,
            existing_voice=None,
            pl_low=leader_pl_low,
            pl_high=leader_pl_high,
            opening_degree=leader_opening_deg,
            metre=metre,
            mode=mode,
            chord_tones_per_beat=leader_chord,
            phrase_position_start=phrase_start,
            phrase_position_end=phrase_end,
        )

        # 10. Build ExistingVoiceGrid from leader for follower
        resampled_degs, resampled_pls = _resample_to_grid(
            result=leader_result,
            source_grid=list(leader_grid.positions),
            target_grid=list(follower_grid.positions),
        )
        leader_as_existing: ExistingVoiceGrid = ExistingVoiceGrid(
            degrees=resampled_degs,
            pitch_levels=resampled_pls,
            opening_degree=leader_opening_deg,
            is_above=(leader_voice == 0),
        )

        follower_result: SolverResult = solve_episode_voice(
            rhythm_grid=list(follower_grid.positions),
            knots=follower_knots,
            existing_voice=leader_as_existing,
            pl_low=follower_pl_low,
            pl_high=follower_pl_high,
            opening_degree=follower_opening_deg,
            metre=metre,
            mode=mode,
            chord_tones_per_beat=follower_chord,
            phrase_position_start=phrase_start,
            phrase_position_end=phrase_end,
        )

        # 11. Store
        # Compute opening octaves (same formula as _compute_pl_range)
        leader_open_oct: int = _base_octave_for(
            degree=leader_opening_deg, key=key,
            register=spec.register[leader_voice],
        )
        follower_open_oct: int = _base_octave_for(
            degree=follower_opening_deg, key=key,
            register=spec.register[follower_voice],
        )

        results.append(RepetitionResult(
            upper_degrees=leader_result.degrees,
            upper_pitch_levels=leader_result.pitch_levels,
            lower_degrees=follower_result.degrees,
            lower_pitch_levels=follower_result.pitch_levels,
            upper_grid=leader_grid.positions,
            lower_grid=follower_grid.positions,
            onset_offset=rep_onset,
            total_cost=leader_result.total_cost + follower_result.total_cost,
            upper_opening_degree=leader_opening_deg,
            upper_opening_octave=leader_open_oct,
            lower_opening_degree=follower_opening_deg,
            lower_opening_octave=follower_open_oct,
        ))

        # 12. Advance by statement_span (beat-aligned)
        if leader_transform.type == "augment":
            cumulative_offset += statement_span * 2
        else:
            cumulative_offset += statement_span

    # 13. Free tail: handled by _extend_grid on the last repetition.
    #     No separate solver call needed.

    # 14-16. Convert to MIDI Notes, apply R016, sort
    notes: list[Note] = _degrees_to_notes(
        results=results, spec=spec, key=key, mode=mode,
        episode_end=episode_end, leader_voices=leader_voices,
    )

    # R016 assertion
    for n in notes:
        assert n.onset < episode_end, (
            f"Note onset {n.onset} >= episode_end {episode_end}"
        )
        assert n.onset + n.duration <= episode_end, (
            f"Note extends to {n.onset + n.duration} > episode_end {episode_end}"
        )

    return notes
