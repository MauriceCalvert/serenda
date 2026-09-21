"""Beat-aligned grid extension, truncation, and the per-repetition follower grid.

Split from render_grids.py (M008 size): the grid-shaping leaf helpers that pad a
transformed grid out to a beat-aligned end, drop positions past a boundary, and
combine both for one follower repetition. Re-exported from episode.render_grids so
external callers resolve the original module path unchanged.
"""
from __future__ import annotations

from fractions import Fraction

from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)


def _snap_last_to_next_beat(
    positions: list[tuple[Fraction, Fraction]],
    knot_mask: list[bool],
    shorts: list[bool],
    last_end: Fraction,
    target_end: Fraction,
    beat: Fraction,
) -> Fraction:
    """Snap the last position to the next beat when it ends between beats.

    Stretches the last grid position to the next beat (natural sustain on the
    phrase's final note) -- UNLESS that position is the marked short of a dotted
    pair (#0019, OD-5): stretching the snap degenerates the figure (3/16+1/16 ->
    3/16+3/16, a tresillo), so a new beat-filling free position is appended
    instead. Mutates *positions*/*knot_mask*/*shorts* in place and returns the
    updated last_end (unchanged when no snap applies).
    """
    if last_end >= target_end:
        return last_end
    remainder: Fraction = last_end % beat
    if remainder == Fraction(0):
        return last_end
    next_beat: Fraction = last_end + (beat - remainder)
    if next_beat > target_end:
        return last_end
    if shorts[-1]:
        # The snap keeps its duration; the gap to the next beat becomes a
        # fresh free position.
        positions.append((last_end, next_beat - last_end))
        knot_mask.append(False)
        shorts.append(False)
    else:
        prev_onset, prev_dur = positions[-1]
        positions[-1] = (
            prev_onset, prev_dur + (next_beat - last_end),
        )
    return next_beat


def _extend_grid(
    grid: TransformedGrid,
    target_end: Fraction,
    metre: tuple[int, int],
) -> TransformedGrid:
    """Extend a grid to *target_end* with beat-aligned free positions.

    If the skeleton's last note ends between beats, the last grid position is
    snapped to the next beat (see _snap_last_to_next_beat). Extension positions
    then fall on the beat grid -- no notes between beats.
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

    last_end = _snap_last_to_next_beat(
        positions=positions, knot_mask=knot_mask, shorts=shorts,
        last_end=last_end, target_end=target_end, beat=beat,
    )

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
    metre: tuple[int, int],
) -> TransformedGrid:
    """The follower's grid for one repetition (#0024): the transformed material
    EXTENDED with beat-aligned free positions to *rep_end*, then truncated to that
    boundary (a lower line longer than the span still ends at it).

    The extension is UNCONDITIONAL, exactly as the leader's is (`_leader_line`
    extends every rep's grid), because the question it answers is not *does this
    rep close the episode* but *is this rep's material shorter than its span* --
    and a FRAGMENTED rep is that case at every index. The repetition advances by a
    whole statement whatever fragment it states (`_finalise_repetition`), while a
    rep keeping n of the skeleton's notes carries only those notes' durations
    (`_build_rep_slice`, `_slice_lower_to_span`), so the follower ran out of
    material mid-span and the texture collapsed to a bars-long solo -- #0439's
    HOLE, measured at half a bar of silence on a rep both fragmented and
    diminished. Gating this on `is_last_rep` fixed the one span where the solo ran
    to the episode's end and left every interior fragment holed. The motor THINS
    (the extension is beat-aligned free positions the solver fills), it does not
    HALT (operator ruling 2026-09-19)."""
    grid: TransformedGrid = apply_transform(
        base_durations=base_durations, transform=transform,
        onset_offset=rep_onset,
    )
    grid = _extend_grid(grid=grid, target_end=rep_end, metre=metre)
    return _truncate_grid(grid=grid, boundary=rep_end)
