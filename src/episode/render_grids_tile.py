"""Tiled free-tail grid, lower-voice slicing, and transform lookup.

Split from render_grids.py (M008 size): the leaf helpers that tile a transform's
sub-beat pattern across the directed free tail, slice the lower voice to a target
span, and resolve a TransformSpec by name. Re-exported from episode.render_grids so
external callers resolve the original module path unchanged.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import PairedSkeleton
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)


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


def _get_transform(name: str, transforms: list[TransformSpec]) -> TransformSpec:
    """Look up a TransformSpec by name."""
    for t in transforms:
        if t.name == name:
            return t
    assert False, f"Transform {name!r} not found in loaded transforms"
