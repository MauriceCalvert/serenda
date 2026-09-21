"""Setup helpers for the directed free-tail phase of the episode renderer.

These leaf helpers derive the free tail's start/target register frame, its
tiled rhythm grids, and the functional target snap at the joint (Phase H
item 3). They are pure: every value a step needs is passed by keyword and
every value it produces is returned, so the facade (`render_free_tail`) keeps
the exact control flow and evaluation order the single function had.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import EpisodeSpec, HarmonicGrid, HarmonicSlot, Scoring
from episode.render_grids import (
    _compute_pl_range,
    _get_transform,
    _nearest_pl_for_degrees,
    _snap_pl_to_degree,
    _tiled_tail_grid,
)
from episode.render_types import RepetitionResult
from episode.rhythm_transform import TransformSpec, TransformedGrid
from theory.grid_harmony import (
    chord_degrees_in_frame,
    natural_scale_pcs,
    slot_at,
)


@dataclass(frozen=True)
class _FreeTailOpenings:
    """The free tail's start/target register frame: the previous repetition's
    handoff pitch levels, the (snapped-later) target pitch levels, the two
    voices' realised opening degrees, and each voice's pitch-level range."""
    prev: RepetitionResult
    start_upper_pl: int
    start_lower_pl: int
    target_upper_pl: int
    target_lower_pl: int
    upper_open: int
    lower_open: int
    pl_lo_u: int
    pl_hi_u: int
    pl_lo_l: int
    pl_hi_l: int


def _free_tail_openings(
    spec: EpisodeSpec,
    scoring: Scoring,
    results: list[RepetitionResult],
    leader_voice: int,
    pair_other: int,
    key: str,
) -> _FreeTailOpenings:
    """Derive the free tail's register frame from the last repetition's handoff
    (`results[-1]`): the start pitch levels, the target pitch levels, each
    voice's opening degree, and its `_compute_pl_range` bounds. The leader is
    the last rep's leader; `pair_other` is the follower voice.

    THE TAIL INHERITS THE PREVIOUS REPETITION'S FRAME ENTIRE -- its opening degree
    as well as its opening octave (#0472). The frame is only a pl-zero reference,
    and keeping it means three things line up that could not before:

      * the tail OPENS where the repetition CLOSED. Its first knot is the carried
        pitch level, and read in the repetition's own frame that level realises the
        repetition's own last pitch, in BOTH voices. The former
        `((open_deg - 1 + pl) % 7) + 1` re-derivation built a THIRD frame: it kept
        the repetition's octave but took its degree modulo seven, so a carried level
        that had walked past a seventh moved that voice's opening by whole octaves --
        independently in each voice. The two could then open on opposite sides of each
        other, which is #0472's crossing: the joint solve's hard non-crossing veto
        runs from the SECOND position on (`solver_pair`: the DP SEEDS position 0 from
        the two voices' first knots and tests no vertical there), so a crossed opening
        is accepted by construction and survives to the emit gate, which rejects the
        whole piece. One grid position long -- exactly the sighting every row of
        #0472 records;
      * `target_pitch_level` reads as written. It is `(0, 0)` and the spec says the
        tail "settles near the final statement's own anchor"; pl zero is that anchor
        only in the statement's own frame;
      * the tail's stored frame is the repetition's, so the two lines are one line.

    The DP seed remains untested by the solver's own veto; that is a second, deeper
    hole recorded on #0472 and not repaired here (`solver_pair` is one file every
    pair solve goes through). What is repaired is the seat that PRODUCED the crossed
    seed."""
    prev: RepetitionResult = results[-1]
    start_upper_pl: int = prev.upper_pitch_levels[-1]
    start_lower_pl: int = prev.lower_pitch_levels[-1]
    target_upper_pl: int = spec.target_pitch_level[0]
    target_lower_pl: int = spec.target_pitch_level[1]
    upper_open: int = prev.upper_opening_degree
    lower_open: int = prev.lower_opening_degree
    pl_lo_u, pl_hi_u = _compute_pl_range(
        spec=spec, voice=leader_voice,
        opening_degree=upper_open, key=key,
        instrument_range=(
            scoring.assignments[leader_voice].sounding_low,
            scoring.assignments[leader_voice].sounding_high,
        ),
    )
    pl_lo_l, pl_hi_l = _compute_pl_range(
        spec=spec, voice=pair_other,
        opening_degree=lower_open, key=key,
        instrument_range=(
            scoring.assignments[pair_other].sounding_low,
            scoring.assignments[pair_other].sounding_high,
        ),
    )
    return _FreeTailOpenings(
        prev=prev, start_upper_pl=start_upper_pl, start_lower_pl=start_lower_pl,
        target_upper_pl=target_upper_pl, target_lower_pl=target_lower_pl,
        upper_open=upper_open, lower_open=lower_open,
        pl_lo_u=pl_lo_u, pl_hi_u=pl_hi_u, pl_lo_l=pl_lo_l, pl_hi_l=pl_hi_l,
    )


@dataclass(frozen=True)
class _FreeTailGrids:
    """The free tail's tiled rhythm grids (leader and follower) plus the two
    transforms they inherit from the last repetition and the endpoint onsets."""
    tail_l_transform: TransformSpec
    tail_f_transform: TransformSpec
    leader_free_grid: TransformedGrid
    follower_free_grid: TransformedGrid
    lf_first: Fraction
    lf_last: Fraction
    ff_first: Fraction
    ff_last: Fraction


def _free_tail_grids(
    spec: EpisodeSpec,
    transforms: list[TransformSpec],
    tail_onset: Fraction,
    episode_end: Fraction,
) -> _FreeTailGrids:
    """Build the leader/follower tiled tail grids (#0042/#0024) that inherit
    the last repetition's rhythm transform and tile its sub-beat pattern across
    [tail_onset, episode_end], and read out the two endpoint onsets each."""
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
    follower_free_grid: TransformedGrid = _tiled_tail_grid(
        base_durations=spec.skeleton.lower_durations,
        transform=tail_f_transform,
        tail_onset=tail_onset, episode_end=episode_end,
    )
    return _FreeTailGrids(
        tail_l_transform=tail_l_transform,
        tail_f_transform=tail_f_transform,
        leader_free_grid=leader_free_grid,
        follower_free_grid=follower_free_grid,
        lf_first=leader_free_grid.positions[0][0],
        lf_last=leader_free_grid.positions[-1][0],
        ff_first=follower_free_grid.positions[0][0],
        ff_last=follower_free_grid.positions[-1][0],
    )


def _free_tail_snap_targets(
    harmonic_grid: HarmonicGrid,
    lf_last: Fraction,
    key: str,
    target_upper_pl: int,
    target_lower_pl: int,
    upper_open: int,
    lower_open: int,
) -> tuple[int, int, HarmonicSlot, frozenset[int]]:
    """Snap the directed tail's targets to the grid's chord at the episode end
    (Phase H item 3): the upper voice to the nearest chord tone, the lower to
    the chord ROOT when it is diatonic to the frame else the nearest chord
    tone. Register intent is preserved -- a snap moves a target by at most 3
    diatonic steps. Returns the adjusted (upper, lower) target pitch levels, the
    end slot, and its chord degrees (all computed once here, the slot and chord
    degrees reused by the seam contract)."""
    end_slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=lf_last)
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
    return target_upper_pl, target_lower_pl, end_slot, end_chord_degrees
