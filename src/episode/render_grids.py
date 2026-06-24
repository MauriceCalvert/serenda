"""Grid construction / resampling and pitch-level utilities for the episode
renderer.

Leaf helpers with no dependency on the seam, knot, middle-voice or phase
modules: rhythm-grid extension/tiling/truncation, leader->follower resampling,
transform lookup, pitch-level <-> MIDI conversion, the per-voice pitch-level
range, and the degree-snap primitives.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import (
    EpisodeSpec,
    PairedSkeleton,
)
from episode.episode_solver import SolverResult
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    compute_diatonic_bounds,
    diatonic_pos_to_midi,
    parse_key,
    wrap_degree,
)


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
    phrase's final note) — UNLESS that position is the marked short of
    a dotted pair (#0019, OD-5): stretching the snap degenerates the
    figure (3/16+1/16 -> 3/16+3/16, a tresillo), so a new beat-filling
    free position is appended instead. Extension positions then fall
    on the beat grid — no notes between beats.
    """
    positions: list[tuple[Fraction, Fraction]] = list(grid.positions)
    knot_mask: list[bool] = list(grid.knot_mask)
    shorts: list[bool] = (
        list(grid.dotted_short_mask)
        if grid.dotted_short_mask is not None
        else [False] * len(positions)
    )

    last_end: Fraction = positions[-1][0] + positions[-1][1]
    beat: Fraction = Fraction(1, metre[1])

    # Snap to next beat: stretch the last position to reach it
    if last_end < target_end:
        remainder: Fraction = last_end % beat
        if remainder != Fraction(0):
            next_beat: Fraction = last_end + (beat - remainder)
            if next_beat <= target_end:
                if shorts[-1]:
                    # The snap keeps its duration; the gap to the next
                    # beat becomes a fresh free position.
                    positions.append((last_end, next_beat - last_end))
                    knot_mask.append(False)
                    shorts.append(False)
                else:
                    prev_onset, prev_dur = positions[-1]
                    positions[-1] = (
                        prev_onset, prev_dur + (next_beat - last_end),
                    )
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
        shorts.append(False)
        last_end += dur
        iteration += 1

    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(knot_mask),
        transform_name=grid.transform_name,
        dotted_short_mask=tuple(shorts),
    )


def _tiled_tail_grid(
    base_durations: tuple[Fraction, ...],
    transform: TransformSpec,
    tail_onset: Fraction,
    episode_end: Fraction,
) -> TransformedGrid:
    """Free-position grid covering [tail_onset, episode_end) by TILING
    the transform's sub-beat duration pattern (#0042).

    apply_transform shapes ONE skeleton statement (~one bar); the
    directed free tail spans several bars, so the dense pattern is
    repeated to fill the whole span instead of padding the remainder
    with beat-aligned crotchets (the rhythmically dead tail). Every
    position is free -- the tail's only knots are its two explicit
    endpoints, so the joint solve stays exactly as constrained as
    before. The final tile is shortened to land on episode_end."""
    base: TransformedGrid = apply_transform(
        base_durations=base_durations, transform=transform,
    )
    pattern: tuple[Fraction, ...] = tuple(d for _o, d in base.positions)
    assert pattern, "transform produced an empty duration pattern"
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = tail_onset
    i: int = 0
    while onset < episode_end:
        dur: Fraction = pattern[i % len(pattern)]
        if onset + dur > episode_end:
            dur = episode_end - onset
        positions.append((onset, dur))
        onset += dur
        i += 1
    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(False for _ in positions),
        transform_name=transform.name,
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
    shorts: list[bool] = []

    for i, (onset, dur) in enumerate(grid.positions):
        if onset >= boundary:
            break
        end: Fraction = onset + dur
        if end > boundary:
            dur = boundary - onset
        positions.append((onset, dur))
        knot_mask.append(grid.knot_mask[i])
        shorts.append(grid.short_at(index=i))

    assert len(positions) > 0, (
        f"_truncate_grid: all positions at or after boundary {boundary}"
    )
    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(knot_mask),
        transform_name=grid.transform_name,
        dotted_short_mask=tuple(shorts),
    )


def _follower_rep_grid(
    base_durations: tuple[Fraction, ...],
    transform: TransformSpec,
    rep_onset: Fraction,
    rep_end: Fraction,
    extend: bool,
    metre: tuple[int, int],
) -> TransformedGrid:
    """The follower's grid for one repetition (#0024): the transformed
    material, EXTENDED with beat-aligned free positions to *rep_end*
    when this span closes the episode — the leader's grid always
    extends, and a truncate-only follower runs out of material there,
    collapsing the texture to a bars-long solo — then truncated to
    the boundary (a lower line longer than the span still ends at it).
    Shared by the main follower path and both soft fallbacks (M005)."""
    grid: TransformedGrid = apply_transform(
        base_durations=base_durations, transform=transform,
        onset_offset=rep_onset,
    )
    if extend:
        grid = _extend_grid(grid=grid, target_end=rep_end, metre=metre)
    return _truncate_grid(grid=grid, boundary=rep_end)


def _snap_pl_to_degree(
    pl: int,
    desired_degree: int,
    opening_degree: int,
) -> int:
    """Nearest pitch level to *pl* whose emitted degree (in the frame
    anchored at *opening_degree*) is *desired_degree*. A degree recurs
    every 7 pitch levels, so a match exists within +/-3."""
    for delta in (0, -1, 1, -2, 2, -3, 3):
        candidate: int = pl + delta
        if ((opening_degree - 1 + candidate) % 7) + 1 == desired_degree:
            return candidate
    assert False, "unreachable: every degree recurs within 7 pitch levels"


def _nearest_pl_for_degrees(
    pl: int,
    degrees: frozenset[int],
    opening_degree: int,
) -> int:
    """Nearest pitch level to *pl* landing on any of *degrees*."""
    assert degrees, "empty target degree set"
    candidates: list[int] = [
        _snap_pl_to_degree(pl=pl, desired_degree=d, opening_degree=opening_degree)
        for d in sorted(degrees)
    ]
    return min(candidates, key=lambda c: (abs(c - pl), c))


def _pl_range_and_octave(
    spec: EpisodeSpec,
    voice: int,
    opening_degree: int,
    key: str,
    instrument_range: tuple[int, int],
) -> tuple[int, int, int]:
    """Pitch-level range AND the anchor octave it is measured in.

    The planner's opening_octave was assigned for the voice's
    UNTRANSPOSED line opening; per-repetition sequential transposition
    (and voice exchange) can hand this function a wrapped opening
    degree whose pitch at that octave falls outside the register —
    compute_diatonic_bounds would assert. The anchor only fixes the
    pl-zero reference, so re-anchor deterministically: try octaves by
    distance from the planned one (lower first on ties), widening the
    register by semitone steps only if no octave lands inside.

    The returned octave is the frame the (pl_lo, pl_hi) are relative to
    (`base_pos = octave * 7 + (opening_degree - 1)`). A caller that realises
    pitches from these bounds MUST anchor on this octave, not the planner's —
    they differ whenever the re-anchoring fired (e.g. a layered interior voice
    whose anchor key differs from the planner's). _compute_pl_range discards
    it, which is correct only for callers whose planned octave is always the
    chosen one (the skeleton-pinned outer voices)."""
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
                pl_lo, pl_hi = compute_diatonic_bounds(
                    lo=lo_w, hi=hi_w,
                    root_pc=root_pc, mode=mode,
                    opening_degree=opening_degree,
                    opening_octave=o,
                )
                return pl_lo, pl_hi, o
    assert False, (
        f"No anchor octave for degree {opening_degree} near register "
        f"({lo_midi}, {hi_midi}) in {key!r}"
    )


def _compute_pl_range(
    spec: EpisodeSpec,
    voice: int,
    opening_degree: int,
    key: str,
    instrument_range: tuple[int, int],
) -> tuple[int, int]:
    """Pitch-level range for a skeleton-pinned voice (the chosen anchor octave
    is the planner's, so it is discarded; see _pl_range_and_octave)."""
    pl_lo, pl_hi, _o = _pl_range_and_octave(
        spec=spec, voice=voice, opening_degree=opening_degree,
        key=key, instrument_range=instrument_range,
    )
    return pl_lo, pl_hi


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


def _resample_pre_attack_pls(
    result: SolverResult,
    source_grid: list[tuple[Fraction, Fraction]],
    target_grid: list[tuple[Fraction, Fraction]],
) -> tuple[int, ...]:
    """For each target onset, the source pitch level at the latest source
    ATTACK STRICTLY BEFORE it — the leader's vertical at the common offset
    just before this voice attacks. Differs from _resample_to_grid (which
    takes the note sounding AT the onset) only when a source attack lands
    between two target onsets; then it captures that intervening leader
    move so the parallel check sees it (#0023 realised-parallel leak). At
    the first target onset there is no earlier attack, so it returns the
    opening value (unused: the solver evaluates transitions from t>=1)."""
    pre_pls: list[int] = []
    for t_onset, _ in target_grid:
        idx: int = 0
        for i, (s_onset, _) in enumerate(source_grid):
            if s_onset < t_onset:
                idx = i
            else:
                break
        pre_pls.append(result.pitch_levels[idx])
    return tuple(pre_pls)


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
