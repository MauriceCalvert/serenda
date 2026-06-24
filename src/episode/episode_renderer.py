"""Render an EpisodeSpec to Notes via solver-based voice generation.

For each repetition: transpose skeleton, apply rhythm transform, call
episode_solver for leader then follower.  See
docs/Tier4_Specs/episode_renderer_v2.md.
"""
from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from typing import TypeVar

from checker.piece_checker import is_parallel_perfect_pair
from common.constants import (
    EPISODE_SOFT_KNOT_PULL,
    EPISODE_SOFT_KNOT_WINDOW,
    MIDDLE_VOICE_ANCHOR_DEGREE,
    TAIL_FIGURE_PHRASE_END,
    TAIL_FIGURE_PHRASE_START,
)
from common.domain import (
    EpisodeSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    HarmonicSlot,
    Instrument,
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
    FrozenNeighbour,
    PairBoundary,
    PairVoiceInput,
    SolverResult,
    classify_beat,
    load_solver_config,
    solve_episode_joint,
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

# Public surface of this module: the episode renderer entry point and the two
# stamp-interior helpers the cadence/entry renderers layer their middle voice
# with. Every other name is a private implementation detail (`_`-prefixed);
# the white-box tests that reach into them import by explicit name, which
# `__all__` does not gate.
__all__ = [
    "render_episode",
    "interior_outer_from_line",
    "layer_interior_voice",
]

# Widest soft-knot window the escalation tries before giving up: a full
# diatonic octave (7 steps). At this width a soft last/interior knot can
# reach any degree, so a clean realised surface against the pinned context
# always exists if one exists at all. Module-private: this is the terminal
# rung of every episode soft-window escalation and is meaningless outside it.
_FULL_OCTAVE_KNOT_WINDOW: int = 7

# The soft-knot windows the escalation walks, narrow to widest (#0054): the
# skeleton-exact default, twice it, then the full octave. Shared by every
# escalation caller so the rungs never drift apart.
_SOFT_KNOT_WINDOWS: tuple[int, ...] = (
    EPISODE_SOFT_KNOT_WINDOW,
    EPISODE_SOFT_KNOT_WINDOW * 2,
    _FULL_OCTAVE_KNOT_WINDOW,
)

_EscalationT = TypeVar("_EscalationT")


def _solve_with_window_escalation(
    solve: Callable[[int], _EscalationT | None],
) -> tuple[_EscalationT, int] | None:
    """Run *solve* at each soft-knot window in turn (narrow to widest, the
    #0054 escalation), returning the first feasible result paired with the
    window that produced it, or None when every rung is infeasible.

    The escalation rationale is identical at all four call sites — leader/
    follower pair, joint-3 middle, reactive middle layer, and free tail: a
    pinned conflict that a narrow soft window cannot dodge clears once the
    window is wide enough, so widening (rather than relaxing a hard
    constraint) is what keeps the realised surface clean (D008/D010). The
    returned window lets the caller emit its own widen trace; None lets the
    caller fall to its own guaranteed-feasible backstop (D015)."""
    for window in _SOFT_KNOT_WINDOWS:
        result: _EscalationT | None = solve(window)
        if result is not None:
            return result, window
    return None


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
    # Interior (middle) voice layered against the frozen outer pair
    # (three_voice_texture.md T1b sub-step 3). None for two-voice genres and
    # for repetitions where the middle solve was infeasible (the voice simply
    # rests there). Its grid is its own (it carries no skeleton line).
    middle_voice: int | None = None
    middle_degrees: tuple[int, ...] | None = None
    middle_pitch_levels: tuple[int, ...] | None = None
    middle_grid: tuple[tuple[Fraction, Fraction], ...] | None = None
    middle_opening_degree: int | None = None
    middle_opening_octave: int | None = None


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


@dataclass(frozen=True)
class _EpisodeContext:
    """The episode-invariant inputs `render_episode` computes once and the
    per-repetition / free-tail renderers all read (M002: the rep body would
    otherwise carry >10 unrelated parameters). Every field is fixed for the
    whole episode; nothing here is mutated across repetitions, so threading it
    as one frozen object keeps the rep/tail extractions pure (the only
    accumulators -- `cumulative_offset`, `leader_voices`, `results`,
    `figure_history` -- are threaded separately by explicit argument/return)."""
    spec: EpisodeSpec
    scoring: Scoring
    bar_length: Fraction
    metre: tuple[int, int]
    harmonic_grid: HarmonicGrid
    prev_seam: dict[int, int] | None
    next_seam: dict[int, int] | None
    key: str
    root_pc: int
    mode: str
    scale: tuple[int, ...]
    transforms: list[TransformSpec]
    cadence_onset: float
    statement_span: Fraction
    exchange_at: int
    episode_onset: Fraction
    episode_end: Fraction
    top_voice: int
    bottom_voice: int
    middle_voices: list[int]

    def pair_other(self, v: int) -> int:
        """The opposite member of the structural (outer) pair. For {0, 1}
        this is 1 - v; for a three-voice consort's {0, 2} it maps 0<->2."""
        return self.top_voice + self.bottom_voice - v


@dataclass(frozen=True)
class _RepetitionOutput:
    """One repetition's contribution to `render_episode`'s accumulators,
    returned by explicit value so the loop appends rather than the rep body
    mutating loop-scope state (the pure-core ruling): the realised
    `RepetitionResult`, the `leader_voice` this rep resolved to (its lead may
    swap for a dominant-prep pedal rep), and how far the cumulative offset
    advances (one statement span, doubled under augmentation)."""
    result: RepetitionResult
    leader_voice: int
    advance: Fraction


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


def _uncrossed_opening_knots(
    f_knots: list[EpisodeKnot],
    leader_open_pos: int,
    follower_base_pos: int,
    follower_is_above: bool,
    root_pc: int,
    scale: tuple[int, ...],
    ceiling_midi: int,
    floor_midi: int,
) -> tuple[list[EpisodeKnot], int]:
    """Shift ALL of the follower's knots by whole octaves so its realised
    OPENING (`follower_base_pos + first-knot pl`) sits on the correct side of
    the leader's realised opening -- the upper-ROLE voice not below the
    lower-ROLE voice (R014/L004). This prevents a crossed SEED vertical at
    source (#0060): the seed is the hard continuity anchor the joint solve
    cannot move, so a crossing there persists (the follower sustains it) and
    neither the soft interior knots (#0054) nor the soft crossing cost
    (#0059) can clear it. Prevention here is deterministic (A005) and upstream
    of the solve, not a downstream fix (D008).

    A whole-octave shift preserves the follower's pitch classes and internal
    shape -- it only relocates its register, the #0015 register-continuity
    move. The shift is NOT clamped to the follower's nominal pl range: the
    joint solve widens its pl bounds to include every knot pl
    (`episode_solver._build`/`_voice_legal`), so the realised `base_pos + pl`
    opening is honoured and the stored `opening_octave` stays correct (the
    solved pls carry the shift).

    Ceiling-aware (#0066): a candidate shift is accepted only when EVERY
    shifted knot's realised pitch stays inside the follower's tessitura band
    `[floor_midi, ceiling_midi]` (`Instrument.planning_low/high`). The
    tessitura ceiling exists precisely to leave headroom for the figuration
    the joint solve lays over these knots (#0018); a knot pushed to the hard
    sounding ceiling would let that figure squeak off the top of the
    instrument (the A6 over an F1-F6 harpsichord this finding reports). When
    no octave shift uncrosses AND stays in band, the seed is left crossed
    (shift 0) so the soft crossing cost (#0059) absorbs it -- a logged
    crossing warning is strictly less bad than an off-instrument hard range
    error. Bounded to three octaves so a pathological inversion degrades
    rather than looping. Returns the (possibly shifted) knots and the applied
    shift (0 when already uncrossed, or when every uncrossing shift breaches
    the band)."""
    assert f_knots, "follower must have at least the opening knot"
    open_pl: int = f_knots[0].pitch_level
    open_pos: int = follower_base_pos + open_pl
    uncrossed: bool = (
        open_pos >= leader_open_pos if follower_is_above
        else open_pos <= leader_open_pos
    )
    if uncrossed:
        return f_knots, 0

    def in_band(shift: int) -> bool:
        for k in f_knots:
            midi: int = diatonic_pos_to_midi(
                pos=follower_base_pos + k.pitch_level + shift,
                root_pc=root_pc, scale=scale,
            )
            if not (floor_midi <= midi <= ceiling_midi):
                return False
        return True

    direction: int = 7 if follower_is_above else -7
    shift: int = 0
    for k in range(1, 4):
        cand: int = k * direction
        cand_pos: int = follower_base_pos + open_pl + cand
        cand_ok: bool = (
            cand_pos >= leader_open_pos if follower_is_above
            else cand_pos <= leader_open_pos
        )
        if cand_ok and in_band(shift=cand):
            shift = cand
            break
    if shift == 0:
        return f_knots, 0

    shifted: list[EpisodeKnot] = [
        EpisodeKnot(onset=k.onset, degree=k.degree,
                    pitch_level=k.pitch_level + shift)
        for k in f_knots
    ]
    return shifted, shift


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
    bass_voice: int,
) -> list[int | None]:
    """Diminution-figure targets for one voice's grid (v1_4 Phase F),
    traced with the selected figure names (D003). The bass voice
    (voice == bass_voice, the lowest in play) draws from the bass table
    first. *figure_history* is
    the per-voice selection accumulator across the episode's
    repetitions: it feeds the Rule of Three (no figure sequences more
    than twice in a row) and is extended here."""
    targets, names = figure_targets_for_voice(
        knots=knots, grid=grid, harmonic_grid=harmonic_grid,
        frame_key=key, mode=mode,
        density_pref=DENSITY_BY_TRANSFORM_TYPE[transform_type],
        phrase_start=phrase_start, phrase_end=phrase_end,
        cadence_onset=cadence_onset, bass=(voice == bass_voice),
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


def _organum_follower(
    f_grid: TransformedGrid,
    f_knots: list[EpisodeKnot],
    resampled_degs: tuple[int, ...],
    resampled_pls: tuple[int, ...],
    leader_opening: int,
    leader_is_above: bool,
    lower_opening: int,
    pl_low: int,
    pl_high: int,
    f_chord: list[frozenset[int]] | None,
    f_fig: list[int | None],
    metre: tuple[int, int],
    mode: str,
    phrase_start: float,
    phrase_end: float,
) -> SolverResult | None:
    """#0069 guaranteed-feasible fallback for an episode-infeasible subject.

    When no transform pair admits a clean JOINT solve against the pinned
    leader -- the D013/R015 hard blocks stay infeasible even at a
    full-octave follower window -- solve the follower SOLO with the leader
    as a soft-cost-only existing voice (hard_constraints=False, the v1.3
    leader-aware organum mode). Pairwise perfect/dissonance blocks then
    cannot fail the solve, so a realisation always exists; any residual
    parallel is left for the checker to flag rather than aborting the whole
    compose (D015: log + continue, never abort on a feasibility fault; D008:
    handled in the layer that owns episode realisation). Deterministic
    (A005): same inputs, same path. The follower's knots stay hard anchors,
    so the opening/seam contracts the caller already wrote into f_knots are
    honoured."""
    return solve_episode_voice(
        rhythm_grid=list(f_grid.positions),
        knots=f_knots,
        existing_voice=ExistingVoiceGrid(
            degrees=resampled_degs,
            pitch_levels=resampled_pls,
            opening_degree=leader_opening,
            is_above=leader_is_above,
        ),
        pl_low=pl_low, pl_high=pl_high,
        opening_degree=lower_opening,
        metre=metre, mode=mode,
        chord_tones_per_beat=f_chord,
        figure_targets=f_fig,
        phrase_position_start=phrase_start,
        phrase_position_end=phrase_end,
        hard_constraints=False,
    )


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

    # The skeleton's two lines ride the outer pair the planner recorded in
    # opening_octave; the follower is its opposite member (1 - leader for two
    # voices, 0<->2 for a three-voice consort).
    _pair: list[int] = sorted(spec.opening_octave)
    for rep_idx, rep in enumerate(results):
        leader_v: int = leader_voices[rep_idx]
        follower_v: int = _pair[0] + _pair[-1] - leader_v

        lines: list[tuple[int, tuple[tuple[Fraction, Fraction], ...],
                          tuple[int, ...], int, int]] = [
            (leader_v, rep.upper_grid, rep.upper_pitch_levels,
             rep.upper_opening_degree, rep.upper_opening_octave),
            (follower_v, rep.lower_grid, rep.lower_pitch_levels,
             rep.lower_opening_degree, rep.lower_opening_octave),
        ]
        # The layered interior voice (three_voice_texture.md T1b sub-step 3),
        # present only where the middle solve found a clean line.
        if rep.middle_voice is not None:
            assert (
                rep.middle_grid is not None
                and rep.middle_pitch_levels is not None
                and rep.middle_opening_degree is not None
                and rep.middle_opening_octave is not None
            ), "middle_voice set but its line fields are incomplete"
            lines.append((
                rep.middle_voice, rep.middle_grid, rep.middle_pitch_levels,
                rep.middle_opening_degree, rep.middle_opening_octave,
            ))

        for voice, grid_positions, pls, open_deg, open_oct in lines:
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


def _build_middle_grid(
    middle_voice: int,
    leader_grid: TransformedGrid,
    follower_grid: TransformedGrid,
    spec: EpisodeSpec,
    key: str,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
) -> tuple[
    int, int, int, int, int,
    list[tuple[Fraction, Fraction]], list[EpisodeKnot], list[frozenset[int]],
]:
    """The interior voice's register frame, merged grid and anchor knots —
    shared by the reactive layering (`_layer_middle_voice`, approach B) and the
    joint-3 solve (`_solve_three_voice_joint`, approach A).

    The middle carries no skeleton (D005): it rides the MERGED grid of the two
    outer voices (the sorted union of their attack onsets, so every realised
    outer vertical lands on a middle position) and opens/closes on its register
    anchor (pl 0), the interior free. The pl bounds AND the octave they are
    framed in come from one source (`_pl_range_and_octave`) so realisation and
    the bounds share a frame. Returns
    (open_deg, open_oct, base_pos, pl_low, pl_high, grid_positions, knots,
    chord_tones)."""
    open_deg: int = MIDDLE_VOICE_ANCHOR_DEGREE
    mid_inst: Instrument = scoring.assignments[middle_voice]
    pl_low, pl_high, open_oct = _pl_range_and_octave(
        spec=spec, voice=middle_voice, opening_degree=open_deg, key=key,
        instrument_range=(mid_inst.sounding_low, mid_inst.sounding_high),
    )
    mid_base_pos: int = open_oct * 7 + (open_deg - 1)

    l_pos: tuple[tuple[Fraction, Fraction], ...] = leader_grid.positions
    f_pos: tuple[tuple[Fraction, Fraction], ...] = follower_grid.positions
    span_end: Fraction = max(
        l_pos[-1][0] + l_pos[-1][1], f_pos[-1][0] + f_pos[-1][1]
    )
    onsets: list[Fraction] = sorted({o for o, _d in l_pos} | {o for o, _d in f_pos})
    grid_positions: list[tuple[Fraction, Fraction]] = [
        (o, (onsets[i + 1] if i + 1 < len(onsets) else span_end) - o)
        for i, o in enumerate(onsets)
    ]
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=grid_positions[0][0], degree=open_deg, pitch_level=0),
        EpisodeKnot(onset=grid_positions[-1][0], degree=open_deg, pitch_level=0),
    ]
    mid_chord: list[frozenset[int]] = [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=onset), frame_key=key,
        )
        for onset, _dur in grid_positions
    ]
    return (
        open_deg, open_oct, mid_base_pos, pl_low, pl_high,
        grid_positions, knots, mid_chord,
    )


def _frozen_outer_neighbour(
    result: SolverResult,
    source_grid: tuple[tuple[Fraction, Fraction], ...],
    target_grid: list[tuple[Fraction, Fraction]],
    opening_degree: int,
    base_pos: int,
    middle_base_pos: int,
    is_above: bool,
) -> FrozenNeighbour:
    """Lift one solved outer voice to a FrozenNeighbour in the middle voice's
    realised frame: resample it onto the middle's grid (sustain-aware, plus the
    #0023 pre-attack samples for the parallel check) and set reg_off so its
    pitch levels are compared in the middle's anchor frame (#0059)."""
    degs, pls = _resample_to_grid(
        result=result, source_grid=list(source_grid), target_grid=target_grid,
    )
    pre: tuple[int, ...] = _resample_pre_attack_pls(
        result=result, source_grid=list(source_grid), target_grid=target_grid,
    )
    return FrozenNeighbour(
        degrees=degs, pitch_levels=pls, opening_degree=opening_degree,
        is_above=is_above, pre_pitch_levels=pre,
        reg_off=base_pos - middle_base_pos,
    )


def _layer_middle_voice(
    middle_voice: int,
    top_voice: int,
    leader_voice: int,
    leader_result: SolverResult,
    leader_grid: TransformedGrid,
    leader_base_pos: int,
    leader_opening_degree: int,
    follower_voice: int,
    follower_result: SolverResult,
    follower_grid: TransformedGrid,
    follower_base_pos: int,
    follower_opening_degree: int,
    spec: EpisodeSpec,
    key: str,
    metre: tuple[int, int],
    mode: str,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    phrase_start: float,
    phrase_end: float,
) -> tuple[SolverResult, list[tuple[Fraction, Fraction]], int, int]:
    """Layer the interior voice as a free line against the frozen outer pair
    (three_voice_texture.md T1b sub-step 3). The two outer voices are already
    solved; freeze them and solve the middle against BOTH with the generalized
    multi-voice solver (every pairwise constraint folds over both neighbours).

    The middle carries no skeleton (D005: it is computed, not predefined). It
    rides the MERGED grid of the two outer voices — the sorted union of their
    attack onsets — so every realised vertical with either outer voice lands on
    one of its grid positions. Solving on the per-voice follower grid alone
    leaves the #0023 realised-parallel leak: a leader move during a follower
    sustain is a common offset the middle's grid never sampled, so the fold
    cannot see it. On the merged grid that offset is a middle attack and the
    hard parallel veto fires (the same reason solve_episode_pair merges).

    The middle opens and closes on its register anchor (pl 0), the interior
    free. It ALWAYS sounds: the clean hard-constrained solve is preferred, and
    where the pinned endpoints admit none, the guaranteed-feasible relaxation
    (hard_constraints=False — soft costs still steer away from clashes, no hard
    veto can fail) realises it deterministically, residual verticals left to
    the checker (D015: log + continue, never abort; the same sanctioned
    realisation the outer pair uses for an episode-infeasible subject)."""
    (open_deg, open_oct, mid_base_pos, pl_low, pl_high,
     grid_positions, knots, mid_chord) = _build_middle_grid(
        middle_voice=middle_voice, leader_grid=leader_grid,
        follower_grid=follower_grid, spec=spec, key=key,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    l_pos: tuple[tuple[Fraction, Fraction], ...] = leader_grid.positions
    f_pos: tuple[tuple[Fraction, Fraction], ...] = follower_grid.positions

    nb_leader: FrozenNeighbour = _frozen_outer_neighbour(
        result=leader_result, source_grid=l_pos,
        target_grid=grid_positions, opening_degree=leader_opening_degree,
        base_pos=leader_base_pos, middle_base_pos=mid_base_pos,
        is_above=(leader_voice == top_voice),
    )
    nb_follower: FrozenNeighbour = _frozen_outer_neighbour(
        result=follower_result, source_grid=f_pos,
        target_grid=grid_positions, opening_degree=follower_opening_degree,
        base_pos=follower_base_pos, middle_base_pos=mid_base_pos,
        is_above=(follower_voice == top_voice),
    )

    # The middle's opening is the hard continuity seed; its CLOSE is a soft
    # anchor (no structural final pitch — it is a free line, D005). Widen the
    # soft window (2 -> 4 -> 7) under hard constraints until a clean line
    # exists, exactly as the outer pair escalates its follower knot window: a
    # wide-enough close always clears a pinned conflict, so the hard solve —
    # which alone forbids the realised parallels — succeeds rather than relaxing
    # into one. Only if a full-octave soft close still fails (a genuinely
    # over-determined frame) does the guaranteed-feasible relaxation realise the
    # line, residual verticals left to the checker (D015: log + continue).
    def _solve_middle(window: int) -> SolverResult | None:
        return solve_episode_voice(
            rhythm_grid=grid_positions, knots=knots, existing_voice=None,
            frozen_neighbours=(nb_leader, nb_follower),
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
            soft_last_window=window, soft_last_pull=EPISODE_SOFT_KNOT_PULL,
            oriented_intervals=True,
        )

    escalated: tuple[SolverResult, int] | None = (
        _solve_with_window_escalation(solve=_solve_middle)
    )
    if escalated is not None:
        return (escalated[0], grid_positions, open_deg, open_oct)
    result: SolverResult | None = solve_episode_voice(
        rhythm_grid=grid_positions, knots=knots, existing_voice=None,
        frozen_neighbours=(nb_leader, nb_follower),
        pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
        metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
        phrase_position_start=phrase_start, phrase_position_end=phrase_end,
        hard_constraints=False, soft_last_window=_FULL_OCTAVE_KNOT_WINDOW,
        soft_last_pull=EPISODE_SOFT_KNOT_PULL, oriented_intervals=True,
    )
    assert result is not None, (
        f"Middle voice {middle_voice} layering found no line even with hard "
        f"constraints relaxed — the guaranteed-feasible solve cannot fail "
        f"(grid of {len(grid_positions)} positions)"
    )
    return (result, grid_positions, open_deg, open_oct)


def _solve_three_voice_joint(
    leader_input: PairVoiceInput,
    follower_input: PairVoiceInput,
    leader_voice: int,
    follower_voice: int,
    middle_voice: int,
    top_voice: int,
    leader_grid: TransformedGrid,
    follower_grid: TransformedGrid,
    spec: EpisodeSpec,
    key: str,
    metre: tuple[int, int],
    mode: str,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    phrase_start: float,
    phrase_end: float,
) -> tuple[
    SolverResult, SolverResult, SolverResult,
    list[tuple[Fraction, Fraction]], int, int,
] | None:
    """Approach A (OD-1, #0081): co-optimise the three consort voices JOINTLY
    rather than solving the outer pair and layering the middle reactively. The
    outer voices keep the very inputs the pair solve would use; the interior
    voice is built on the merged outer grid (no skeleton, D005) and solved as a
    CO-EQUAL contender — so it is never the reactive afterthought #0081 shows
    falling silent. The three are ordered top-to-bottom by their register anchor
    (the voice-crossing contract). The middle's soft knot window widens
    (2 -> 4 -> 7) until the joint DP is feasible, exactly as the pair escalates
    its follower window.

    Returns (leader_result, follower_result, middle_result,
    middle_grid_positions, middle_open_deg, middle_open_oct), or None when the
    joint DP is infeasible even at a full-octave middle window — the caller then
    falls back to the pair solve + reactive layer (D015), so a 3-voice rep
    always renders and the 2-voice corpus is untouched."""
    (open_deg, open_oct, mid_base_pos, pl_low, pl_high,
     grid_positions, knots, mid_chord) = _build_middle_grid(
        middle_voice=middle_voice, leader_grid=leader_grid,
        follower_grid=follower_grid, spec=spec, key=key,
        harmonic_grid=harmonic_grid, scoring=scoring,
    )
    def _solve_joint(window: int) -> dict[int, SolverResult] | None:
        middle_input: PairVoiceInput = PairVoiceInput(
            rhythm_grid=grid_positions, knots=knots,
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            is_above=(middle_voice == top_voice), base_pos=mid_base_pos,
            chord_tones_per_beat=mid_chord, figure_targets=None,
            knot_window=window, knot_pull=EPISODE_SOFT_KNOT_PULL,
            knot_soft_last=True,
        )
        by_voice: dict[int, PairVoiceInput] = {
            leader_voice: leader_input,
            follower_voice: follower_input,
            middle_voice: middle_input,
        }
        ordered_voices: list[int] = sorted(
            by_voice, key=lambda v: by_voice[v].base_pos, reverse=True,
        )
        trio: tuple[SolverResult, ...] | None = solve_episode_joint(
            voices=[by_voice[v] for v in ordered_voices],
            metre=metre, mode=mode,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
        )
        if trio is None:
            return None
        return {
            ordered_voices[i]: trio[i] for i in range(len(ordered_voices))
        }

    escalated: tuple[dict[int, SolverResult], int] | None = (
        _solve_with_window_escalation(solve=_solve_joint)
    )
    if escalated is None:
        return None
    by_result, window = escalated
    if window > EPISODE_SOFT_KNOT_WINDOW:
        get_tracer().trace_decision(
            f"L2e Episode: joint-3 solve widened the middle knot window to "
            f"{window} to clear a pinned conflict (#0081/#0054)"
        )
    return (
        by_result[leader_voice], by_result[follower_voice],
        by_result[middle_voice], grid_positions, open_deg, open_oct,
    )


# ---------------------------------------------------------------------------
# Interior voice for the deterministic stamps (cadence / development entry)
# ---------------------------------------------------------------------------
#
# #0081: the consort's interior voice was silent not only in episode reps (fixed
# by the joint-3 solve) but in every deterministic stamp — the cadence renders
# two voices, and a development (stretto) entry states the subject in two voices
# and leaves the third silent. The fix reuses the surviving frozen-fold solver
# (OD-1: a voice that is legitimately PRIOR — a cadence's structural outer pair,
# a subject statement — is frozen context, and the free interior voice is solved
# against it). `layer_interior_voice` is that one shared free-line-vs-frozen
# solve, taking the two prior voices as raw rendered lines (degrees + register),
# so the cadence and entry renderers fill the interior without duplicating the
# episode machinery.


@dataclass(frozen=True)
class InteriorOuter:
    """One prior (frozen) outer voice as a rendered line, for
    `layer_interior_voice`. `pitch_levels` are diatonic offsets from `base_pos`
    (`base_pos + pl` is the realised diatonic position the renderer sounds);
    `degrees` are 1-based diatonic degrees (the anchor-independent pitch-class
    facts). One entry per attack on `grid_positions`."""
    voice: int
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    grid_positions: tuple[tuple[Fraction, Fraction], ...]
    opening_degree: int
    base_pos: int


def _interior_range_and_octave(
    compass: tuple[int, int], opening_degree: int, key: str,
    target_centre: float | None = None,
) -> tuple[int, int, int]:
    """Spec-free analogue of `_pl_range_and_octave` for a stamp interior voice
    (no EpisodeSpec register/opening_octave): choose the anchor octave that
    places `opening_degree` nearest `target_centre` (the register the interior
    should sit in — the mean of the frozen outer voices, so the interior lands
    BETWEEN them rather than crossing the bass), clamped into the instrument
    compass. Falls back to the compass centre when no target is given."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    lo_midi, hi_midi = compass
    centre: float = (
        max(float(lo_midi), min(float(hi_midi), target_centre))
        if target_centre is not None else (lo_midi + hi_midi) / 2.0
    )
    candidates: list[int] = sorted(
        range(1, 9),
        key=lambda o: abs(
            diatonic_pos_to_midi(
                pos=o * 7 + (opening_degree - 1), root_pc=root_pc, scale=scale,
            ) - centre
        ),
    )
    for widen in range(0, 25):
        lo_w: int = lo_midi - widen
        hi_w: int = hi_midi + widen
        for o in candidates:
            midi: int = diatonic_pos_to_midi(
                pos=o * 7 + (opening_degree - 1), root_pc=root_pc, scale=scale,
            )
            if lo_w <= midi <= hi_w:
                pl_lo, pl_hi = compute_diatonic_bounds(
                    lo=lo_w, hi=hi_w, root_pc=root_pc, mode=mode,
                    opening_degree=opening_degree, opening_octave=o,
                )
                return pl_lo, pl_hi, o
    assert False, (
        f"No anchor octave for degree {opening_degree} in compass {compass} "
        f"key {key!r}"
    )


def _midi_to_diatonic_pos(
    midi: int, degree: int, root_pc: int, scale: tuple[int, ...],
) -> int:
    """Invert `diatonic_pos_to_midi` for a note known to sit on `degree`: the
    diatonic position `o * 7 + (degree - 1)` whose realised MIDI is `midi`."""
    for o in range(0, 11):
        pos: int = o * 7 + (degree - 1)
        if diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale) == midi:
            return pos
    assert False, (
        f"No diatonic octave maps degree {degree} to midi {midi} "
        f"(root_pc {root_pc})"
    )


def interior_outer_from_line(
    voice: int,
    raw_line: list[tuple[Fraction, int, int, Fraction]],
    key: str,
) -> InteriorOuter:
    """Build a frozen `InteriorOuter` from a rendered raw line of
    (onset, natural_midi, degree, duration) tuples — the form the cadence and
    entry renderers carry before chromatic spelling. The diatonic positions are
    recovered from the natural MIDI + degree, so spacing/crossing against the
    interior voice are measured on the pitches that will actually sound."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    line: list[tuple[Fraction, int, int, Fraction]] = sorted(
        raw_line, key=lambda t: t[0],
    )
    positions: list[int] = [
        _midi_to_diatonic_pos(midi=nat, degree=deg, root_pc=root_pc, scale=scale)
        for _onset, nat, deg, _dur in line
    ]
    base_pos: int = positions[0]
    return InteriorOuter(
        voice=voice,
        degrees=tuple(deg for _o, _n, deg, _d in line),
        pitch_levels=tuple(p - base_pos for p in positions),
        grid_positions=tuple((onset, dur) for onset, _n, _d, dur in line),
        opening_degree=line[0][2],
        base_pos=base_pos,
    )


def layer_interior_voice(
    outers: list[InteriorOuter],
    interior_voice: int,
    interior_compass: tuple[int, int],
    key: str,
    metre: tuple[int, int],
    mode: str,
    harmonic_grid: HarmonicGrid,
    top_voice: int,
    phrase_start: float = 0.0,
    phrase_end: float = 1.0,
) -> list[Note]:
    """Solve a free interior voice against the two frozen prior voices `outers`
    and return its spelled Notes. The interior rides the MERGED grid of the
    outers (so every realised outer vertical lands on an interior position),
    opens/closes on its register anchor (pl 0, the interior free, D005), and is
    solved by the frozen-fold single-voice solver with oriented intervals — the
    SAME solve the episode middle uses, so the stamp interior is a real moving
    line, not a static chord pad. Always sounds: hard solve preferred, the
    guaranteed-feasible relaxation as the D015 backstop."""
    open_deg: int = MIDDLE_VOICE_ANCHOR_DEGREE
    root_pc, _mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    # Anchor the interior in the register the outer voices actually occupy this
    # stamp (their mean realised pitch), so it sits BETWEEN them and does not
    # cross the bass when the cadence places the bass high (#0081).
    outer_midis: list[int] = [
        diatonic_pos_to_midi(pos=o.base_pos + pl, root_pc=root_pc, scale=scale)
        for o in outers for pl in o.pitch_levels
    ]
    target_centre: float = sum(outer_midis) / len(outer_midis)
    pl_low, pl_high, open_oct = _interior_range_and_octave(
        compass=interior_compass, opening_degree=open_deg, key=key,
        target_centre=target_centre,
    )
    mid_base_pos: int = open_oct * 7 + (open_deg - 1)

    span_end: Fraction = max(
        o.grid_positions[-1][0] + o.grid_positions[-1][1] for o in outers
    )
    onsets: list[Fraction] = sorted(
        {on for o in outers for on, _d in o.grid_positions}
    )
    grid_positions: list[tuple[Fraction, Fraction]] = [
        (on, (onsets[i + 1] if i + 1 < len(onsets) else span_end) - on)
        for i, on in enumerate(onsets)
    ]
    mid_chord: list[frozenset[int]] = [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=on), frame_key=key,
        )
        for on, _dur in grid_positions
    ]
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=grid_positions[0][0], degree=open_deg, pitch_level=0),
        EpisodeKnot(onset=grid_positions[-1][0], degree=open_deg, pitch_level=0),
    ]
    neighbours: list[FrozenNeighbour] = []
    for o in outers:
        res: SolverResult = SolverResult(
            degrees=o.degrees, pitch_levels=o.pitch_levels,
            total_cost=0.0, cost_breakdown=tuple({} for _ in o.pitch_levels),
        )
        neighbours.append(_frozen_outer_neighbour(
            result=res, source_grid=o.grid_positions,
            target_grid=grid_positions, opening_degree=o.opening_degree,
            base_pos=o.base_pos, middle_base_pos=mid_base_pos,
            is_above=(o.voice == top_voice),
        ))

    def _solve_interior(window: int) -> SolverResult | None:
        return solve_episode_voice(
            rhythm_grid=grid_positions, knots=knots, existing_voice=None,
            frozen_neighbours=tuple(neighbours),
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
            soft_last_window=window, soft_last_pull=EPISODE_SOFT_KNOT_PULL,
            oriented_intervals=True,
        )

    escalated: tuple[SolverResult, int] | None = (
        _solve_with_window_escalation(solve=_solve_interior)
    )
    result: SolverResult | None = (
        escalated[0] if escalated is not None else None
    )
    if result is None:
        result = solve_episode_voice(
            rhythm_grid=grid_positions, knots=knots, existing_voice=None,
            frozen_neighbours=tuple(neighbours),
            pl_low=pl_low, pl_high=pl_high, opening_degree=open_deg,
            metre=metre, mode=mode, chord_tones_per_beat=mid_chord,
            phrase_position_start=phrase_start, phrase_position_end=phrase_end,
            hard_constraints=False, soft_last_window=_FULL_OCTAVE_KNOT_WINDOW,
            soft_last_pull=EPISODE_SOFT_KNOT_PULL, oriented_intervals=True,
        )
    assert result is not None, (
        f"Interior voice {interior_voice} found no line even relaxed "
        f"(grid of {len(grid_positions)} positions)"
    )

    midis: list[int] = [
        diatonic_pos_to_midi(pos=mid_base_pos + pl, root_pc=root_pc, scale=scale)
        for pl in result.pitch_levels
    ]
    onset_list: list[Fraction] = [on for on, _d in grid_positions]
    spelled: list[int] = spell_lines(
        lines=[(midis, onset_list)], grid=harmonic_grid,
    )[0]
    notes: list[Note] = []
    for (on, dur), pl, pitch in zip(grid_positions, result.pitch_levels, spelled):
        notes.append(Note(
            pitch=pitch, onset=on, duration=dur, voice=interior_voice,
            degree=((open_deg - 1 + pl) % 7) + 1,
        ))
    return notes


def _render_repetition(
    ctx: _EpisodeContext,
    r: int,
    cumulative_offset: Fraction,
    figure_history: dict[int, list[str]],
) -> _RepetitionOutput:
    """Render one episode repetition to a `RepetitionResult` plus the
    accumulator updates the caller folds in (the pure-core ruling): the
    resolved `leader_voice` and the cumulative-offset `advance`. Reads only
    the frozen `ctx`, the repetition index `r`, the running
    `cumulative_offset`, and the `figure_history` Rule-of-Three accumulator
    (mutated in place via the figure selectors, then carried forward by the
    caller). No episode-loop state is mutated through closure."""
    spec = ctx.spec
    scoring = ctx.scoring
    bar_length = ctx.bar_length
    metre = ctx.metre
    harmonic_grid = ctx.harmonic_grid
    prev_seam = ctx.prev_seam
    next_seam = ctx.next_seam
    key = ctx.key
    root_pc = ctx.root_pc
    mode = ctx.mode
    scale = ctx.scale
    transforms = ctx.transforms
    cadence_onset = ctx.cadence_onset
    statement_span = ctx.statement_span
    exchange_at = ctx.exchange_at
    episode_onset = ctx.episode_onset
    episode_end = ctx.episode_end
    top_voice = ctx.top_voice
    bottom_voice = ctx.bottom_voice
    middle_voices = ctx.middle_voices
    _pair_other = ctx.pair_other

    # Determine leader for this repetition
    leader_voice: int = (
        spec.lead_voice if r < exchange_at else _pair_other(spec.lead_voice)
    )
    follower_voice: int = _pair_other(leader_voice)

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
    if is_prep_rep and follower_voice != bottom_voice:
        leader_voice, follower_voice = follower_voice, leader_voice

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

    # Cross-rep boundary (#0023, prevention at source): the next rep's
    # opening is the transposed skeleton, fixed and outside this rep's
    # grid, so the per-rep joint solve cannot see a trailing figure that
    # parallels into it. Compute that opening's realised pitch (same
    # base_pos + pl formula the renderer realises with) and hand it to the
    # solve, which vetoes a final vertical that would parallel into it.
    # Skipped when this rep is a pedal rep or the NEXT rep swaps
    # leader/follower roles (a dominant-prep rep) -- the voice alignment
    # would differ; those rarer boundaries fall to the checker.
    boundary: PairBoundary | None = None
    if not is_prep_rep and r < spec.repetition_count - 1:
        next_onset: Fraction = rep_onset + (
            statement_span * 2 if leader_transform.type == "augment"
            else statement_span
        )
        next_prep: bool = _span_is_dominant_prep(
            harmonic_grid=harmonic_grid,
            start=next_onset, end=next_onset + statement_span,
        )
        if not (next_prep and follower_voice != bottom_voice):
            next_trans: int = spec.transposition_interval * (r + 1) + spec.pl_offset
            n_up_deg, n_up_pls = _transpose_voice(
                degrees=upper_deg, pitch_levels=upper_pls,
                diatonic_steps=next_trans,
            )
            n_lo_deg, n_lo_pls = _transpose_voice(
                degrees=lower_deg, pitch_levels=lower_pls,
                diatonic_steps=next_trans,
            )
            boundary = PairBoundary(
                next_leader_midi=diatonic_pos_to_midi(
                    pos=spec.opening_octave[leader_voice] * 7
                    + (n_up_deg[0] - 1) + n_up_pls[0],
                    root_pc=root_pc, scale=scale,
                ),
                next_follower_midi=diatonic_pos_to_midi(
                    pos=spec.opening_octave[follower_voice] * 7
                    + (n_lo_deg[0] - 1) + n_lo_pls[0],
                    root_pc=root_pc, scale=scale,
                ),
                leader_base_pos=leader_base_pos,
                follower_base_pos=follower_base_pos,
                root_pc=root_pc, scale=scale,
            )
    elif (
        is_last_rep and not has_free_tail and next_seam is not None
        and not is_prep_rep
        and leader_voice in next_seam and follower_voice in next_seam
    ):
        # The last repetition abuts the NEXT SECTION; its opening
        # (next_seam) is the fixed boundary the final vertical must not
        # parallel into (#0008). The joint solve's soft last knot would
        # otherwise undo the end-seam knot veto.
        boundary = PairBoundary(
            next_leader_midi=next_seam[leader_voice],
            next_follower_midi=next_seam[follower_voice],
            leader_base_pos=leader_base_pos,
            follower_base_pos=follower_base_pos,
            root_pc=root_pc, scale=scale,
        )

    def _start_seam_for(leader_res: SolverResult) -> StartSeam | None:
        """Start-side contract: only the episode's FIRST repetition
        abuts the previous section. Skipped when the previous section
        did not sound both voices of this pair (e.g. a voice that has
        not yet entered): there is no vertical to parallel against."""
        if (
            r != 0 or prev_seam is None
            or leader_voice not in prev_seam
            or follower_voice not in prev_seam
        ):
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
    # #0069: the organum fallback captured from the first feasible-leader
    # transform whose joint solve fails, applied only if EVERY transform
    # pair fails (a clean joint solve on any pair still wins).
    organum: tuple[
        SolverResult, SolverResult, TransformedGrid, TransformedGrid
    ] | None = None
    # Approach A (#0081): when this rep solves three co-equal voices the
    # joint solve produces the middle line here; the post-loop layering is
    # then skipped. None => 2-voice rep, or the joint was infeasible and
    # fell back to the pair + reactive layer.
    joint_middle: tuple[
        int, SolverResult, list[tuple[Fraction, Fraction]], int, int
    ] | None = None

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
                and leader_voice in next_seam and follower_voice in next_seam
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
            figure_history=figure_history, bass_voice=bottom_voice,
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
            # #0069: the leader's own line is infeasible under hard
            # constraints for this transform. A clean result is then
            # impossible (the joint solve only ADDS the follower's
            # constraints), but the subject must still render for
            # diagnosis (D015). Relax the leader to the guaranteed-feasible
            # single-voice solve (hard blocks off) so this rep can fall
            # back to organum below; the joint solve, re-solving the leader
            # from the same knots under hard constraints, will still fail,
            # so a relaxed leader only ever contributes the fallback, never
            # a clean win on this or a later transform.
            l_result = solve_episode_voice(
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
                hard_constraints=False,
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
        # Prevent a crossed SEED vertical at source (#0060): if this rep's
        # transposed opening would seed the upper-role voice below the
        # lower-role voice, shift the follower a whole octave onto the
        # correct side BEFORE the joint solve, so the seed (the hard
        # continuity anchor) never opens crossed. Done before the end-seam
        # veto, which then re-derives the last knot in the corrected
        # register.
        follower_inst: Instrument = scoring.assignments[follower_voice]
        pre_open_pos: int = follower_base_pos + f_knots[0].pitch_level
        was_crossed: bool = (
            pre_open_pos < leader_base_pos + l_result.pitch_levels[0]
            if follower_voice == 0
            else pre_open_pos > leader_base_pos + l_result.pitch_levels[0]
        )
        f_knots, open_shift = _uncrossed_opening_knots(
            f_knots=f_knots,
            leader_open_pos=leader_base_pos + l_result.pitch_levels[0],
            follower_base_pos=follower_base_pos,
            follower_is_above=(follower_voice == 0),
            root_pc=root_pc, scale=scale,
            ceiling_midi=follower_inst.planning_high(),
            floor_midi=follower_inst.planning_low(),
        )
        if open_shift != 0:
            get_tracer().trace_decision(
                f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
                f"follower opening shifted {open_shift:+d} to uncross the "
                f"rep seed vertical (upper-role voice not below lower, "
                f"R014/#0060)"
            )
        elif was_crossed:
            get_tracer().trace_decision(
                f"L2e Episode bar {int(rep_onset / bar_length) + 1}: "
                f"rep seed vertical left crossed -- every uncrossing octave "
                f"shift would breach the follower tessitura ceiling "
                f"({follower_inst.planning_high()}); accepting the soft "
                f"crossing (#0059) over an off-instrument note (#0066)"
            )
        if (
            is_last_rep and not has_free_tail and next_seam is not None
            and leader_voice in next_seam and follower_voice in next_seam
        ):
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
            figure_history=figure_history, bass_voice=bottom_voice,
        )
        # Approach A (OD-1, #0081): a three-voice rep co-optimises all
        # three voices jointly — the interior voice is a co-equal contender,
        # not the reactive layer that falls silent. Gated on a real interior
        # voice (middle_voices) and a non-pedal rep (a pedal rep keeps its
        # two-voice sequence over the held bass). On joint infeasibility the
        # block falls through to the pair solve + reactive layer (D015), so
        # the two-voice corpus is byte-identical (it never enters here) and
        # a 3-voice rep always renders.
        if middle_voices and pedal_opening is None:
            three: tuple[
                SolverResult, SolverResult, SolverResult,
                list[tuple[Fraction, Fraction]], int, int,
            ] | None = _solve_three_voice_joint(
                leader_input=PairVoiceInput(
                    rhythm_grid=list(l_grid.positions), knots=l_knots,
                    pl_low=pl_low_upper, pl_high=pl_high_upper,
                    opening_degree=upper_opening,
                    is_above=(leader_voice == top_voice),
                    base_pos=leader_base_pos, chord_tones_per_beat=l_chord,
                    leading_tone_per_beat=l_lt, figure_targets=l_fig,
                ),
                follower_input=PairVoiceInput(
                    rhythm_grid=list(f_grid.positions), knots=f_knots,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    opening_degree=lower_opening,
                    is_above=(follower_voice == top_voice),
                    base_pos=follower_base_pos, chord_tones_per_beat=f_chord,
                    figure_targets=f_fig,
                    knot_window=EPISODE_SOFT_KNOT_WINDOW,
                    knot_pull=EPISODE_SOFT_KNOT_PULL, knot_soft_last=True,
                ),
                leader_voice=leader_voice, follower_voice=follower_voice,
                middle_voice=middle_voices[0], top_voice=top_voice,
                leader_grid=l_grid, follower_grid=f_grid,
                spec=spec, key=key, metre=metre, mode=mode,
                harmonic_grid=harmonic_grid, scoring=scoring,
                phrase_start=phrase_start, phrase_end=phrase_end,
            )
            if three is not None:
                (leader_result, follower_result, _mid_res,
                 _mid_grid, _mid_od, _mid_oo) = three
                leader_grid = l_grid
                follower_grid = f_grid
                joint_middle = (
                    middle_voices[0], _mid_res, _mid_grid, _mid_od, _mid_oo,
                )
                break
        # Joint pair solve (#0057) with soft-knot escalation: co-optimise
        # both voices on the merged grid so realised parallel perfects
        # (D013) and pre-cadential strong dissonances (R015) are infeasible
        # by construction (D008/D010), preventing the defect rather than
        # repairing it. The solo leader solve above builds the follower
        # knots only (decouple/seam, #0017/#0008). The follower's interior
        # and last knots are soft (#0054); the window widens (2 -> 4 -> 7)
        # until feasible -- a wide-enough follower always finds a clean
        # surface against the pinned leader -- so no downstream repair is
        # needed. The first knot stays the hard opening anchor.
        def _solve_rep_pair(
            f_window: int,
        ) -> tuple[SolverResult, SolverResult] | None:
            return solve_episode_pair(
                leader=PairVoiceInput(
                    rhythm_grid=list(l_grid.positions), knots=l_knots,
                    pl_low=pl_low_upper, pl_high=pl_high_upper,
                    opening_degree=upper_opening,
                    is_above=(leader_voice == 0),
                    base_pos=leader_base_pos,
                    chord_tones_per_beat=l_chord,
                    leading_tone_per_beat=l_lt, figure_targets=l_fig,
                ),
                follower=PairVoiceInput(
                    rhythm_grid=list(f_grid.positions), knots=f_knots,
                    pl_low=pl_low_lower, pl_high=pl_high_lower,
                    opening_degree=lower_opening,
                    is_above=(follower_voice == 0),
                    base_pos=follower_base_pos,
                    chord_tones_per_beat=f_chord, figure_targets=f_fig,
                    knot_window=f_window, knot_pull=EPISODE_SOFT_KNOT_PULL,
                    knot_soft_last=True,
                ),
                metre=metre, mode=mode,
                phrase_position_start=phrase_start,
                phrase_position_end=phrase_end,
                boundary=boundary,
            )

        escalated_pair: tuple[
            tuple[SolverResult, SolverResult], int
        ] | None = _solve_with_window_escalation(solve=_solve_rep_pair)
        if escalated_pair is not None:
            pair, f_window = escalated_pair
            if f_window > EPISODE_SOFT_KNOT_WINDOW:
                get_tracer().trace_decision(
                    f"L2e Episode bar "
                    f"{int(rep_onset / bar_length) + 1}: joint pair "
                    f"solve widened follower knot window to {f_window} "
                    f"to clear a pinned conflict (#0054)"
                )
        else:
            pair = None
        if pair is not None:
            leader_result, follower_result = pair
            leader_grid = l_grid
            follower_grid = f_grid
            break
        # #0069: this transform pair's joint solve is infeasible at every
        # follower window. Remember a guaranteed-feasible organum fallback
        # (computed once, from the first pair with a feasible leader) so a
        # statement-clean but episode-infeasible subject still renders for
        # diagnosis instead of aborting (D015). A clean joint solve on a
        # later transform pair still overrides this.
        if organum is None:
            f_solo: SolverResult | None = _organum_follower(
                f_grid=f_grid, f_knots=f_knots,
                resampled_degs=resampled_degs,
                resampled_pls=resampled_pls,
                leader_opening=upper_opening,
                leader_is_above=(leader_voice == 0),
                lower_opening=lower_opening,
                pl_low=pl_low_lower, pl_high=pl_high_lower,
                f_chord=f_chord, f_fig=f_fig,
                metre=metre, mode=mode,
                phrase_start=phrase_start, phrase_end=phrase_end,
            )
            if f_solo is not None:
                organum = (l_result, f_solo, l_grid, f_grid)

    if leader_result is None and organum is not None:
        leader_result, follower_result, leader_grid, follower_grid = organum
        fallback_msg: str = (
            f"Episode bar {int(rep_onset / bar_length) + 1}: no transform "
            f"pair admits a clean joint solve against the pinned leader "
            f"even at a full-octave follower window; fell back to "
            f"leader-aware organum (solo follower, hard blocks off). "
            f"Residual verticals are left to the checker "
            f"(#0069/#0054, D015)."
        )
        logger.warning(fallback_msg)
        get_tracer().trace_decision(f"L2e {fallback_msg}")

    assert leader_result is not None and follower_result is not None, (
        f"Episode rep {r}: the leader solo solve failed for every "
        f"transform, so there is no leader to anchor a follower against "
        f"-- an unstable solve state, not a feasibility fault (#0069)."
    )
    assert leader_grid is not None and follower_grid is not None

    # 7. Store
    leader_open_oct = spec.opening_octave[leader_voice]
    if pedal_opening is not None:
        # The pedal's anchor IS its pitch (all pitch levels zero).
        lower_open_deg, follower_open_oct = pedal_opening
    else:
        lower_open_deg = lower_opening
        follower_open_oct = spec.opening_octave[follower_voice]

    # 7b. The interior voice. Inert for two-voice genres (middle_voices
    # empty). When the joint-3 solve handled this rep (approach A, #0081)
    # the co-equal middle is already solved — use it. Otherwise layer it
    # reactively against the now-frozen outer pair (approach B, the
    # fallback: a pedal rep, or a joint-infeasible rep). The outer voices
    # are framed by the SAME anchors stored below, so the middle is solved
    # against the pitches that will actually sound.
    mid_v: int | None = None
    mid_result: SolverResult | None = None
    mid_grid_positions: list[tuple[Fraction, Fraction]] | None = None
    mid_open_deg: int | None = None
    mid_open_oct: int | None = None
    if joint_middle is not None:
        mid_v, mid_result, mid_grid_positions, mid_open_deg, mid_open_oct = (
            joint_middle
        )
    elif middle_voices and pedal_opening is None:
        mid_v = middle_voices[0]
        mid_result, mid_grid_positions, mid_open_deg, mid_open_oct = (
            _layer_middle_voice(
                middle_voice=mid_v, top_voice=top_voice,
                leader_voice=leader_voice, leader_result=leader_result,
                leader_grid=leader_grid,
                leader_base_pos=leader_open_oct * 7 + (upper_opening - 1),
                leader_opening_degree=upper_opening,
                follower_voice=follower_voice,
                follower_result=follower_result, follower_grid=follower_grid,
                follower_base_pos=follower_open_oct * 7 + (lower_open_deg - 1),
                follower_opening_degree=lower_open_deg,
                spec=spec, key=key, metre=metre, mode=mode,
                harmonic_grid=harmonic_grid, scoring=scoring,
                phrase_start=phrase_start, phrase_end=phrase_end,
            )
        )

    rep_result: RepetitionResult = RepetitionResult(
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
        middle_voice=mid_v if mid_result is not None else None,
        middle_degrees=mid_result.degrees if mid_result is not None else None,
        middle_pitch_levels=(
            mid_result.pitch_levels if mid_result is not None else None
        ),
        middle_grid=(
            tuple(mid_grid_positions) if mid_grid_positions is not None else None
        ),
        middle_opening_degree=mid_open_deg,
        middle_opening_octave=mid_open_oct,
    )

    # 12. Advance by statement_span (beat-aligned)
    advance: Fraction = (
        statement_span * 2 if leader_transform.type == "augment"
        else statement_span
    )
    return _RepetitionOutput(
        result=rep_result, leader_voice=leader_voice, advance=advance,
    )


def _render_free_tail(
    ctx: _EpisodeContext,
    cumulative_offset: Fraction,
    results: list[RepetitionResult],
    leader_voices: list[int],
    figure_history: dict[int, list[str]],
) -> RepetitionResult | None:
    """Render the directed free tail to one `RepetitionResult`, or None when
    the episode has no free tail (no `target_pitch_level`, no remaining time,
    or no prior repetition to extend). The tail decorates the outer pair and
    directs it toward the target register, then layers the interior voice
    against it (#0081). Reads `results[-1]` / `leader_voices[-1]` for the
    handoff state and the `figure_history` Rule-of-Three accumulator (mutated
    in place); appends nothing -- the caller folds the returned result and the
    carried-forward leader voice into the episode accumulators."""
    spec = ctx.spec
    scoring = ctx.scoring
    bar_length = ctx.bar_length
    metre = ctx.metre
    harmonic_grid = ctx.harmonic_grid
    next_seam = ctx.next_seam
    key = ctx.key
    root_pc = ctx.root_pc
    mode = ctx.mode
    scale = ctx.scale
    transforms = ctx.transforms
    cadence_onset = ctx.cadence_onset
    episode_onset = ctx.episode_onset
    episode_end = ctx.episode_end
    top_voice = ctx.top_voice
    bottom_voice = ctx.bottom_voice
    middle_voices = ctx.middle_voices
    _pair_other = ctx.pair_other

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
            spec=spec, voice=_pair_other(leader_voices[-1]),
            opening_degree=lower_open, key=key,
            instrument_range=(
                scoring.assignments[_pair_other(leader_voices[-1])].sounding_low,
                scoring.assignments[_pair_other(leader_voices[-1])].sounding_high,
            ),
        )

        # Grids from skeleton durations — keeps the rhythmic profile
        # of the kopfmotiv and CS but with all positions free (no pinned
        # pitches).  Only the two endpoints are knots.
        # #0042: the tail inherits the LAST repetition's rhythm transform
        # (the diminish-class surface the planner chose for the approach),
        # not a hardcoded "original", and the transform's sub-beat pattern
        # is TILED across the whole tail span rather than the span being
        # padded with beat-aligned crotchets (_extend_grid). Forcing
        # crotchets left the directed tail rhythmically dead against the
        # live diminutions immediately before it; the tiled sub-beat grid
        # restores the surface (the figure tiler then shapes its gap).
        tail_l_transform: TransformSpec = _get_transform(
            name=spec.transform_schedule[-1], transforms=transforms,
        )
        tail_f_transform: TransformSpec = _get_transform(
            name=spec.follower_transform_schedule[-1], transforms=transforms,
        )
        leader_free_grid: TransformedGrid = _tiled_tail_grid(
            base_durations=spec.skeleton.upper_durations,
            transform=tail_l_transform,
            tail_onset=tail_onset, episode_end=episode_end,
        )
        # #0024: the follower's tail grid must cover the same span as
        # the leader's — the tiler fills [tail_onset, episode_end] for
        # both, so the lower voice is never left silent for the remainder.
        follower_free_grid: TransformedGrid = _tiled_tail_grid(
            base_durations=spec.skeleton.lower_durations,
            transform=tail_f_transform,
            tail_onset=tail_onset, episode_end=episode_end,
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
        ft_lead_v: int = leader_voices[-1]
        if (
            next_seam is not None
            and ft_lead_v in next_seam
            and _pair_other(ft_lead_v) in next_seam
        ):
            ft_next_up: int = next_seam[ft_lead_v]
            ft_next_lo: int = next_seam[_pair_other(ft_lead_v)]
            ft_upper_base: int = (
                spec.opening_octave[ft_lead_v] * 7 + (upper_open - 1)
            )
            ft_lower_base: int = (
                spec.opening_octave[_pair_other(ft_lead_v)] * 7 + (lower_open - 1)
            )
            ft_tiers: tuple[frozenset[int], ...] = (
                _slot_root_third_degrees(slot=end_slot, frame_key=key),
                end_chord_degrees,
                frozenset(range(1, 8)),
            )
            if tail_is_pedal:
                ftp_deg, ftp_oct = _pedal_anchor(
                    spec=spec, key=key, span_start=tail_onset,
                    follower_voice=_pair_other(ft_lead_v),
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
        ft_l_lt: list[int | None] = _grid_leading_tone_context(
            grid=leader_free_grid, harmonic_grid=harmonic_grid, frame_key=key,
        )
        ft_l_fig: list[int | None] = _figure_targets(
            knots=ft_l_knots, grid=leader_free_grid,
            harmonic_grid=harmonic_grid, key=key, mode=mode,
            transform_type=tail_l_transform.type,
            phrase_start=TAIL_FIGURE_PHRASE_START,
            phrase_end=TAIL_FIGURE_PHRASE_END,
            cadence_onset=cadence_onset, voice=leader_voices[-1],
            rep_onset=tail_onset, bar_length=bar_length,
            figure_history=figure_history, bass_voice=bottom_voice,
        )

        # Follower free tail — a dominant pedal when the whole tail lies
        # inside a prep zone (Phase H item 4), else co-optimised with the
        # leader via the joint pair solve (#0057). The directed tail
        # decorates both voices with diminution exactly like a repetition;
        # the joint solve prevents the sub-beat realised parallels at source
        # (D013/D008/D010), so the old free-tail plain-skeleton repair is
        # gone. The follower's interior knots are soft (#0054) for the rare
        # pinned conflict.
        tail_lower_open_deg: int = lower_open
        tail_lower_open_oct: int = spec.opening_octave[_pair_other(leader_voices[-1])]
        ft_leader: SolverResult
        if tail_is_pedal:
            ft_leader_solo: SolverResult | None = solve_episode_voice(
                rhythm_grid=list(leader_free_grid.positions),
                knots=ft_l_knots, existing_voice=None,
                pl_low=pl_lo_u, pl_high=pl_hi_u, opening_degree=upper_open,
                metre=metre, mode=mode, leading_tone_per_beat=ft_l_lt,
                figure_targets=ft_l_fig,
                phrase_position_start=0.8, phrase_position_end=1.0,
            )
            assert ft_leader_solo is not None, (
                "Solver failed for free tail leader (pedal)"
            )
            ft_leader = ft_leader_solo
            ft_follower, follower_free_grid, p_deg, p_oct = _pedal_follower(
                spec=spec, key=key,
                span_start=tail_onset, span_end=episode_end,
                follower_voice=_pair_other(leader_voices[-1]),
                harmonic_grid=harmonic_grid,
                scoring=scoring, bar_length=bar_length,
            )
            tail_lower_open_deg = p_deg
            tail_lower_open_oct = p_oct
            get_tracer().trace_decision(
                f"L2e Episode bar {int(tail_onset / bar_length) + 1}: "
                f"dominant pedal in voice {_pair_other(leader_voices[-1])} "
                f"(prep zone, free tail)"
            )
        else:
            ft_f_knots: list[EpisodeKnot] = [
                EpisodeKnot(onset=ff_first, degree=lower_open,
                            pitch_level=start_lower_pl),
                EpisodeKnot(
                    onset=ff_last,
                    degree=((lower_open - 1 + target_lower_pl) % 7) + 1,
                    pitch_level=target_lower_pl,
                ),
            ]
            ft_f_fig: list[int | None] = _figure_targets(
                knots=ft_f_knots, grid=follower_free_grid,
                harmonic_grid=harmonic_grid, key=key, mode=mode,
                transform_type=tail_f_transform.type,
                phrase_start=TAIL_FIGURE_PHRASE_START,
                phrase_end=TAIL_FIGURE_PHRASE_END,
                cadence_onset=cadence_onset, voice=_pair_other(leader_voices[-1]),
                rep_onset=tail_onset, bar_length=bar_length,
                figure_history=figure_history, bass_voice=bottom_voice,
            )
            # Escalate the follower's soft-knot window until feasible: a
            # directed free tail anchors only its endpoints, so a wide-enough
            # window (with the last knot soft, the first the continuity seed)
            # always finds a clean realised surface -- deterministic (A005),
            # no downstream repair.
            # Realised anchors for the register frame (#0059), the same bases
            # `_degrees_to_notes` uses for the tail's two voices.
            ft_leader_base_pos: int = (
                spec.opening_octave[leader_voices[-1]] * 7 + (upper_open - 1)
            )
            ft_follower_base_pos: int = (
                spec.opening_octave[_pair_other(leader_voices[-1])] * 7 + (lower_open - 1)
            )
            def _solve_tail_pair(
                ft_window: int,
            ) -> tuple[SolverResult, SolverResult] | None:
                return solve_episode_pair(
                    leader=PairVoiceInput(
                        rhythm_grid=list(leader_free_grid.positions),
                        knots=ft_l_knots, pl_low=pl_lo_u, pl_high=pl_hi_u,
                        opening_degree=upper_open,
                        is_above=(leader_voices[-1] == 0),
                        base_pos=ft_leader_base_pos,
                        leading_tone_per_beat=ft_l_lt, figure_targets=ft_l_fig,
                    ),
                    follower=PairVoiceInput(
                        rhythm_grid=list(follower_free_grid.positions),
                        knots=ft_f_knots, pl_low=pl_lo_l, pl_high=pl_hi_l,
                        opening_degree=lower_open,
                        is_above=(_pair_other(leader_voices[-1]) == top_voice),
                        base_pos=ft_follower_base_pos,
                        figure_targets=ft_f_fig,
                        knot_window=ft_window,
                        knot_pull=EPISODE_SOFT_KNOT_PULL,
                        knot_soft_last=True,
                    ),
                    metre=metre, mode=mode,
                    phrase_position_start=0.8, phrase_position_end=1.0,
                )

            escalated_tail: tuple[
                tuple[SolverResult, SolverResult], int
            ] | None = _solve_with_window_escalation(solve=_solve_tail_pair)
            ft_pair: tuple[SolverResult, SolverResult] | None = (
                escalated_tail[0] if escalated_tail is not None else None
            )
            if ft_pair is None:
                # #0069: no clean joint tail solve even at a full-octave
                # follower window. Solve the leader solo, then the follower as
                # leader-aware organum (hard blocks off) so the tail still
                # renders for diagnosis instead of aborting (D015). Mirrors the
                # rep-loop fallback; residual verticals are the checker's.
                ft_leader_fb: SolverResult | None = solve_episode_voice(
                    rhythm_grid=list(leader_free_grid.positions),
                    knots=ft_l_knots, existing_voice=None,
                    pl_low=pl_lo_u, pl_high=pl_hi_u, opening_degree=upper_open,
                    metre=metre, mode=mode, leading_tone_per_beat=ft_l_lt,
                    figure_targets=ft_l_fig,
                    phrase_position_start=0.8, phrase_position_end=1.0,
                )
                if ft_leader_fb is None:
                    # #0069: relax the tail leader too (hard blocks off) rather
                    # than abort on a feasibility fault (D015), mirroring the
                    # rep loop.
                    ft_leader_fb = solve_episode_voice(
                        rhythm_grid=list(leader_free_grid.positions),
                        knots=ft_l_knots, existing_voice=None,
                        pl_low=pl_lo_u, pl_high=pl_hi_u,
                        opening_degree=upper_open,
                        metre=metre, mode=mode, leading_tone_per_beat=ft_l_lt,
                        figure_targets=ft_l_fig,
                        phrase_position_start=0.8, phrase_position_end=1.0,
                        hard_constraints=False,
                    )
                assert ft_leader_fb is not None, (
                    "Episode free-tail leader solve failed even with hard "
                    "blocks off -- an unstable single-voice solve, not a "
                    "feasibility fault (#0069)."
                )
                ft_resamp_degs, ft_resamp_pls = _resample_to_grid(
                    result=ft_leader_fb,
                    source_grid=list(leader_free_grid.positions),
                    target_grid=list(follower_free_grid.positions),
                )
                ft_follower_fb: SolverResult | None = _organum_follower(
                    f_grid=follower_free_grid, f_knots=ft_f_knots,
                    resampled_degs=ft_resamp_degs,
                    resampled_pls=ft_resamp_pls,
                    leader_opening=upper_open,
                    leader_is_above=(leader_voices[-1] == 0),
                    lower_opening=lower_open,
                    pl_low=pl_lo_l, pl_high=pl_hi_l,
                    f_chord=None, f_fig=ft_f_fig,
                    metre=metre, mode=mode,
                    phrase_start=0.8, phrase_end=1.0,
                )
                assert ft_follower_fb is not None, (
                    "Episode free-tail organum follower solve failed even "
                    "with hard blocks off (#0069)."
                )
                ft_pair = (ft_leader_fb, ft_follower_fb)
                tail_fallback_msg: str = (
                    f"Episode bar {int(tail_onset / bar_length) + 1}: free "
                    f"tail joint solve infeasible even at a full-octave "
                    f"follower window; fell back to leader-aware organum "
                    f"(solo follower, hard blocks off). Residual verticals are "
                    f"left to the checker (#0069/#0054, D015)."
                )
                logger.warning(tail_fallback_msg)
                get_tracer().trace_decision(f"L2e {tail_fallback_msg}")
            ft_leader, ft_follower = ft_pair

        # Carry the interior voice through the directed free tail (#0081): the
        # tail's outer pair is solved and directed toward its target register,
        # so freeze it and layer the middle against it — the same reactive fill
        # the rep path uses as its fallback. Without this the tail bars sound
        # only two voices (the tenor silence at e.g. bars 17-18). Skipped for a
        # two-voice genre (middle_voices empty) and a pedal tail (which keeps
        # its two-voice texture over the held bass).
        ft_mid_v: int | None = None
        ft_mid_result: SolverResult | None = None
        ft_mid_grid: list[tuple[Fraction, Fraction]] | None = None
        ft_mid_open_deg: int | None = None
        ft_mid_open_oct: int | None = None
        if middle_voices and not tail_is_pedal:
            ft_mid_v = middle_voices[0]
            ft_mid_result, ft_mid_grid, ft_mid_open_deg, ft_mid_open_oct = (
                _layer_middle_voice(
                    middle_voice=ft_mid_v, top_voice=top_voice,
                    leader_voice=leader_voices[-1], leader_result=ft_leader,
                    leader_grid=leader_free_grid,
                    leader_base_pos=(
                        spec.opening_octave[leader_voices[-1]] * 7
                        + (upper_open - 1)
                    ),
                    leader_opening_degree=upper_open,
                    follower_voice=_pair_other(leader_voices[-1]),
                    follower_result=ft_follower, follower_grid=follower_free_grid,
                    follower_base_pos=(
                        tail_lower_open_oct * 7 + (tail_lower_open_deg - 1)
                    ),
                    follower_opening_degree=tail_lower_open_deg,
                    spec=spec, key=key, metre=metre, mode=mode,
                    harmonic_grid=harmonic_grid, scoring=scoring,
                    phrase_start=0.8, phrase_end=1.0,
                )
            )

        tail_result: RepetitionResult = RepetitionResult(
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
            middle_voice=ft_mid_v if ft_mid_result is not None else None,
            middle_degrees=(
                ft_mid_result.degrees if ft_mid_result is not None else None
            ),
            middle_pitch_levels=(
                ft_mid_result.pitch_levels if ft_mid_result is not None else None
            ),
            middle_grid=(
                tuple(ft_mid_grid) if ft_mid_grid is not None else None
            ),
            middle_opening_degree=ft_mid_open_deg,
            middle_opening_octave=ft_mid_open_oct,
        )
        return tail_result
    return None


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

    transforms: list[TransformSpec] = load_transforms()
    # The figure-selection cadence zone matches the solver's own
    # (cadential_safe gates where the solver opens its cadence pull).
    cadence_onset: float = load_solver_config().cadence_onset

    statement_span: Fraction = _statement_span(skeleton=spec.skeleton, metre=metre)

    exchange_at: int = spec.exchange_at if spec.exchange_at is not None else spec.repetition_count

    # The structural pair: the two outer voices carry the skeleton's two
    # lines; any interior voice is layered separately (three_voice_texture.md
    # T1b). For the two-voice genres these are {0, 1} and every expression
    # below is byte-identical to the old literal `1`/`1 - v` forms.
    voices_present: list[int] = sorted(scoring.assignments)
    top_voice: int = voices_present[0]
    bottom_voice: int = voices_present[-1]
    # Interior voices carry no skeleton line; they are layered against the
    # frozen outer pair (three_voice_texture.md T1b sub-step 3). Empty for the
    # two-voice genres, so every middle path below is inert and the output is
    # byte-identical. A three-voice consort has the single middle voice {1}.
    middle_voices: list[int] = [
        v for v in voices_present if v not in (top_voice, bottom_voice)
    ]

    def _pair_other(v: int) -> int:
        """The opposite member of the structural (outer) pair. For {0, 1}
        this is 1 - v; for a three-voice consort's {0, 2} it maps 0<->2."""
        return top_voice + bottom_voice - v

    cumulative_offset: Fraction = Fraction(0)
    results: list[RepetitionResult] = []
    leader_voices: list[int] = []
    # Per-voice figure selections across the whole episode (M5b): the
    # Rule of Three reads this so no figure sequences more than twice.
    figure_history: dict[int, list[str]] = {}

    # The episode-invariant context every repetition and the free tail read
    # (M002): bundled once so the rep/tail bodies take it as a single frozen
    # argument instead of a dozen loose parameters.
    ctx: _EpisodeContext = _EpisodeContext(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, prev_seam=prev_seam, next_seam=next_seam,
        key=key, root_pc=root_pc, mode=mode, scale=scale,
        transforms=transforms, cadence_onset=cadence_onset,
        statement_span=statement_span, exchange_at=exchange_at,
        episode_onset=episode_onset, episode_end=episode_end,
        top_voice=top_voice, bottom_voice=bottom_voice,
        middle_voices=middle_voices,
    )

    for r in range(spec.repetition_count):
        rep_out: _RepetitionOutput = _render_repetition(
            ctx=ctx, r=r, cumulative_offset=cumulative_offset,
            figure_history=figure_history,
        )
        results.append(rep_out.result)
        leader_voices.append(rep_out.leader_voice)
        cumulative_offset += rep_out.advance

    # 13. Free tail (directed voice-leading toward the target register):
    #     extracted to _render_free_tail; None when there is no tail to render.
    tail_out: RepetitionResult | None = _render_free_tail(
        ctx=ctx, cumulative_offset=cumulative_offset,
        results=results, leader_voices=leader_voices,
        figure_history=figure_history,
    )
    if tail_out is not None:
        results.append(tail_out)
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
