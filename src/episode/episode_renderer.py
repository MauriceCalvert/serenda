"""Render an EpisodeSpec to Notes via solver-based voice generation.

For each repetition: transpose skeleton, apply rhythm transform, call
episode_solver for leader then follower.  See
docs/Tier4_Specs/episode_renderer_v2.md.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from fractions import Fraction

from checker.piece_checker import find_pair_parallels, is_parallel_perfect_pair
from common.constants import EPISODE_SOFT_KNOT_PULL, EPISODE_SOFT_KNOT_WINDOW
from common.domain import (
    EpisodeSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    HarmonicSlot,
    Note,
    PairedSkeleton,
    Scoring,
)
from common.treatment_table import pedal_type
from episode.episode_solver import (
    TRITONE_PAIRS_MAJOR,
    TRITONE_PAIRS_MINOR,
    EpisodeKnot,
    ExistingVoiceGrid,
    PairVoiceInput,
    SolverResult,
    classify_beat,
    load_solver_config,
    solve_episode_pair,
    solve_episode_voice,
)
from episode.figure_select import (
    DENSITY_BY_TRANSFORM_TYPE,
    figure_targets_for_voice,
)
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
    load_transforms,
)
from episode.episode_planner import _statement_span
from planner.harmonic_planner import (
    chord_degrees_in_frame,
    natural_scale_pcs,
    slot_at,
    spell_lines,
)
from tracer import get_tracer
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


@dataclass(frozen=True)
class StartSeam:
    """Start-side seam contract for an episode's first repetition
    (#0008): the previous section's closing vertical and the leader's
    first sounded pitch, in natural-scale MIDI. The #0017 follower
    re-derivation excludes first-knot candidates that would complete
    a D013 parallel across the seam. Naturals are compared — grid
    spelling can later shift a pitch one semitone; the piece checker
    remains the authority."""
    prev_leader_midi:   int
    prev_follower_midi: int
    leader_first_midi:  int
    follower_base_pos:  int  # follower anchor: octave * 7 + (opening_degree - 1)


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


def _seam_safe_final_pl(
    base_pl: int,
    opening_degree: int,
    base_pos: int,
    other_final_midi: int,
    next_self_midi: int,
    next_other_midi: int,
    chord_tiers: tuple[frozenset[int], ...],
    pl_bounds: tuple[int, int],
    root_pc: int,
    scale: tuple[int, ...],
) -> int | None:
    """End-side seam contract (#0008): the nearest pitch level to
    *base_pl* (snap radius, earlier tiers first) whose final vertical
    against *other_final_midi* does not complete a D013 parallel into
    the next section's opening (next_self over next_other, same voice
    order as self/other). Octave alternatives cannot help — interval
    class is octave-invariant — so escaping the veto means changing
    the DEGREE, and the tiers keep that change harmonic (root/third,
    full chord, any degree). None when every candidate is vetoed."""
    lo, hi = pl_bounds
    for tier in chord_tiers:
        candidates: list[int] = sorted(
            {
                _snap_pl_to_degree(
                    pl=base_pl, desired_degree=d,
                    opening_degree=opening_degree,
                )
                for d in tier
            },
            key=lambda c: (abs(c - base_pl), c),
        )
        for cand in candidates:
            if not lo <= cand <= hi:
                continue
            cand_midi: int = diatonic_pos_to_midi(
                pos=base_pos + cand, root_pc=root_pc, scale=scale,
            )
            if not is_parallel_perfect_pair(
                a1=cand_midi, b1=other_final_midi,
                a2=next_self_midi, b2=next_other_midi,
            ):
                return cand
    return None


def _end_seam_chord_tiers(
    harmonic_grid: HarmonicGrid,
    onset: Fraction,
    frame_key: str,
) -> tuple[frozenset[int], ...]:
    """Degree tiers for the end-seam veto, mirroring the #0017
    re-derivation's relaxation: root/third, full chord, any degree."""
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=onset)
    return (
        _slot_root_third_degrees(slot=slot, frame_key=frame_key),
        chord_degrees_in_frame(slot=slot, frame_key=frame_key),
        frozenset(range(1, 8)),
    )


def _end_seam_follower_knots(
    f_knots: list[EpisodeKnot],
    leader_final_midi: int,
    next_leader_midi: int,
    next_follower_midi: int,
    lower_opening: int,
    follower_base_pos: int,
    pl_low: int,
    pl_high: int,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    bar_length: Fraction,
) -> list[EpisodeKnot]:
    """End-side seam contract for the last repetition's follower
    (#0008): when the episode's final vertical would complete a D013
    parallel into the next stamp's opening, the follower's final knot
    moves to the nearest chord-tone pitch level that breaks the pair
    (the leader's final is its own knot — moving one voice suffices).
    Unresolvable seams are traced and left to the checker (D015)."""
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )
    last: EpisodeKnot = f_knots[-1]
    final_midi: int = diatonic_pos_to_midi(
        pos=follower_base_pos + last.pitch_level,
        root_pc=root_pc, scale=scale,
    )
    if not is_parallel_perfect_pair(
        a1=leader_final_midi, b1=final_midi,
        a2=next_leader_midi, b2=next_follower_midi,
    ):
        return f_knots
    safe: int | None = _seam_safe_final_pl(
        base_pl=last.pitch_level,
        opening_degree=lower_opening,
        base_pos=follower_base_pos,
        other_final_midi=leader_final_midi,
        next_self_midi=next_follower_midi,
        next_other_midi=next_leader_midi,
        chord_tiers=_end_seam_chord_tiers(
            harmonic_grid=harmonic_grid, onset=last.onset,
            frame_key=frame_key,
        ),
        pl_bounds=(pl_low, pl_high),
        root_pc=root_pc, scale=scale,
    )
    bar: int = int(last.onset / bar_length) + 1
    if safe is None or safe == last.pitch_level:
        get_tracer().trace_decision(
            f"L2e Episode bar {bar}: end-seam veto unresolved — every "
            f"candidate completes the parallel; left to the checker "
            f"(#0008)"
        )
        return f_knots
    out: list[EpisodeKnot] = list(f_knots)
    out[-1] = EpisodeKnot(
        onset=last.onset,
        degree=((lower_opening - 1 + safe) % 7) + 1,
        pitch_level=safe,
    )
    get_tracer().trace_decision(
        f"L2e Episode bar {bar}: follower final knot pl "
        f"{last.pitch_level} -> {safe} vetoes the seam parallel into "
        f"the next stamp (#0008)"
    )
    return out


def _span_is_dominant_prep(
    harmonic_grid: HarmonicGrid,
    start: Fraction,
    end: Fraction,
) -> bool:
    """True iff every slot overlapping [start, end) is dominant prep."""
    assert start < end
    covered: bool = False
    for s in harmonic_grid.slots:
        if s.end <= start or s.start >= end:
            continue
        covered = True
        if not s.is_dominant_prep:
            return False
    return covered


def _pedal_anchor(
    spec: EpisodeSpec,
    key: str,
    span_start: Fraction,
    follower_voice: int,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> tuple[int, int]:
    """(degree, octave) of the dominant pedal pitch for a prep span
    (extracted from _pedal_follower for the end-seam veto, #0008 —
    the pedal pitch is fixed, so the seam contract must know it
    before the leader's tail knot is built)."""
    slot = slot_at(grid=harmonic_grid, onset=span_start)
    degree_index: int = (
        4 if pedal_type(name="pedal_dominant") == "dominant" else 0
    )
    pedal_pc: int = natural_scale_pcs(key=slot.local_key)[degree_index]
    frame_pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    assert pedal_pc in frame_pcs, (
        f"dominant pedal pc {pedal_pc} of {slot.local_key!r} is not "
        f"diatonic to the episode frame {key!r}"
    )
    degree: int = frame_pcs.index(pedal_pc) + 1

    lo, hi = spec.register[follower_voice]
    inst = scoring.assignments[follower_voice]
    lo = max(lo, inst.sounding_low)
    hi = min(hi, inst.sounding_high)
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    octave: int | None = None
    for o in range(1, 9):
        midi: int = diatonic_pos_to_midi(
            pos=o * 7 + (degree - 1), root_pc=root_pc, scale=scale,
        )
        if lo <= midi <= hi:
            octave = o
            break
    assert octave is not None, (
        f"no octave places the dominant pedal (degree {degree} of "
        f"{key!r}) inside register ({lo}, {hi})"
    )
    return degree, octave


def _pedal_follower(
    spec: EpisodeSpec,
    key: str,
    span_start: Fraction,
    span_end: Fraction,
    follower_voice: int,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    bar_length: Fraction,
) -> tuple[SolverResult, TransformedGrid, int, int]:
    """Dominant pedal for the follower over a prep span (item 4).

    One re-struck note per bar segment on the pedal root of the
    prep's local key (the V/V slot sounds over the same pedal — the
    classic dominant-pedal idiom). The pedal's TYPE comes from the
    treatment table (v1_4 M7, OD-6): pedal_dominant declares
    pedal_type: dominant, which selects the 5th degree; a tonic pedal
    would select the 1st. Returns (result, grid, opening_degree,
    opening_octave); pitch levels are all zero so the anchor IS the
    pedal pitch. _tie_suspensions merges the bar attacks into held
    notes (bar starts are strong beats)."""
    degree, octave = _pedal_anchor(
        spec=spec, key=key, span_start=span_start,
        follower_voice=follower_voice,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )

    positions: list[tuple[Fraction, Fraction]] = []
    t: Fraction = span_start
    while t < span_end:
        bar_end: Fraction = ((t // bar_length) + 1) * bar_length
        seg_end: Fraction = min(bar_end, span_end)
        positions.append((t, seg_end - t))
        t = seg_end
    n: int = len(positions)
    result: SolverResult = SolverResult(
        degrees=tuple([degree] * n),
        pitch_levels=tuple([0] * n),
        total_cost=0.0,
        cost_breakdown=tuple({} for _ in range(n)),
    )
    grid: TransformedGrid = TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple([False] * n),
        transform_name="pedal_dominant",
    )
    return result, grid, degree, octave


def _slot_root_third_degrees(
    slot: HarmonicSlot,
    frame_key: str,
) -> frozenset[int]:
    """The slot chord's root and third as 1-based degrees of
    *frame_key*'s natural scale — the #0017 re-derivation targets (the
    fifth is excluded so re-derived knots carry the chord's identity,
    not its hollow frame). Raised chord pcs map to their natural
    degree, as in chord_degrees_in_frame. Falls back to the full chord
    set when the root or third does not survive the frame mapping."""
    chord_degs: frozenset[int] = chord_degrees_in_frame(
        slot=slot, frame_key=frame_key,
    )
    assert chord_degs, (
        f"slot at {slot.start} maps to no degrees in frame {frame_key!r}"
    )
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    root_deg: int | None = None
    for d in range(1, 8):
        if pcs[d - 1] == slot.root_pc:
            root_deg = d
            break
    if root_deg is None:
        for d in range(1, 8):
            if (pcs[d - 1] + 1) % 12 == slot.root_pc:
                root_deg = d
                break
    if root_deg is None:
        return chord_degs
    out: frozenset[int] = frozenset(
        d for d in (root_deg, wrap_degree(d=root_deg + 2)) if d in chord_degs
    )
    return out if out else chord_degs


def _decouple_locked_knots(
    f_knots: list[EpisodeKnot],
    f_grid: TransformedGrid,
    leader_pls: tuple[int, ...],
    leader_degrees: tuple[int, ...],
    lower_opening: int,
    pl_low: int,
    pl_high: int,
    follower_is_above: bool,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    metre: tuple[int, int],
    rep_onset: Fraction,
    bar_length: Fraction,
    start_seam: StartSeam | None = None,
) -> list[EpisodeKnot]:
    """#0017: a follower whose knots copy the leader's contour at one
    constant offset (octave doubling included as offset 0) pins the
    solver into planing — no cost can escape a pinned position, so a
    densely knotted follower renders as faux-bourdon. When more than
    half the knots sit at a single offset from the resampled leader,
    every knot is re-derived from its slot's chord tones: the nearest
    root or third on the follower's own SIDE of the leader (below for
    the lower voice, above for the upper — L004), never closer than a
    third, with consecutive knots forbidden to repeat a pitch level.
    The vertical interval then varies with the harmony instead of
    photocopying the contour (D004), and every knot is a chord tone
    of its slot. If a single offset still covers more than half the
    knots afterwards (the leader itself riding the chord), the knot
    mask is thinned to strong beats plus the structural endpoints so
    the solver can move contrarily between them. Deterministic and
    traced."""
    onset_to_idx: dict[Fraction, int] = {
        onset: i for i, (onset, _d) in enumerate(f_grid.positions)
    }
    root_pc, mode = parse_key(key=frame_key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )
    first_grid_onset: Fraction = f_grid.positions[0][0]
    tritone_pairs: frozenset[frozenset[int]] = (
        TRITONE_PAIRS_MAJOR if mode == "major" else TRITONE_PAIRS_MINOR
    )

    def dominant_offset(knots: list[EpisodeKnot]) -> tuple[int, int]:
        offsets: list[int] = [
            k.pitch_level - leader_pls[onset_to_idx[k.onset]]
            for k in knots
            if k.onset in onset_to_idx
        ]
        assert offsets, "follower knots share no onsets with the grid"
        best: int = min(set(offsets), key=lambda o: (-offsets.count(o), o))
        return best, offsets.count(best)

    offset, count = dominant_offset(f_knots)
    if count * 2 <= len(f_knots):
        return f_knots

    bar: int = int(rep_onset / bar_length) + 1
    sign: int = 1 if follower_is_above else -1
    rederived: list[EpisodeKnot] = []
    prev_pl: int | None = None
    prev_iv: int | None = None
    for k in f_knots:
        idx: int | None = onset_to_idx.get(k.onset)
        if idx is None:
            rederived.append(k)
            continue
        lead_pl: int = leader_pls[idx]
        lead_deg: int = leader_degrees[idx]
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=k.onset)
        targets: frozenset[int] = _slot_root_third_degrees(
            slot=slot, frame_key=frame_key,
        )

        knot_is_strong: bool = classify_beat(onset=k.onset, metre=metre) == "strong"

        def interval_class(pl: int) -> int:
            return ((((lower_opening - 1 + pl) % 7) + 1) - lead_deg) % 7

        # A two-octave window on the follower's side of the leader
        # (starting a third away) visits every degree twice, so the
        # anti-repetition rule below always has an octave-displaced
        # alternative. Candidates stay inside the voice's pl range
        # (the solver widens its bounds to include every knot, so an
        # out-of-range knot would drag the whole line outside the
        # register), never form an octave/unison with the leader
        # (a pinned interval class 0 re-creates the doubling, and two
        # in a row are parallel octaves no solver pass can undo), and
        # never form the mode's TRITONE pair with the leader (v1_5
        # N5: a pinned B-over-F vertical is harmonically warranted by
        # the dominant but audibly exposed — the fifth listening's
        # "weird intervals").
        # Target degrees relax in tiers — root/third, full chord, any
        # degree — because keeping the original knot would reinstate
        # the doubling this function exists to break.

        def knot_safe(pl: int) -> bool:
            cand_deg: int = ((lower_opening - 1 + pl) % 7) + 1
            ic: int = interval_class(pl=pl)
            if ic == 0:
                return False
            # #0054: a pinned follower knot on a strong beat that forms a
            # second/seventh with the leader is an unprepared strong-beat
            # dissonance no soft cost can move (the knot has one legal
            # level). Reject the dissonant classes at the choice point so
            # the re-derivation picks a consonant chord tone instead.
            # Classes 1/6 (2nd/7th) are dissonant under inversion either
            # way; the tritone is handled below; the 4th is register-
            # dependent and left to the crossing/spacing guards.
            if knot_is_strong and ic in (1, 6):
                return False
            if frozenset({cand_deg, lead_deg}) in tritone_pairs:
                return False
            # Start-side seam contract (#0008): the FIRST knot may not
            # complete a D013 parallel from the previous section's
            # closing vertical (naturals compared; the piece checker
            # remains the authority).
            if start_seam is not None and k.onset == first_grid_onset:
                cand_midi: int = diatonic_pos_to_midi(
                    pos=start_seam.follower_base_pos + pl,
                    root_pc=root_pc, scale=scale,
                )
                if is_parallel_perfect_pair(
                    a1=start_seam.prev_leader_midi,
                    b1=start_seam.prev_follower_midi,
                    a2=start_seam.leader_first_midi,
                    b2=cand_midi,
                ):
                    return False
            return True

        chord_degs: frozenset[int] = chord_degrees_in_frame(
            slot=slot, frame_key=frame_key,
        )
        all_degs: frozenset[int] = frozenset(range(1, 8))
        candidates: list[int] = []
        for tier in (targets, chord_degs, all_degs):
            candidates = [
                lead_pl + sign * delta
                for delta in range(2, 16)
                if ((lower_opening - 1 + lead_pl + sign * delta) % 7) + 1
                in tier
                and pl_low <= lead_pl + sign * delta <= pl_high
                and knot_safe(pl=lead_pl + sign * delta)
            ]
            if candidates:
                break
        if not candidates:
            # The leader sits flush against the follower's territory;
            # keep the original knot rather than breach the register.
            rederived.append(k)
            prev_pl = k.pitch_level
            prev_iv = interval_class(pl=k.pitch_level)
            continue
        ranked: list[int] = sorted(
            candidates,
            key=lambda pl: (
                pl == prev_pl,
                # Consecutive knots on the same perfect class would be
                # parallel fifths if the solver follows the pins.
                interval_class(pl=pl) == 4 and prev_iv == 4,
                abs(pl - lead_pl),
            ),
        )
        new_pl: int = ranked[0]
        rederived.append(EpisodeKnot(
            onset=k.onset,
            degree=((lower_opening - 1 + new_pl) % 7) + 1,
            pitch_level=new_pl,
        ))
        prev_pl = new_pl
        prev_iv = interval_class(pl=new_pl)
    get_tracer().trace_decision(
        f"L2e Episode bar {bar}: follower knots contour-locked to "
        f"leader (offset {offset}, {count}/{len(f_knots)}); knots "
        f"re-derived from slot chord tones (#0017)"
    )

    offset2, count2 = dominant_offset(rederived)
    if count2 * 2 <= len(rederived):
        return rederived
    first_onset: Fraction = f_grid.positions[0][0]
    last_onset: Fraction = f_grid.positions[-1][0]
    thinned: list[EpisodeKnot] = [
        k for k in rederived
        if k.onset in (first_onset, last_onset)
        or classify_beat(onset=k.onset, metre=metre) == "strong"
    ]
    get_tracer().trace_decision(
        f"L2e Episode bar {bar}: lock persists after re-derivation "
        f"(offset {offset2}, {count2}/{len(rederived)}); knot mask "
        f"thinned to strong beats ({len(thinned)}/{len(rederived)} "
        f"knots) (#0017)"
    )
    return thinned


def _figure_targets(
    knots: list[EpisodeKnot],
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    key: str,
    mode: str,
    transform_type: str,
    phrase_start: float,
    phrase_end: float,
    cadence_onset: float,
    voice: int,
    rep_onset: Fraction,
    bar_length: Fraction,
    figure_history: dict[int, list[str]],
) -> list[int | None]:
    """Diminution-figure targets for one voice's grid (v1_4 Phase F),
    traced with the selected figure names (D003). The bass voice
    (voice 1) draws from the bass table first. *figure_history* is
    the per-voice selection accumulator across the episode's
    repetitions: it feeds the Rule of Three (no figure sequences more
    than twice in a row) and is extended here."""
    targets, names = figure_targets_for_voice(
        knots=knots, grid=grid, harmonic_grid=harmonic_grid,
        frame_key=key, mode=mode,
        density_pref=DENSITY_BY_TRANSFORM_TYPE[transform_type],
        phrase_start=phrase_start, phrase_end=phrase_end,
        cadence_onset=cadence_onset, bass=(voice == 1),
        recent=tuple(figure_history.get(voice, [])),
    )
    if names:
        get_tracer().trace_decision(
            f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
            f"v{voice} figures {names} (Phase F)"
        )
        figure_history.setdefault(voice, []).extend(names)
    return targets


def _prepare_follower(
    lower_deg_t: tuple[int, ...],
    lower_pls_t: tuple[int, ...],
    f_grid: TransformedGrid,
    leader_result: SolverResult,
    leader_grid: TransformedGrid,
    pl_low: int,
    pl_high: int,
    lower_opening: int,
    follower_is_above: bool,
    harmonic_grid: HarmonicGrid,
    key: str,
    metre: tuple[int, int],
    rep_onset: Fraction,
    bar_length: Fraction,
    start_seam: StartSeam | None = None,
) -> tuple[list[EpisodeKnot], tuple[int, ...], tuple[int, ...]]:
    """Follower knots plus the resampled leader for one repetition:
    build knots from the sliced skeleton, register-shift them, then
    decouple contour-locked knots (#0017), excluding first-knot
    candidates that complete a seam parallel when a start_seam is
    given (#0008). Shared by the main follower path and both
    soft-fallback paths — the lock pathology is the same in all three
    (M005)."""
    f_knots: list[EpisodeKnot] = _build_knots(
        degrees=lower_deg_t, pitch_levels=lower_pls_t, grid=f_grid,
    )
    _, f_knots = _octave_shift_if_needed(
        pitch_levels=lower_pls_t, knots=f_knots,
        pl_low=pl_low, pl_high=pl_high,
    )
    resampled_degs, resampled_pls = _resample_to_grid(
        result=leader_result,
        source_grid=list(leader_grid.positions),
        target_grid=list(f_grid.positions),
    )
    f_knots = _decouple_locked_knots(
        f_knots=f_knots, f_grid=f_grid, leader_pls=resampled_pls,
        leader_degrees=resampled_degs,
        lower_opening=lower_opening, pl_low=pl_low, pl_high=pl_high,
        follower_is_above=follower_is_above,
        harmonic_grid=harmonic_grid, frame_key=key, metre=metre,
        rep_onset=rep_onset, bar_length=bar_length,
        start_seam=start_seam,
    )
    return f_knots, resampled_degs, resampled_pls


def _grid_chord_context(
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> list[frozenset[int]]:
    """Chord-tone context per grid position from the HarmonicGrid.

    Replaces the v1 per-repetition transposed numerals (v1_2_plan
    Phase H item 1): each position reads the slot sounding at its
    absolute onset, converted into *frame_key* degrees so the solver
    compares like with like."""
    return [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=onset),
            frame_key=frame_key,
        )
        for onset, _dur in grid.positions
    ]


def _grid_leading_tone_context(
    grid: TransformedGrid,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> list[int | None]:
    """Leading-tone degree (in *frame_key*) per grid position, for the
    #0046/#0047 leading-tone bonus.

    A functioning-dominant slot (function 'D' with a raised natural pc:
    true V, dominant prep, secondary dominant) warrants a leading tone.
    The raised natural pc is mapped to its diatonic degree in the solve
    frame so the solver can be biased to sound it (spell_lines then
    raises that degree where the grid warrants the chromatic). None
    where no dominant warrants a raise (the bonus stays inert there) or
    where the raised pc is not diatonic in the frame (defensive: a
    cross-frame secondary dominant -- skip rather than misassign)."""
    frame_pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    out: list[int | None] = []
    for onset, _dur in grid.positions:
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=onset)
        lt: int | None = None
        if slot.function == "D":
            for pc in sorted(slot.raised_natural_pcs):
                if pc in frame_pcs:
                    lt = frame_pcs.index(pc) + 1
                    break
        out.append(lt)
    return out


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


def _voice_natural_notes(
    pitch_levels: tuple[int, ...],
    grid_positions: tuple[tuple[Fraction, Fraction], ...],
    open_deg: int,
    open_oct: int,
    voice: int,
    root_pc: int,
    scale: tuple[int, ...],
    episode_end: Fraction,
) -> list[Note]:
    """Natural-scale MIDI Notes for one solved voice on its grid — the
    realised surface the #0023 D013 pair gate reads. Mirrors the
    per-voice realisation in _degrees_to_notes (same base_pos, same R016
    truncation) but skips chromatic spelling: the piece checker remains
    the authority on the spelled surface (the #0008 seam convention)."""
    base_pos: int = open_oct * 7 + (open_deg - 1)
    notes: list[Note] = []
    for i, (onset, dur) in enumerate(grid_positions):
        if onset >= episode_end:
            break
        pos: int = base_pos + pitch_levels[i]
        midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
        actual_dur: Fraction = min(dur, episode_end - onset)
        if actual_dur <= Fraction(0):
            continue
        notes.append(Note(
            pitch=midi, onset=onset, duration=actual_dur,
            voice=voice, degree=((pos % 7) + 1),
        ))
    return notes


@dataclass(frozen=True)
class _VoicePlan:
    """One voice's per-repetition solve inputs (M004 sub-object of
    _RepCtx): enough to re-solve the voice on the plain skeleton when a
    realised D013 parallel must be repaired at source (#0023)."""
    voice:     int
    opening:   int                  # opening degree
    open_oct:  int
    base_pos:  int
    durations: tuple[Fraction, ...]
    degrees_t: tuple[int, ...]
    pls_t:     tuple[int, ...]
    pl_low:    int
    pl_high:   int


@dataclass(frozen=True)
class _EpisodeCtx:
    """Episode-wide constants the plain-skeleton re-solve needs (#0023):
    built once per render_episode, shared by every repetition's
    _RepCtx."""
    spec:              EpisodeSpec
    key:               str
    metre:             tuple[int, int]
    mode:              str
    harmonic_grid:     HarmonicGrid
    bar_length:        Fraction
    root_pc:           int
    scale:             tuple[int, ...]
    episode_end:       Fraction
    original_transform: TransformSpec
    prev_seam:         dict[int, int] | None
    next_seam:         dict[int, int] | None


@dataclass(frozen=True)
class _RepCtx:
    """Everything needed to re-solve ONE repetition on the plain
    skeleton (#0023 realised-D013 repair), bundled so a repetition's
    solve inputs can be stored and replayed after the fact (the
    cross-repetition boundary repair re-solves the EARLIER rep, whose
    locals are otherwise gone)."""
    episode:      _EpisodeCtx
    r:            int
    rep_onset:    Fraction
    rep_end:      Fraction
    is_last_rep:  bool
    has_free_tail: bool
    leader:       _VoicePlan
    follower:     _VoicePlan
    phrase_start: float
    phrase_end:   float


_RepSolve = tuple[SolverResult, TransformedGrid, SolverResult, TransformedGrid]


def _plain_skeleton_solve(ctx: _RepCtx) -> _RepSolve | None:
    """Re-solve one repetition with both voices on the original
    transform and figure_targets suppressed — the #0023 fallback when a
    figure pairing realises a D013 parallel at a common offset the
    per-voice solves never sampled. Mirrors the main repetition path's
    leader-then-follower construction (seams included) so the plain
    surface is still seam-safe. Returns None if a voice is infeasible
    even with the soft follower fallback (D015)."""
    ep: _EpisodeCtx = ctx.episode
    L: _VoicePlan = ctx.leader
    F: _VoicePlan = ctx.follower
    lg: TransformedGrid = apply_transform(
        base_durations=L.durations, transform=ep.original_transform,
        onset_offset=ctx.rep_onset,
    )
    lg = _extend_grid(grid=lg, target_end=ctx.rep_end, metre=ep.metre)
    l_tail_deg: int | None = None
    l_tail_pl: int | None = None
    if len(lg.positions) > len(L.durations):
        l_tail_deg = wrap_degree(
            d=L.degrees_t[-1] + ep.spec.transposition_interval,
        )
        l_tail_pl = L.pls_t[-1] + ep.spec.transposition_interval
    lk: list[EpisodeKnot] = _build_knots(
        degrees=L.degrees_t, pitch_levels=L.pls_t, grid=lg,
        final_degree=l_tail_deg, final_pl=l_tail_pl,
    )
    _, lk = _octave_shift_if_needed(
        pitch_levels=L.pls_t, knots=lk, pl_low=L.pl_low, pl_high=L.pl_high,
    )
    lr: SolverResult | None = solve_episode_voice(
        rhythm_grid=list(lg.positions), knots=lk, existing_voice=None,
        pl_low=L.pl_low, pl_high=L.pl_high, opening_degree=L.opening,
        metre=ep.metre, mode=ep.mode,
        chord_tones_per_beat=_grid_chord_context(
            grid=lg, harmonic_grid=ep.harmonic_grid, frame_key=ep.key,
        ),
        leading_tone_per_beat=_grid_leading_tone_context(
            grid=lg, harmonic_grid=ep.harmonic_grid, frame_key=ep.key,
        ),
        figure_targets=None,
        phrase_position_start=ctx.phrase_start,
        phrase_position_end=ctx.phrase_end,
    )
    if lr is None:
        return None
    start_seam: StartSeam | None = None
    if ctx.r == 0 and ep.prev_seam is not None:
        start_seam = StartSeam(
            prev_leader_midi=ep.prev_seam[L.voice],
            prev_follower_midi=ep.prev_seam[F.voice],
            leader_first_midi=diatonic_pos_to_midi(
                pos=L.base_pos + lr.pitch_levels[0],
                root_pc=ep.root_pc, scale=ep.scale,
            ),
            follower_base_pos=F.base_pos,
        )
    fg: TransformedGrid = _follower_rep_grid(
        base_durations=F.durations, transform=ep.original_transform,
        rep_onset=ctx.rep_onset, rep_end=ctx.rep_end,
        extend=ctx.is_last_rep and not ctx.has_free_tail, metre=ep.metre,
    )
    fk, rd, rp = _prepare_follower(
        lower_deg_t=F.degrees_t, lower_pls_t=F.pls_t,
        f_grid=fg, leader_result=lr, leader_grid=lg,
        pl_low=F.pl_low, pl_high=F.pl_high, lower_opening=F.opening,
        follower_is_above=(F.voice == 0),
        harmonic_grid=ep.harmonic_grid, key=ep.key, metre=ep.metre,
        rep_onset=ctx.rep_onset, bar_length=ep.bar_length,
        start_seam=start_seam,
    )
    if ctx.is_last_rep and not ctx.has_free_tail and ep.next_seam is not None:
        fk = _end_seam_follower_knots(
            f_knots=fk,
            leader_final_midi=diatonic_pos_to_midi(
                pos=L.base_pos + lr.pitch_levels[-1],
                root_pc=ep.root_pc, scale=ep.scale,
            ),
            next_leader_midi=ep.next_seam[L.voice],
            next_follower_midi=ep.next_seam[F.voice],
            lower_opening=F.opening, follower_base_pos=F.base_pos,
            pl_low=F.pl_low, pl_high=F.pl_high,
            harmonic_grid=ep.harmonic_grid, frame_key=ep.key,
            bar_length=ep.bar_length,
        )
    existing_p: ExistingVoiceGrid = ExistingVoiceGrid(
        degrees=rd, pitch_levels=rp,
        opening_degree=L.opening, is_above=(L.voice == 0),
    )
    f_chord_p: list[frozenset[int]] = _grid_chord_context(
        grid=fg, harmonic_grid=ep.harmonic_grid, frame_key=ep.key,
    )
    fr: SolverResult | None = solve_episode_voice(
        rhythm_grid=list(fg.positions), knots=fk, existing_voice=existing_p,
        pl_low=F.pl_low, pl_high=F.pl_high, opening_degree=F.opening,
        metre=ep.metre, mode=ep.mode,
        chord_tones_per_beat=f_chord_p, figure_targets=None,
        phrase_position_start=ctx.phrase_start,
        phrase_position_end=ctx.phrase_end,
    )
    if fr is None:
        fr = solve_episode_voice(
            rhythm_grid=list(fg.positions), knots=fk,
            existing_voice=existing_p,
            pl_low=F.pl_low, pl_high=F.pl_high, opening_degree=F.opening,
            metre=ep.metre, mode=ep.mode,
            chord_tones_per_beat=f_chord_p, figure_targets=None,
            phrase_position_start=ctx.phrase_start,
            phrase_position_end=ctx.phrase_end,
            hard_constraints=False,
        )
    if fr is None:
        return None
    return lr, lg, fr, fg


def _rep_realised_voices(
    ctx: _RepCtx,
    solve: _RepSolve,
) -> dict[int, list[Note]]:
    """The repetition's two voices as natural-scale MIDI Notes, keyed by
    ABSOLUTE voice index (#0023). Leader/follower swap between reps; the
    realised-pair checks compare by absolute voice."""
    lr, lg, fr, fg = solve
    ep: _EpisodeCtx = ctx.episode
    return {
        ctx.leader.voice: _voice_natural_notes(
            pitch_levels=lr.pitch_levels, grid_positions=lg.positions,
            open_deg=ctx.leader.opening, open_oct=ctx.leader.open_oct,
            voice=ctx.leader.voice, root_pc=ep.root_pc, scale=ep.scale,
            episode_end=ep.episode_end,
        ),
        ctx.follower.voice: _voice_natural_notes(
            pitch_levels=fr.pitch_levels, grid_positions=fg.positions,
            open_deg=ctx.follower.opening, open_oct=ctx.follower.open_oct,
            voice=ctx.follower.voice, root_pc=ep.root_pc, scale=ep.scale,
            episode_end=ep.episode_end,
        ),
    }


def _rep_parallels(ctx: _RepCtx, solve: _RepSolve) -> int:
    """Realised D013 parallel count within one repetition (#0023)."""
    v: dict[int, list[Note]] = _rep_realised_voices(ctx=ctx, solve=solve)
    return len(find_pair_parallels(
        a_notes=v.get(0, []), b_notes=v.get(1, []),
    ))


def _result_realised_voices(
    res: RepetitionResult,
    leader_voice: int,
    root_pc: int,
    scale: tuple[int, ...],
    episode_end: Fraction,
) -> dict[int, list[Note]]:
    """A stored RepetitionResult's two voices as natural-scale MIDI
    Notes, keyed by ABSOLUTE voice index (#0023). Reads the result's own
    opening anchors, so a pedal repetition (whose follower octave is the
    pedal's, not the skeleton's) realises correctly — the cross-rep
    boundary check reads adjacent reps from `results`."""
    return {
        leader_voice: _voice_natural_notes(
            pitch_levels=res.upper_pitch_levels, grid_positions=res.upper_grid,
            open_deg=res.upper_opening_degree, open_oct=res.upper_opening_octave,
            voice=leader_voice, root_pc=root_pc, scale=scale,
            episode_end=episode_end,
        ),
        1 - leader_voice: _voice_natural_notes(
            pitch_levels=res.lower_pitch_levels, grid_positions=res.lower_grid,
            open_deg=res.lower_opening_degree, open_oct=res.lower_opening_octave,
            voice=1 - leader_voice, root_pc=root_pc, scale=scale,
            episode_end=episode_end,
        ),
    }


def _two_result_parallels(
    res_a: RepetitionResult,
    leader_a: int,
    res_b: RepetitionResult,
    leader_b: int,
    root_pc: int,
    scale: tuple[int, ...],
    episode_end: Fraction,
) -> tuple[int, int]:
    """(boundary_count, interior_count) for two adjacent repetitions
    (#0023): realised D013 parallels over the concatenation of their
    notes per absolute voice, and the sum the two reps already carry
    alone. A boundary count above the interior sum is a cross-rep
    parallel — a trailing figure into the next rep's pinned opening (or a
    fixed pedal) that neither rep's own gate could see."""
    va: dict[int, list[Note]] = _result_realised_voices(
        res=res_a, leader_voice=leader_a, root_pc=root_pc, scale=scale,
        episode_end=episode_end,
    )
    vb: dict[int, list[Note]] = _result_realised_voices(
        res=res_b, leader_voice=leader_b, root_pc=root_pc, scale=scale,
        episode_end=episode_end,
    )
    boundary: int = len(find_pair_parallels(
        a_notes=va.get(0, []) + vb.get(0, []),
        b_notes=va.get(1, []) + vb.get(1, []),
    ))
    interior: int = (
        len(find_pair_parallels(a_notes=va.get(0, []), b_notes=va.get(1, [])))
        + len(find_pair_parallels(a_notes=vb.get(0, []), b_notes=vb.get(1, [])))
    )
    return boundary, interior


def _rep_result(
    ctx: _RepCtx,
    solve: _RepSolve,
    pedal_opening: tuple[int, int] | None,
) -> RepetitionResult:
    """Build the stored RepetitionResult from a repetition's accepted
    solve — identical to the in-loop store, factored so the #0023
    boundary repair can replace an earlier rep's result after re-solving
    it (M005)."""
    lr, lg, fr, fg = solve
    ep: _EpisodeCtx = ctx.episode
    leader_open_oct: int = ep.spec.opening_octave[ctx.leader.voice]
    if pedal_opening is not None:
        lower_open_deg, follower_open_oct = pedal_opening
    else:
        lower_open_deg = ctx.follower.opening
        follower_open_oct = ep.spec.opening_octave[ctx.follower.voice]
    return RepetitionResult(
        upper_degrees=lr.degrees,
        upper_pitch_levels=lr.pitch_levels,
        lower_degrees=fr.degrees,
        lower_pitch_levels=fr.pitch_levels,
        upper_grid=lg.positions,
        lower_grid=fg.positions,
        onset_offset=ctx.rep_onset,
        total_cost=lr.total_cost + fr.total_cost,
        upper_opening_degree=ctx.leader.opening,
        upper_opening_octave=leader_open_oct,
        lower_opening_degree=lower_open_deg,
        lower_opening_octave=follower_open_oct,
    )


def _degrees_to_notes(
    results: list[RepetitionResult],
    spec: EpisodeSpec,
    key: str,
    episode_end: Fraction,
    leader_voices: list[int],
    harmonic_grid: HarmonicGrid,
) -> list[Note]:
    """Convert all repetition results to Note objects with MIDI pitches.

    Pitch realisation: natural-scale MIDI from (pl, anchor) in the
    key's OWN mode (#0013), then the grid's chromatic spelling per
    voice line (spell_line — the OD-1/B2 raise component of L025).
    R016 truncation: notes extending beyond episode_end are
    truncated; notes starting at or after it dropped.
    """
    root_pc, key_mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if key_mode == "major" else MINOR_SCALE_ST

    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}

    for rep_idx, rep in enumerate(results):
        leader_v: int = leader_voices[rep_idx]
        follower_v: int = 1 - leader_v

        for voice, grid_positions, pls, open_deg, open_oct in (
            (leader_v, rep.upper_grid, rep.upper_pitch_levels,
             rep.upper_opening_degree, rep.upper_opening_octave),
            (follower_v, rep.lower_grid, rep.lower_pitch_levels,
             rep.lower_opening_degree, rep.lower_opening_octave),
        ):
            base_pos: int = open_oct * 7 + (open_deg - 1)
            for i, (onset, dur) in enumerate(grid_positions):
                if onset >= episode_end:
                    break
                deg, _oct, midi = _pl_to_midi(
                    pl=pls[i], base_pos=base_pos,
                    root_pc=root_pc, scale=scale,
                )
                actual_dur: Fraction = min(dur, episode_end - onset)
                if actual_dur <= Fraction(0):
                    continue
                raw.setdefault(voice, []).append((onset, actual_dur, deg, midi))

    notes: list[Note] = []
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = (
        sorted(raw.items())
    )
    for _voice, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled_lines: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, _g, m in items], [o for o, _d, _g, _m in items])
            for _voice, items in ordered
        ],
        grid=harmonic_grid,
    )
    for (voice, items), spelled in zip(ordered, spelled_lines):
        for (onset, dur, deg, _nat), pitch in zip(items, spelled):
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur,
                voice=voice, degree=deg,
            ))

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
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: dict[int, int] | None = None,
    next_seam: dict[int, int] | None = None,
) -> list[Note]:
    """Render a complete episode to Note objects.

    Returns notes for both voices with absolute onsets, MIDI pitches,
    and voice indices.  Notes are sorted by onset then voice.

    Mode is derived from spec.from_key (#0013): a journey area whose
    mode differs from the home key (vi in major, III in minor) must
    render in ITS OWN scale, not the brief's.

    prev_seam / next_seam (#0008 seam contract, voice-indexed MIDI):
    the adjacent sections' verticals at the common offsets nearest the
    episode's boundaries. The driver renders every stamp first and
    threads them here; the episode then refuses start- and end-side
    pitch choices that would complete a D013 parallel across the seam
    (start: the #0017 first-knot re-derivation; end: the free-tail
    targets, the last leader tail knot over a pedal, and the last
    follower knot). None disables the corresponding veto.

    Asserts: R016 — no note extends beyond the episode's end boundary.
    """
    episode_onset: Fraction = (spec.start_bar - 1) * bar_length
    episode_end: Fraction = episode_onset + spec.bars * bar_length
    key: str = spec.from_key
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )
    beat: Fraction = Fraction(1, metre[1])

    transforms: list[TransformSpec] = load_transforms()
    # The figure-selection cadence zone matches the solver's own
    # (cadential_safe gates where the solver opens its cadence pull).
    cadence_onset: float = load_solver_config().cadence_onset

    statement_span: Fraction = _statement_span(skeleton=spec.skeleton, metre=metre)

    exchange_at: int = spec.exchange_at if spec.exchange_at is not None else spec.repetition_count

    cumulative_offset: Fraction = Fraction(0)
    results: list[RepetitionResult] = []
    leader_voices: list[int] = []
    # Per-voice figure selections across the whole episode (M5b): the
    # Rule of Three reads this so no figure sequences more than twice.
    figure_history: dict[int, list[str]] = {}

    # #0023 realised-D013 repair context, built once: the plain-skeleton
    # re-solve needs these episode-wide constants. The previous rep's
    # context and accepted solve are threaded across iterations for the
    # cross-repetition boundary look-back.
    episode_ctx: _EpisodeCtx = _EpisodeCtx(
        spec=spec, key=key, metre=metre, mode=mode,
        harmonic_grid=harmonic_grid, bar_length=bar_length,
        root_pc=root_pc, scale=scale, episode_end=episode_end,
        original_transform=_get_transform(name="original", transforms=transforms),
        prev_seam=prev_seam, next_seam=next_seam,
    )
    prev_ctx: _RepCtx | None = None
    prev_solve: _RepSolve | None = None
    prev_pedal: bool = False

    for r in range(spec.repetition_count):

        # Determine leader for this repetition
        leader_voice: int = (
            spec.lead_voice if r < exchange_at else 1 - spec.lead_voice
        )
        follower_voice: int = 1 - leader_voice

        rep_onset: Fraction = episode_onset + cumulative_offset
        is_last_rep: bool = (r == spec.repetition_count - 1)
        has_free_tail: bool = spec.target_pitch_level is not None
        rep_end: Fraction = min(
            episode_end if is_last_rep and not has_free_tail else rep_onset + statement_span,
            episode_end,
        )
        n_notes: int = spec.fragmentation_schedule[r]

        # A repetition lying wholly inside a dominant-prep zone gets a
        # pedal follower (Phase H item 4) — and the pedal belongs in
        # the BASS: when the planned leader is the lower voice, roles
        # swap for this repetition so the sequence material rides above
        # the dominant pedal, not under it.
        is_prep_rep: bool = _span_is_dominant_prep(
            harmonic_grid=harmonic_grid, start=rep_onset, end=rep_end,
        )
        if is_prep_rep and follower_voice != 1:
            leader_voice, follower_voice = follower_voice, leader_voice
        leader_voices.append(leader_voice)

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

        # Seam contract anchors (#0008): the boundary vetoes convert
        # pitch levels with the same anchors _degrees_to_notes uses
        # (spec.opening_octave), so the vetoed verticals are the
        # naturals that will actually sound.
        leader_base_pos: int = (
            spec.opening_octave[leader_voice] * 7 + (upper_opening - 1)
        )
        follower_base_pos: int = (
            spec.opening_octave[follower_voice] * 7 + (lower_opening - 1)
        )

        # #0023 repair context for this repetition (stored for the
        # cross-repetition boundary look-back, which re-solves an
        # earlier rep after its locals are gone).
        rep_ctx: _RepCtx = _RepCtx(
            episode=episode_ctx, r=r,
            rep_onset=rep_onset, rep_end=rep_end,
            is_last_rep=is_last_rep, has_free_tail=has_free_tail,
            leader=_VoicePlan(
                voice=leader_voice, opening=upper_opening,
                open_oct=spec.opening_octave[leader_voice],
                base_pos=leader_base_pos, durations=upper_dur,
                degrees_t=upper_deg_t, pls_t=upper_pls_t,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
            ),
            follower=_VoicePlan(
                voice=follower_voice, opening=lower_opening,
                open_oct=spec.opening_octave[follower_voice],
                base_pos=follower_base_pos, durations=lower_dur,
                degrees_t=lower_deg_t, pls_t=lower_pls_t,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
            ),
            phrase_start=phrase_start, phrase_end=phrase_end,
        )

        def _start_seam_for(leader_res: SolverResult) -> StartSeam | None:
            """Start-side contract: only the episode's FIRST repetition
            abuts the previous section."""
            if r != 0 or prev_seam is None:
                return None
            return StartSeam(
                prev_leader_midi=prev_seam[leader_voice],
                prev_follower_midi=prev_seam[follower_voice],
                leader_first_midi=diatonic_pos_to_midi(
                    pos=leader_base_pos + leader_res.pitch_levels[0],
                    root_pc=root_pc, scale=scale,
                ),
                follower_base_pos=follower_base_pos,
            )

        # 5. Solve both voices.  If either fails, back off both to original.
        pedal_opening: tuple[int, int] | None = None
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
                if (
                    is_prep_rep and is_last_rep and not has_free_tail
                    and next_seam is not None
                ):
                    # End-side seam contract over a pedal (#0008): the
                    # lower pitch is the fixed pedal, so the leader's
                    # tail knot is the only veto point at this seam.
                    p_deg_a, p_oct_a = _pedal_anchor(
                        spec=spec, key=key, span_start=rep_onset,
                        follower_voice=follower_voice,
                        harmonic_grid=harmonic_grid, scoring=scoring,
                    )
                    pedal_midi: int = diatonic_pos_to_midi(
                        pos=p_oct_a * 7 + (p_deg_a - 1),
                        root_pc=root_pc, scale=scale,
                    )
                    tail_midi: int = diatonic_pos_to_midi(
                        pos=leader_base_pos + tail_pl,
                        root_pc=root_pc, scale=scale,
                    )
                    if is_parallel_perfect_pair(
                        a1=tail_midi, b1=pedal_midi,
                        a2=next_seam[leader_voice],
                        b2=next_seam[follower_voice],
                    ):
                        safe_tail: int | None = _seam_safe_final_pl(
                            base_pl=tail_pl,
                            opening_degree=upper_opening,
                            base_pos=leader_base_pos,
                            other_final_midi=pedal_midi,
                            next_self_midi=next_seam[leader_voice],
                            next_other_midi=next_seam[follower_voice],
                            chord_tiers=_end_seam_chord_tiers(
                                harmonic_grid=harmonic_grid,
                                onset=l_grid.positions[-1][0],
                                frame_key=key,
                            ),
                            pl_bounds=(pl_low_upper, pl_high_upper),
                            root_pc=root_pc, scale=scale,
                        )
                        bar_no: int = int(rep_onset / bar_length) + 1
                        if safe_tail is not None:
                            get_tracer().trace_decision(
                                f"L2e Episode bar {bar_no}: leader tail "
                                f"knot pl {tail_pl} -> {safe_tail} vetoes "
                                f"the seam parallel over the pedal (#0008)"
                            )
                            tail_pl = safe_tail
                            tail_deg = ((upper_opening - 1 + safe_tail) % 7) + 1
                        else:
                            get_tracer().trace_decision(
                                f"L2e Episode bar {bar_no}: end-seam veto "
                                f"unresolved over the pedal; left to the "
                                f"checker (#0008)"
                            )
            l_knots = _build_knots(
                degrees=upper_deg_t, pitch_levels=upper_pls_t, grid=l_grid,
                final_degree=tail_deg, final_pl=tail_pl,
            )
            _, l_knots = _octave_shift_if_needed(
                pitch_levels=upper_pls_t, knots=l_knots,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
            )
            l_chord: list[frozenset[int]] | None = _grid_chord_context(
                grid=l_grid, harmonic_grid=harmonic_grid, frame_key=key,
            )
            l_lt: list[int | None] = _grid_leading_tone_context(
                grid=l_grid, harmonic_grid=harmonic_grid, frame_key=key,
            )
            l_fig: list[int | None] = _figure_targets(
                knots=l_knots, grid=l_grid, harmonic_grid=harmonic_grid,
                key=key, mode=mode, transform_type=l_t.type,
                phrase_start=phrase_start, phrase_end=phrase_end,
                cadence_onset=cadence_onset, voice=leader_voice,
                rep_onset=rep_onset, bar_length=bar_length,
                figure_history=figure_history,
            )
            l_result: SolverResult | None = solve_episode_voice(
                rhythm_grid=list(l_grid.positions),
                knots=l_knots, existing_voice=None,
                pl_low=pl_low_upper, pl_high=pl_high_upper,
                opening_degree=upper_opening,
                metre=metre, mode=mode,
                chord_tones_per_beat=l_chord,
                leading_tone_per_beat=l_lt,
                figure_targets=l_fig,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
            )
            if l_result is None:
                continue

            if is_prep_rep:
                p_result, p_grid, p_degree, p_octave = _pedal_follower(
                    spec=spec, key=key,
                    span_start=rep_onset, span_end=rep_end,
                    follower_voice=follower_voice,
                    harmonic_grid=harmonic_grid,
                    scoring=scoring, bar_length=bar_length,
                )
                leader_result = l_result
                leader_grid = l_grid
                follower_result = p_result
                follower_grid = p_grid
                pedal_opening = (p_degree, p_octave)
                get_tracer().trace_decision(
                    f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
                    f"dominant pedal in voice {follower_voice} "
                    f"(prep zone, rep {r})"
                )
                break

            # Follower
            f_grid: TransformedGrid = _follower_rep_grid(
                base_durations=lower_dur, transform=f_t,
                rep_onset=rep_onset, rep_end=rep_end,
                extend=is_last_rep and not has_free_tail, metre=metre,
            )
            f_knots, resampled_degs, resampled_pls = _prepare_follower(
                lower_deg_t=lower_deg_t, lower_pls_t=lower_pls_t,
                f_grid=f_grid, leader_result=l_result, leader_grid=l_grid,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                lower_opening=lower_opening,
                follower_is_above=(follower_voice == 0),
                harmonic_grid=harmonic_grid,
                key=key, metre=metre, rep_onset=rep_onset,
                bar_length=bar_length,
                start_seam=_start_seam_for(leader_res=l_result),
            )
            if is_last_rep and not has_free_tail and next_seam is not None:
                f_knots = _end_seam_follower_knots(
                    f_knots=f_knots,
                    leader_final_midi=diatonic_pos_to_midi(
                        pos=leader_base_pos + l_result.pitch_levels[-1],
                        root_pc=root_pc, scale=scale,
                    ),
                    next_leader_midi=next_seam[leader_voice],
                    next_follower_midi=next_seam[follower_voice],
                    lower_opening=lower_opening,
                    follower_base_pos=follower_base_pos,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    harmonic_grid=harmonic_grid, frame_key=key,
                    bar_length=bar_length,
                )
            f_chord: list[frozenset[int]] | None = _grid_chord_context(
                grid=f_grid, harmonic_grid=harmonic_grid, frame_key=key,
            )
            f_fig: list[int | None] = _figure_targets(
                knots=f_knots, grid=f_grid, harmonic_grid=harmonic_grid,
                key=key, mode=mode, transform_type=f_t.type,
                phrase_start=phrase_start, phrase_end=phrase_end,
                cadence_onset=cadence_onset, voice=follower_voice,
                rep_onset=rep_onset, bar_length=bar_length,
                figure_history=figure_history,
            )
            # Joint pair solve (#0057): co-optimise both voices on the merged
            # grid so realised parallel perfects (D013) and unprepared strong-
            # beat dissonances (R015) are infeasible by construction (D008/
            # D010). The solo leader solve above is used only to build the
            # follower knots (decouple/seam, #0017/#0008); the joint solve
            # re-optimises both voices' pitches together. None => a pinned-knot
            # conflict the planner must resolve (#0054).
            pair: tuple[SolverResult, SolverResult] | None = solve_episode_pair(
                leader=PairVoiceInput(
                    rhythm_grid=list(l_grid.positions), knots=l_knots,
                    pl_low=pl_low_upper, pl_high=pl_high_upper,
                    opening_degree=upper_opening, is_above=(leader_voice == 0),
                    chord_tones_per_beat=l_chord,
                    leading_tone_per_beat=l_lt, figure_targets=l_fig,
                ),
                follower=PairVoiceInput(
                    rhythm_grid=list(f_grid.positions), knots=f_knots,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    opening_degree=lower_opening,
                    is_above=(follower_voice == 0),
                    chord_tones_per_beat=f_chord, figure_targets=f_fig,
                    knot_window=EPISODE_SOFT_KNOT_WINDOW,
                    knot_pull=EPISODE_SOFT_KNOT_PULL,
                ),
                metre=metre, mode=mode,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
            )
            if pair is not None:
                leader_result, follower_result = pair
                leader_grid = l_grid
                follower_grid = f_grid
                break
            get_tracer().trace_decision(
                f"L2e Episode bar {int(rep_onset / bar_length) + 1}: joint "
                f"pair solve infeasible ({l_t.type}/{f_t.type}) -- pinned "
                f"conflict (#0054 candidate); "
                f"leader knots {len(l_knots)}/{len(l_grid.positions)} "
                f"follower knots {len(f_knots)}/{len(f_grid.positions)}"
            )

        # If follower failed against leader, fall back to the SOFT
        # leader-aware solve (#0008 class 4): hard pairwise blocks off
        # so the solve cannot fail, but motion/perfect/dissonance
        # costs still steer away from octave-locking — the old
        # leaderless fallback copied the leader's contour as organum.
        if follower_result is None and leader_result is not None:
            assert leader_grid is not None
            f_grid = _follower_rep_grid(
                base_durations=lower_dur, transform=original_transform,
                rep_onset=rep_onset, rep_end=rep_end,
                extend=is_last_rep and not has_free_tail, metre=metre,
            )
            f_knots, soft_resampled_d, soft_resampled_p = _prepare_follower(
                lower_deg_t=lower_deg_t, lower_pls_t=lower_pls_t,
                f_grid=f_grid, leader_result=leader_result,
                leader_grid=leader_grid,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                lower_opening=lower_opening,
                follower_is_above=(follower_voice == 0),
                harmonic_grid=harmonic_grid,
                key=key, metre=metre, rep_onset=rep_onset,
                bar_length=bar_length,
                start_seam=_start_seam_for(leader_res=leader_result),
            )
            if is_last_rep and not has_free_tail and next_seam is not None:
                f_knots = _end_seam_follower_knots(
                    f_knots=f_knots,
                    leader_final_midi=diatonic_pos_to_midi(
                        pos=leader_base_pos + leader_result.pitch_levels[-1],
                        root_pc=root_pc, scale=scale,
                    ),
                    next_leader_midi=next_seam[leader_voice],
                    next_follower_midi=next_seam[follower_voice],
                    lower_opening=lower_opening,
                    follower_base_pos=follower_base_pos,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    harmonic_grid=harmonic_grid, frame_key=key,
                    bar_length=bar_length,
                )
            follower_result = solve_episode_voice(
                rhythm_grid=list(f_grid.positions),
                knots=f_knots,
                existing_voice=ExistingVoiceGrid(
                    degrees=soft_resampled_d,
                    pitch_levels=soft_resampled_p,
                    opening_degree=upper_opening,
                    is_above=(leader_voice == 0),
                ),
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                opening_degree=lower_opening,
                metre=metre, mode=mode,
                figure_targets=_figure_targets(
                    knots=f_knots, grid=f_grid,
                    harmonic_grid=harmonic_grid,
                    key=key, mode=mode, transform_type="original",
                    phrase_start=phrase_start, phrase_end=phrase_end,
                    cadence_onset=cadence_onset, voice=follower_voice,
                    rep_onset=rep_onset, bar_length=bar_length,
                    figure_history=figure_history,
                ),
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
                hard_constraints=False,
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
                leading_tone_per_beat=_grid_leading_tone_context(
                    grid=l_grid, harmonic_grid=harmonic_grid, frame_key=key,
                ),
                figure_targets=_figure_targets(
                    knots=l_knots, grid=l_grid,
                    harmonic_grid=harmonic_grid,
                    key=key, mode=mode, transform_type="original",
                    phrase_start=phrase_start, phrase_end=phrase_end,
                    cadence_onset=cadence_onset, voice=leader_voice,
                    rep_onset=rep_onset, bar_length=bar_length,
                    figure_history=figure_history,
                ),
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
            )
            if leader_result is not None:
                leader_grid = l_grid
                if is_prep_rep:
                    p_result, p_grid, p_degree, p_octave = _pedal_follower(
                        spec=spec, key=key,
                        span_start=rep_onset, span_end=rep_end,
                        follower_voice=follower_voice,
                        harmonic_grid=harmonic_grid,
                        scoring=scoring, bar_length=bar_length,
                    )
                    follower_result = p_result
                    follower_grid = p_grid
                    pedal_opening = (p_degree, p_octave)
                else:
                    # Soft leader-aware fallback (#0008 class 4), as
                    # in the main follower path above.
                    f_grid = _follower_rep_grid(
                        base_durations=lower_dur, transform=original_transform,
                        rep_onset=rep_onset, rep_end=rep_end,
                        extend=is_last_rep and not has_free_tail, metre=metre,
                    )
                    f_knots, soft_d, soft_p = _prepare_follower(
                        lower_deg_t=lower_deg_t, lower_pls_t=lower_pls_t,
                        f_grid=f_grid, leader_result=leader_result,
                        leader_grid=l_grid,
                        pl_low=pl_low_lower, pl_high=pl_high_lower,
                        lower_opening=lower_opening,
                        follower_is_above=(follower_voice == 0),
                        harmonic_grid=harmonic_grid,
                        key=key, metre=metre, rep_onset=rep_onset,
                        bar_length=bar_length,
                        start_seam=_start_seam_for(leader_res=leader_result),
                    )
                    if (
                        is_last_rep and not has_free_tail
                        and next_seam is not None
                    ):
                        f_knots = _end_seam_follower_knots(
                            f_knots=f_knots,
                            leader_final_midi=diatonic_pos_to_midi(
                                pos=(
                                    leader_base_pos
                                    + leader_result.pitch_levels[-1]
                                ),
                                root_pc=root_pc, scale=scale,
                            ),
                            next_leader_midi=next_seam[leader_voice],
                            next_follower_midi=next_seam[follower_voice],
                            lower_opening=lower_opening,
                            follower_base_pos=follower_base_pos,
                            pl_low=pl_low_lower, pl_high=pl_high_lower,
                            harmonic_grid=harmonic_grid, frame_key=key,
                            bar_length=bar_length,
                        )
                    follower_result = solve_episode_voice(
                        rhythm_grid=list(f_grid.positions),
                        knots=f_knots,
                        existing_voice=ExistingVoiceGrid(
                            degrees=soft_d,
                            pitch_levels=soft_p,
                            opening_degree=upper_opening,
                            is_above=(leader_voice == 0),
                        ),
                        pl_low=pl_low_lower, pl_high=pl_high_lower,
                        opening_degree=lower_opening,
                        metre=metre, mode=mode,
                        figure_targets=_figure_targets(
                            knots=f_knots, grid=f_grid,
                            harmonic_grid=harmonic_grid,
                            key=key, mode=mode,
                            transform_type="original",
                            phrase_start=phrase_start,
                            phrase_end=phrase_end,
                            cadence_onset=cadence_onset,
                            voice=follower_voice,
                            rep_onset=rep_onset,
                            bar_length=bar_length,
                            figure_history=figure_history,
                        ),
                        phrase_position_start=phrase_start,
                        phrase_position_end=phrase_end,
                        hard_constraints=False,
                    )
                    if follower_result is not None:
                        follower_grid = f_grid

        assert leader_result is not None and follower_result is not None, (
            f"Solver failed at rep {r} even with independent voices"
        )
        assert leader_grid is not None and follower_grid is not None

        # Realised-pitch D013 repair (#0023). The per-voice solves are
        # attack-sampled and %7 against a RESAMPLED partner, so a
        # diminution pairing can realise a parallel at a common offset
        # neither solve saw: a partner attack during a sustained note
        # (interior) or a rep's trailing figure into the next rep's
        # pinned opening (boundary). Detect on the realised two-voice
        # surface and fall back to the plain skeleton (diminution
        # suppressed) wherever it strictly reduces the realised
        # parallels. A pedal follower is exempt (its one sustained pitch
        # per bar is harmonically warranted). Clean repetitions are
        # untouched (byte-identical). Deterministic (A005).
        cur_solve: _RepSolve = (
            leader_result, leader_grid, follower_result, follower_grid,
        )
        bar_no: int = int(rep_onset / bar_length) + 1
        if pedal_opening is None:
            base_n: int = _rep_parallels(ctx=rep_ctx, solve=cur_solve)
            if base_n:
                plain: _RepSolve | None = _plain_skeleton_solve(ctx=rep_ctx)
                if plain is None:
                    get_tracer().trace_decision(
                        f"L2e Episode bar {bar_no}: plain-skeleton repair "
                        f"infeasible; left to the checker (#0023, D015)"
                    )
                else:
                    plain_n: int = _rep_parallels(ctx=rep_ctx, solve=plain)
                    if plain_n < base_n:
                        cur_solve = plain
                        leader_result, leader_grid, follower_result, follower_grid = plain
                        get_tracer().trace_decision(
                            f"L2e Episode bar {bar_no}: {base_n} realised "
                            f"D013 parallel(s) -> plain skeleton (diminution "
                            f"suppressed), {plain_n} remain (#0023)"
                        )
                    else:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {bar_no}: realised D013 "
                            f"parallel persists on the plain skeleton; left "
                            f"to the checker (#0023, D015)"
                        )

        # 7. Store
        leader_open_oct = spec.opening_octave[leader_voice]
        if pedal_opening is not None:
            # The pedal's anchor IS its pitch (all pitch levels zero).
            lower_open_deg, follower_open_oct = pedal_opening
        else:
            lower_open_deg = lower_opening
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
            lower_opening_degree=lower_open_deg,
            lower_opening_octave=follower_open_oct,
        ))

        # Cross-repetition boundary look-back (#0023): a rep's trailing
        # figure can parallel into the NEXT rep's pinned opening — or
        # into a fixed dominant pedal — a common offset neither rep's own
        # gate saw (the earlier rep's partner was unsolved then; the later
        # opening is a pinned knot). Plain-skeleton the EARLIER rep (its
        # trailing figure is the movable side) when that strictly reduces
        # the boundary parallels AND leaves its closing pitches unchanged
        # (so the rep after it, and any free tail that reads its last
        # pitch, stay valid). The later rep may be a pedal rep; only the
        # earlier, non-pedal rep is re-solved. Deterministic (A005).
        if (
            prev_ctx is not None and prev_solve is not None
            and not prev_pedal and len(results) >= 2
        ):
            boundary_n, interior_n = _two_result_parallels(
                res_a=results[-2], leader_a=leader_voices[-2],
                res_b=results[-1], leader_b=leader_voices[-1],
                root_pc=root_pc, scale=scale, episode_end=episode_end,
            )
            if boundary_n > interior_n:
                # The later rep's opening is the transposed skeleton,
                # independent of the earlier rep's pitches, so plain-
                # skeletoning the earlier rep cannot disturb it or the
                # boundary before it (whose pinned opening is unchanged).
                # No continuity guard is needed in-loop — the free tail,
                # the one consumer of a rep's closing pitch, is appended
                # after the loop and never the `results[-1]` here.
                prev_plain: _RepSolve | None = _plain_skeleton_solve(ctx=prev_ctx)
                repaired: RepetitionResult | None = (
                    _rep_result(ctx=prev_ctx, solve=prev_plain, pedal_opening=None)
                    if prev_plain is not None else None
                )
                new_boundary: int = boundary_n
                if repaired is not None:
                    new_boundary, _interior = _two_result_parallels(
                        res_a=repaired, leader_a=leader_voices[-2],
                        res_b=results[-1], leader_b=leader_voices[-1],
                        root_pc=root_pc, scale=scale, episode_end=episode_end,
                    )
                if repaired is not None and new_boundary < boundary_n:
                    results[-2] = repaired
                    get_tracer().trace_decision(
                        f"L2e Episode bar "
                        f"{int(prev_ctx.rep_onset / bar_length) + 1}: "
                        f"trailing figure paralleled into the next rep's "
                        f"opening -> plain skeleton (diminution suppressed), "
                        f"boundary {boundary_n} -> {new_boundary} (#0023)"
                    )
                else:
                    get_tracer().trace_decision(
                        f"L2e Episode bar {bar_no}: cross-rep D013 parallel "
                        f"unresolved by plain skeleton; left to the checker "
                        f"(#0023, D015)"
                    )

        # Thread this rep forward as the boundary look-back's partner
        # for the next iteration (#0023).
        prev_ctx = rep_ctx
        prev_solve = cur_solve
        prev_pedal = pedal_opening is not None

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
            instrument_range=(
                scoring.assignments[leader_voices[-1]].sounding_low,
                scoring.assignments[leader_voices[-1]].sounding_high,
            ),
        )
        pl_lo_l, pl_hi_l = _compute_pl_range(
            spec=spec, voice=1 - leader_voices[-1],
            opening_degree=lower_open, key=key,
            instrument_range=(
                scoring.assignments[1 - leader_voices[-1]].sounding_low,
                scoring.assignments[1 - leader_voices[-1]].sounding_high,
            ),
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
        # #0024: the follower's tail grid must cover the same span as
        # the leader's — truncation alone left the lower voice silent
        # for the tail's remainder (C_42 v1_5 bars 9.5-13, the
        # batch-wide solos). Extend with beat-aligned free positions,
        # then truncate (a lower line longer than the tail still ends
        # at the boundary).
        follower_free_grid = _extend_grid(
            grid=follower_free_grid, target_end=episode_end, metre=metre,
        )
        follower_free_grid = _truncate_grid(
            grid=follower_free_grid, boundary=episode_end,
        )

        lf_first: Fraction = leader_free_grid.positions[0][0]
        lf_last: Fraction = leader_free_grid.positions[-1][0]
        ff_first: Fraction = follower_free_grid.positions[0][0]
        ff_last: Fraction = follower_free_grid.positions[-1][0]

        # Functional targets at the joint (Phase H item 3): the
        # directed tail lands on the grid's chord at the episode end —
        # the lower voice on the chord ROOT (root motion argued at the
        # phrase joint), the upper voice on the nearest chord tone.
        # Register intent is preserved: snapping moves a target by at
        # most 3 diatonic steps.
        end_slot = slot_at(grid=harmonic_grid, onset=lf_last)
        end_chord_degrees: frozenset[int] = chord_degrees_in_frame(
            slot=end_slot, frame_key=key,
        )
        frame_pcs: tuple[int, ...] = natural_scale_pcs(key=key)
        target_upper_pl = _nearest_pl_for_degrees(
            pl=target_upper_pl, degrees=end_chord_degrees,
            opening_degree=upper_open,
        )
        if end_slot.root_pc in frame_pcs:
            target_lower_pl = _snap_pl_to_degree(
                pl=target_lower_pl,
                desired_degree=frame_pcs.index(end_slot.root_pc) + 1,
                opening_degree=lower_open,
            )
        else:
            target_lower_pl = _nearest_pl_for_degrees(
                pl=target_lower_pl, degrees=end_chord_degrees,
                opening_degree=lower_open,
            )

        # End-side seam contract (#0008): the tail's final vertical
        # must not complete a D013 parallel into the next stamp's
        # opening (next_seam: the driver renders stamps ahead). Over a
        # pedal the lower pitch is fixed and only the upper target
        # moves; otherwise the upper relaxes across the chord first,
        # and the lower leaves the root only when the upper cannot
        # break the pair. Naturals are compared; the checker stays the
        # authority.
        tail_is_pedal: bool = _span_is_dominant_prep(
            harmonic_grid=harmonic_grid, start=tail_onset, end=episode_end,
        )
        if next_seam is not None:
            ft_lead_v: int = leader_voices[-1]
            ft_next_up: int = next_seam[ft_lead_v]
            ft_next_lo: int = next_seam[1 - ft_lead_v]
            ft_upper_base: int = (
                spec.opening_octave[ft_lead_v] * 7 + (upper_open - 1)
            )
            ft_lower_base: int = (
                spec.opening_octave[1 - ft_lead_v] * 7 + (lower_open - 1)
            )
            ft_tiers: tuple[frozenset[int], ...] = (
                _slot_root_third_degrees(slot=end_slot, frame_key=key),
                end_chord_degrees,
                frozenset(range(1, 8)),
            )
            if tail_is_pedal:
                ftp_deg, ftp_oct = _pedal_anchor(
                    spec=spec, key=key, span_start=tail_onset,
                    follower_voice=1 - ft_lead_v,
                    harmonic_grid=harmonic_grid, scoring=scoring,
                )
                ft_lower_final: int = diatonic_pos_to_midi(
                    pos=ftp_oct * 7 + (ftp_deg - 1),
                    root_pc=root_pc, scale=scale,
                )
            else:
                ft_lower_final = diatonic_pos_to_midi(
                    pos=ft_lower_base + target_lower_pl,
                    root_pc=root_pc, scale=scale,
                )
            ft_upper_final: int = diatonic_pos_to_midi(
                pos=ft_upper_base + target_upper_pl,
                root_pc=root_pc, scale=scale,
            )
            if is_parallel_perfect_pair(
                a1=ft_upper_final, b1=ft_lower_final,
                a2=ft_next_up, b2=ft_next_lo,
            ):
                tail_bar: int = int(tail_onset / bar_length) + 1
                safe_upper: int | None = _seam_safe_final_pl(
                    base_pl=target_upper_pl, opening_degree=upper_open,
                    base_pos=ft_upper_base,
                    other_final_midi=ft_lower_final,
                    next_self_midi=ft_next_up,
                    next_other_midi=ft_next_lo,
                    chord_tiers=ft_tiers,
                    pl_bounds=(pl_lo_u, pl_hi_u),
                    root_pc=root_pc, scale=scale,
                )
                if safe_upper is not None:
                    get_tracer().trace_decision(
                        f"L2e Episode bar {tail_bar}: free-tail upper "
                        f"target pl {target_upper_pl} -> {safe_upper} "
                        f"vetoes the seam parallel into the next stamp "
                        f"(#0008)"
                    )
                    target_upper_pl = safe_upper
                elif not tail_is_pedal:
                    safe_lower: int | None = _seam_safe_final_pl(
                        base_pl=target_lower_pl, opening_degree=lower_open,
                        base_pos=ft_lower_base,
                        other_final_midi=ft_upper_final,
                        next_self_midi=ft_next_lo,
                        next_other_midi=ft_next_up,
                        chord_tiers=ft_tiers,
                        pl_bounds=(pl_lo_l, pl_hi_l),
                        root_pc=root_pc, scale=scale,
                    )
                    if safe_lower is not None:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {tail_bar}: free-tail lower "
                            f"target pl {target_lower_pl} -> {safe_lower} "
                            f"vetoes the seam parallel into the next "
                            f"stamp (#0008)"
                        )
                        target_lower_pl = safe_lower
                    else:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {tail_bar}: end-seam veto "
                            f"unresolved at the free tail; left to the "
                            f"checker (#0008)"
                        )
                else:
                    get_tracer().trace_decision(
                        f"L2e Episode bar {tail_bar}: end-seam veto "
                        f"unresolved over the free-tail pedal; left to "
                        f"the checker (#0008)"
                    )

        # Leader free tail — two endpoint knots, everything else free
        ft_l_knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=lf_first, degree=upper_open,
                        pitch_level=start_upper_pl),
            EpisodeKnot(
                onset=lf_last,
                degree=((upper_open - 1 + target_upper_pl) % 7) + 1,
                pitch_level=target_upper_pl,
            ),
        ]
        ft_leader: SolverResult | None = solve_episode_voice(
            rhythm_grid=list(leader_free_grid.positions),
            knots=ft_l_knots, existing_voice=None,
            pl_low=pl_lo_u, pl_high=pl_hi_u,
            opening_degree=upper_open,
            metre=metre, mode=mode,
            leading_tone_per_beat=_grid_leading_tone_context(
                grid=leader_free_grid, harmonic_grid=harmonic_grid,
                frame_key=key,
            ),
            figure_targets=_figure_targets(
                knots=ft_l_knots, grid=leader_free_grid,
                harmonic_grid=harmonic_grid,
                key=key, mode=mode, transform_type="original",
                phrase_start=0.8, phrase_end=1.0,
                cadence_onset=cadence_onset, voice=leader_voices[-1],
                rep_onset=tail_onset, bar_length=bar_length,
                figure_history=figure_history,
            ),
            phrase_position_start=0.8, phrase_position_end=1.0,
        )
        assert ft_leader is not None, "Solver failed for free tail leader"

        # Follower free tail — a dominant pedal when the whole tail
        # lies inside a prep zone (Phase H item 4), else solved
        # against the leader.
        tail_lower_open_deg: int = lower_open
        tail_lower_open_oct: int = spec.opening_octave[1 - leader_voices[-1]]
        if tail_is_pedal:
            ft_follower, follower_free_grid, p_deg, p_oct = _pedal_follower(
                spec=spec, key=key,
                span_start=tail_onset, span_end=episode_end,
                follower_voice=1 - leader_voices[-1],
                harmonic_grid=harmonic_grid,
                scoring=scoring, bar_length=bar_length,
            )
            tail_lower_open_deg = p_deg
            tail_lower_open_oct = p_oct
            get_tracer().trace_decision(
                f"L2e Episode bar {int(tail_onset / bar_length) + 1}: "
                f"dominant pedal in voice {1 - leader_voices[-1]} "
                f"(prep zone, free tail)"
            )
        else:
            ft_resampled_d, ft_resampled_p = _resample_to_grid(
                result=ft_leader,
                source_grid=list(leader_free_grid.positions),
                target_grid=list(follower_free_grid.positions),
            )
            ft_pre_p: tuple[int, ...] = _resample_pre_attack_pls(
                result=ft_leader,
                source_grid=list(leader_free_grid.positions),
                target_grid=list(follower_free_grid.positions),
            )
            ft_existing: ExistingVoiceGrid = ExistingVoiceGrid(
                degrees=ft_resampled_d, pitch_levels=ft_resampled_p,
                opening_degree=upper_open,
                is_above=(leader_voices[-1] == 0),
                pre_pitch_levels=ft_pre_p,
            )
            ft_f_knots: list[EpisodeKnot] = [
                EpisodeKnot(onset=ff_first, degree=lower_open,
                            pitch_level=start_lower_pl),
                EpisodeKnot(
                    onset=ff_last,
                    degree=((lower_open - 1 + target_lower_pl) % 7) + 1,
                    pitch_level=target_lower_pl,
                ),
            ]
            ft_fig: list[int | None] = _figure_targets(
                knots=ft_f_knots, grid=follower_free_grid,
                harmonic_grid=harmonic_grid,
                key=key, mode=mode, transform_type="original",
                phrase_start=0.8, phrase_end=1.0,
                cadence_onset=cadence_onset,
                voice=1 - leader_voices[-1],
                rep_onset=tail_onset, bar_length=bar_length,
                figure_history=figure_history,
            )
            ft_follower_solved: SolverResult | None = solve_episode_voice(
                rhythm_grid=list(follower_free_grid.positions),
                knots=ft_f_knots, existing_voice=ft_existing,
                pl_low=pl_lo_l, pl_high=pl_hi_l,
                opening_degree=lower_open,
                metre=metre, mode=mode,
                figure_targets=ft_fig,
                phrase_position_start=0.8, phrase_position_end=1.0,
            )
            if ft_follower_solved is None:
                # Soft leader-aware fallback, as in the repetition
                # paths (D015: a blocked counterpoint solve must not
                # abort the piece; the soft costs still steer).
                ft_follower_solved = solve_episode_voice(
                    rhythm_grid=list(follower_free_grid.positions),
                    knots=ft_f_knots, existing_voice=ft_existing,
                    pl_low=pl_lo_l, pl_high=pl_hi_l,
                    opening_degree=lower_open,
                    metre=metre, mode=mode,
                    figure_targets=ft_fig,
                    phrase_position_start=0.8, phrase_position_end=1.0,
                    hard_constraints=False,
                )
            assert ft_follower_solved is not None, (
                "Solver failed for free tail follower even without "
                "hard constraints"
            )
            ft_follower = ft_follower_solved

            # #0023 free-tail extension: the directed tail decorates both
            # voices with diminution exactly like a repetition, so it can
            # realise the same sub-beat D013 parallels — and the per-rep
            # repair never reaches it. Detect on the realised surface and
            # fall back to the plain skeleton (both voices figure-free,
            # endpoint knots unchanged) where that strictly reduces the
            # realised parallels. Deterministic (A005).
            def _ft_notes(
                res: SolverResult, grid: TransformedGrid,
                open_deg: int, voice: int,
            ) -> list[Note]:
                return _voice_natural_notes(
                    pitch_levels=res.pitch_levels,
                    grid_positions=grid.positions,
                    open_deg=open_deg,
                    open_oct=spec.opening_octave[voice],
                    voice=voice, root_pc=root_pc, scale=scale,
                    episode_end=episode_end,
                )

            ft_base: list = find_pair_parallels(
                a_notes=_ft_notes(
                    ft_leader, leader_free_grid, upper_open, leader_voices[-1],
                ),
                b_notes=_ft_notes(
                    ft_follower, follower_free_grid, lower_open,
                    1 - leader_voices[-1],
                ),
                va=leader_voices[-1], vb=1 - leader_voices[-1],
            )
            if ft_base:
                ft_bar: int = int(tail_onset / bar_length) + 1
                plain_leader: SolverResult | None = solve_episode_voice(
                    rhythm_grid=list(leader_free_grid.positions),
                    knots=ft_l_knots, existing_voice=None,
                    pl_low=pl_lo_u, pl_high=pl_hi_u,
                    opening_degree=upper_open, metre=metre, mode=mode,
                    leading_tone_per_beat=_grid_leading_tone_context(
                        grid=leader_free_grid, harmonic_grid=harmonic_grid,
                        frame_key=key,
                    ),
                    figure_targets=None,
                    phrase_position_start=0.8, phrase_position_end=1.0,
                )
                plain_follower: SolverResult | None = None
                if plain_leader is not None:
                    pl_rd, pl_rp = _resample_to_grid(
                        result=plain_leader,
                        source_grid=list(leader_free_grid.positions),
                        target_grid=list(follower_free_grid.positions),
                    )
                    pl_pre_p: tuple[int, ...] = _resample_pre_attack_pls(
                        result=plain_leader,
                        source_grid=list(leader_free_grid.positions),
                        target_grid=list(follower_free_grid.positions),
                    )
                    pl_existing: ExistingVoiceGrid = ExistingVoiceGrid(
                        degrees=pl_rd, pitch_levels=pl_rp,
                        opening_degree=upper_open,
                        is_above=(leader_voices[-1] == 0),
                        pre_pitch_levels=pl_pre_p,
                    )
                    plain_follower = solve_episode_voice(
                        rhythm_grid=list(follower_free_grid.positions),
                        knots=ft_f_knots, existing_voice=pl_existing,
                        pl_low=pl_lo_l, pl_high=pl_hi_l,
                        opening_degree=lower_open, metre=metre, mode=mode,
                        figure_targets=None,
                        phrase_position_start=0.8, phrase_position_end=1.0,
                    )
                    if plain_follower is None:
                        plain_follower = solve_episode_voice(
                            rhythm_grid=list(follower_free_grid.positions),
                            knots=ft_f_knots, existing_voice=pl_existing,
                            pl_low=pl_lo_l, pl_high=pl_hi_l,
                            opening_degree=lower_open, metre=metre, mode=mode,
                            figure_targets=None,
                            phrase_position_start=0.8, phrase_position_end=1.0,
                            hard_constraints=False,
                        )
                if plain_leader is not None and plain_follower is not None:
                    plain_n: int = len(find_pair_parallels(
                        a_notes=_ft_notes(
                            plain_leader, leader_free_grid, upper_open,
                            leader_voices[-1],
                        ),
                        b_notes=_ft_notes(
                            plain_follower, follower_free_grid, lower_open,
                            1 - leader_voices[-1],
                        ),
                        va=leader_voices[-1], vb=1 - leader_voices[-1],
                    ))
                    if plain_n < len(ft_base):
                        ft_leader = plain_leader
                        ft_follower = plain_follower
                        get_tracer().trace_decision(
                            f"L2e Episode bar {ft_bar}: {len(ft_base)} "
                            f"realised D013 parallel(s) in the free tail -> "
                            f"plain skeleton (diminution suppressed), "
                            f"{plain_n} remain (#0023)"
                        )
                    else:
                        get_tracer().trace_decision(
                            f"L2e Episode bar {ft_bar}: free-tail realised "
                            f"D013 parallel persists on the plain skeleton; "
                            f"left to the checker (#0023, D015)"
                        )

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
            lower_opening_degree=tail_lower_open_deg,
            lower_opening_octave=tail_lower_open_oct,
        ))
        leader_voices.append(leader_voices[-1])

    # 14-16. Convert to MIDI Notes (grid spelling), apply R016, sort
    notes: list[Note] = _degrees_to_notes(
        results=results, spec=spec, key=key,
        episode_end=episode_end, leader_voices=leader_voices,
        harmonic_grid=harmonic_grid,
    )

    # 17. Tie suspensions (v1.1 item 1): the solver's HC1 license only
    # admits an equal-pitch pair as a suspension preparation into a
    # strong beat; notate the tie by merging the pair, so the sustained
    # note carries into the dissonance and resolves down by step (the
    # shape R015 and the piece checker recognise). Shared tie (#0037,
    # A007): the same merge the statement realiser and the entry/exordium
    # renderers use, so every realised surface agrees.
    from subject_generator.harmony import tie_suspensions
    notes = tie_suspensions(notes=notes, metre=metre)

    # R016 assertion
    for n in notes:
        assert n.onset < episode_end, (
            f"Note onset {n.onset} >= episode_end {episode_end}"
        )
        assert n.onset + n.duration <= episode_end, (
            f"Note extends to {n.onset + n.duration} > episode_end {episode_end}"
        )

    return notes
