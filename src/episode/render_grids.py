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
    VoiceCapability,
)
from episode.episode_solver import EpisodeKnot, SolverResult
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


def best_octave_shift_into_compass(
    pitches: list[int], compass: tuple[int, int]
) -> int:
    """The whole-octave shift (in OCTAVES, may be negative) that, applied to
    every pitch, minimises the line's total breach of *compass*, preferring no
    shift.

    #0079 / #0111 (D010 prevent, A006, L025): the capability-first REGISTER
    AUTHORITY (`seat_voice`) uses this ONCE, pre-solve, to seat a voice's
    structural knots inside its instrument compass -- deterministic (ties to the
    smaller shift, then the lower placement), never a per-note proximity guess;
    the contour is preserved exactly. On a wide single-body keyboard compass the
    zero shift always wins, so the keyboard anchor is unchanged. Voice-agnostic
    (D011): the compass is the only input. The unit is octaves so callers in
    pitch-level space (x7 positions) and MIDI space (x12 semitones) share one
    selection (A007). The entry path (`entry_renderer`) also reads it for its own
    seat; it lives here in the leaf grid module so every renderer imports it
    without a cycle."""
    lo, hi = compass

    def breach(shift: int) -> int:
        return sum(
            max(0, lo - (p + 12 * shift)) + max(0, (p + 12 * shift) - hi)
            for p in pitches
        )

    # -8..8 covers every reachable MIDI octave for any real range.
    best: tuple[int, int, int] = min(
        (breach(shift), abs(shift), shift) for shift in range(-8, 9)
    )
    return best[2]


# The pl-frame compass scan window (#0111 Stage 2.1): a generous bound around
# any anchor, covering every real instrument compass at any octave the planner
# anchors to (8+ octaves either side). Module-private; a single function uses it.
_CAPABILITY_SCAN_PLS: int = 60


def capability_pl_bounds(
    base_pos: int,
    capability: VoiceCapability,
    root_pc: int,
    scale: tuple[int, ...],
) -> tuple[int, int, frozenset[int] | None]:
    """The voice's capability expressed in its OWN base_pos pitch-level frame
    (#0111 Stage 2.1): `(comp_low, comp_high, allowed_pls)`, the inclusive pl band
    whose realised pitch `diatonic_pos_to_midi(base_pos + pl)` lies inside the
    instrument compass, plus -- for a natural brass -- the gapped set of in-series
    pls (`None` for every chromatic body and the keyboard, where the band IS the
    allowed set). The episode solver enumerates legal pls in THIS frame, so a
    candidate is in-capability iff it falls in the band (and, brass, the set) --
    the per-note analogue of the subject's #0098 span clamp lifted to the line.

    Frame-correct BY CONSTRUCTION: it uses the solver's own `base_pos`, so the
    bound never disagrees with the realised octave (the #0110 multi-frame defect
    is impossible here). `diatonic_pos_to_midi` is monotonic in position, so a
    bounded scan finds the band edges with no `compute_diatonic_bounds` opening
    assert -- a tight consort with a drifted opening degree cannot crash this. For
    a keyboard `capability.compass` is the wide body-union, so the band covers
    every pl the solver enumerates and the bound is inert (byte-identical)."""
    lo_midi, hi_midi = capability.compass
    assert lo_midi <= hi_midi, f"empty capability compass {capability.compass}"
    comp_low: int | None = None
    comp_high: int | None = None
    for pl in range(-_CAPABILITY_SCAN_PLS, _CAPABILITY_SCAN_PLS + 1):
        midi: int = diatonic_pos_to_midi(
            pos=base_pos + pl, root_pc=root_pc, scale=scale,
        )
        if lo_midi <= midi <= hi_midi:
            if comp_low is None:
                comp_low = pl
            comp_high = pl
    assert comp_low is not None and comp_high is not None, (
        f"no pitch level within +/-{_CAPABILITY_SCAN_PLS} of base_pos {base_pos} "
        f"realises inside compass {capability.compass} (root_pc {root_pc}); the "
        f"anchor is unreachable on this instrument -- fix the register planner"
    )
    if capability.playable_pitches is None:
        return comp_low, comp_high, None
    allowed_pls: frozenset[int] = frozenset(
        pl for pl in range(comp_low, comp_high + 1)
        if diatonic_pos_to_midi(pos=base_pos + pl, root_pc=root_pc, scale=scale)
        in capability.playable_pitches
    )
    return comp_low, comp_high, allowed_pls


def seat_voice(
    base_pos: int,
    knots: "list[EpisodeKnot]",
    capability: VoiceCapability,
    root_pc: int,
    scale: tuple[int, ...],
) -> tuple[int, int, int, frozenset[int] | None]:
    """The capability-first REGISTER AUTHORITY (#0111 Stage 2.3): decide a
    voice's register ONCE, pre-solve, from its built knots against the
    instrument capability. Returns `(seat_octaves, comp_low, comp_high,
    allowed_pls)` where `seat_octaves` is the whole-octave shift that seats the
    knots' realised pitches inside the compass and the `comp_*` band is the
    capability bound in the SEATED frame (the pl values `p` -- offsets from the
    voice's `base_pos` -- whose emit-realised pitch `base_pos + 7*seat + p` lies
    in compass).

    This replaces the post-solve emit-time seat (`_anchor_pos_in_compass`, #0110):
    the whole-octave placement is now ONE decision read by the solver bound (the
    free enumeration is filtered to `comp_*`), by the realised line (the rep
    stores `opening_octave + seat`), and nowhere re-decided. A whole-octave seat
    fixes OFFSET; the SPAN is held in-compass by the enumeration bound and, at the
    line's structural level, by the subject/CS span clamps (#0098 / Stage 1), so a
    line wider than the compass surfaces as a residual fault, never papered over
    (D008). Keyboard: the wide body-union compass contains the knots at the
    planner octave, so `seat == 0`, the band covers the whole line, and the
    voice's anchor + enumeration are unchanged (byte-identical)."""
    knot_pitches: list[int] = [
        diatonic_pos_to_midi(pos=base_pos + k.pitch_level, root_pc=root_pc, scale=scale)
        for k in knots
    ]
    seat: int = best_octave_shift_into_compass(
        pitches=knot_pitches, compass=capability.compass,
    )
    comp_low, comp_high, allowed = capability_pl_bounds(
        base_pos=base_pos + 7 * seat,
        capability=capability, root_pc=root_pc, scale=scale,
    )
    return seat, comp_low, comp_high, allowed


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
