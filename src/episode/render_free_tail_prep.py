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
    _get_transform,
    _nearest_pl_for_degrees,
    _pl_range_in_frame,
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
from theory.harmony_seat import nearest_diatonic_pos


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


def _arrival_endpoint(
    departure_midi: int | None,
    opening_degree: int,
    opening_octave: int,
    planned_pl: int,
    root_pc: int,
    scale: tuple[int, ...],
    band: tuple[int, int],
) -> tuple[int, tuple[int, int]]:
    """ONE voice's free-tail ENDPOINT pitch level and the pl WINDOW the tail solves in: the
    level nearest the pitch that voice OPENS ON in the next stamp, read in the tail's own
    frame, and the episode's planned band widened to admit it.

    THE TAIL WALKS THE VOICE INTO THE NEXT STATEMENT (#0435). Every episode ever planned
    carries `target_pitch_level=(0, 0)` -- "settle near the final statement's own anchor" --
    so the tail ended wherever its last repetition happened to have opened, and the entry
    after it opened wherever the entry planner had seated it. Nothing joined the two, and
    the continuing voice was therefore TELEPORTED into an entry rather than led there. Bob,
    blind on duetto G/1005: *"The engine relocates a voice to make room for an entry by
    leaping it there, rather than leading it there over the preceding two beats... Bach's
    continuing voice walks into position; this one is teleported."* Bach's own spine, over
    296 lower-led development entries of BWV 772-786: the continuing voice STEPS in --
    median 2 semitones, p90 7, an octave or more 3/296.

    The pitch is already here and was read by one carrier only. `driver_pipeline` renders
    the stamps AHEAD of the episodes and hands the renderer each voice's own first sounded
    pitch in the next stamp (`ctx.departure`, `driver_spans._voice_pitches_within` -- a
    stretto follower's own first note, not the pair's first common attack); before this
    only `render_certified_arpeggio` read it, for the carrier's band. It is an ARRIVAL, not
    a register hint: the caller's chord snap and the #0008 parallel veto still move this
    endpoint afterwards, so the tail lands on a chord tone at or within a step of it.

    THE WINDOW MUST ADMIT THE ARRIVAL, or the walk is only a shorter leap. The band is the
    episode's own planned register and `_pl_range_in_frame` derives the window from it; where
    the entry that follows is seated OUTSIDE that band -- duetto G/1005's peroration stretto
    seats the upper voice at G3 while the episode before it plans (62, 76), and duetto
    G/1008's entry at bar 6 opens it at 78 against a planned (62, 74) -- clamping the
    endpoint into the band guarantees a leap at the joint however well the tail is directed.
    So the band gives way: it is a SOFT hint at planning time (L003) and the arrival is a
    note that will sound. The physical bound does not give way and is not reached from here
    -- `seat_voice` derives the voice's own compass window from `Scoring.voice_capability`
    and the solve carries it separately as `comp_pl_low/comp_pl_high/allowed_pls`.

    A voice the next stamp does not sound -- or an episode with no next stamp at all, the
    two adjacent halves of a journey-split gap -- has no arrival to walk into and keeps the
    planned endpoint, the final statement's own anchor, inside the unwidened band, exactly
    as every episode did before this. That is the ABSENCE of a target, not a softened one;
    there is no weaker second rule here to degrade to."""
    if departure_midi is None:
        return planned_pl, band
    base_pos: int = opening_octave * 7 + (opening_degree - 1)
    pos: int = nearest_diatonic_pos(
        target_midi=departure_midi, root_pc=root_pc, scale=scale,
    )
    band_lo, band_hi = band
    arrival_pl: int = pos - base_pos
    return arrival_pl, (min(band_lo, arrival_pl), max(band_hi, arrival_pl))


def _free_tail_openings(
    spec: EpisodeSpec,
    scoring: Scoring,
    results: list[RepetitionResult],
    leader_voice: int,
    pair_other: int,
    key: str,
    departure: dict[int, int],
    root_pc: int,
    scale: tuple[int, ...],
) -> _FreeTailOpenings:
    """Derive the free tail's register frame from the last repetition's handoff
    (`results[-1]`): the start pitch levels, the target pitch levels, each
    voice's opening degree, and its `_pl_range_in_frame` bounds. The leader is
    the last rep's leader; `pair_other` is the follower voice. `departure` is each
    voice's own first sounded pitch in the next stamp, which the ENDPOINT aims at
    (`_arrival_endpoint`, #0435), which also widens the planned band into the window the
    tail solves in so the arrival is reachable.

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
      * the tail's ENDPOINT reads in the same frame as its opening. That endpoint is the
        next stamp's own opening pitch for the voice (`_arrival_endpoint`, #0435) and,
        where the next stamp does not sound it, the planned `target_pitch_level` -- which
        is `(0, 0)` and means "the final statement's own anchor"; pl zero is that anchor
        only in the statement's own frame;
      * the tail's stored frame is the repetition's, so the two lines are one line.

    The DP seed remains untested by the solver's own veto; that is a second, deeper
    hole recorded on #0472 and not repaired here (`solver_pair` is one file every
    pair solve goes through). What is repaired is the seat that PRODUCED the crossed
    seed."""
    prev: RepetitionResult = results[-1]
    start_upper_pl: int = prev.upper_pitch_levels[-1]
    start_lower_pl: int = prev.lower_pitch_levels[-1]
    upper_open: int = prev.upper_opening_degree
    lower_open: int = prev.lower_opening_degree
    band_u: tuple[int, int] = _pl_range_in_frame(
        spec=spec, voice=leader_voice,
        opening_degree=upper_open, key=key,
        instrument_range=(
            scoring.assignments[leader_voice].sounding_low,
            scoring.assignments[leader_voice].sounding_high,
        ),
        frame_octave=prev.upper_opening_octave,
    )
    band_l: tuple[int, int] = _pl_range_in_frame(
        spec=spec, voice=pair_other,
        opening_degree=lower_open, key=key,
        instrument_range=(
            scoring.assignments[pair_other].sounding_low,
            scoring.assignments[pair_other].sounding_high,
        ),
        frame_octave=prev.lower_opening_octave,
    )
    target_upper_pl, (pl_lo_u, pl_hi_u) = _arrival_endpoint(
        departure_midi=departure.get(leader_voice),
        opening_degree=upper_open, opening_octave=prev.upper_opening_octave,
        planned_pl=spec.target_pitch_level[0], root_pc=root_pc, scale=scale,
        band=band_u,
    )
    target_lower_pl, (pl_lo_l, pl_hi_l) = _arrival_endpoint(
        departure_midi=departure.get(pair_other),
        opening_degree=lower_open, opening_octave=prev.lower_opening_octave,
        planned_pl=spec.target_pitch_level[1], root_pc=root_pc, scale=scale,
        band=band_l,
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
