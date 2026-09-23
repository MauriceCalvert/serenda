"""Tiled free-tail grid, lower-voice slicing, and transform lookup.

Split from render_grids.py (M008 size): the leaf helpers that tile a transform's
sub-beat pattern across the directed free tail, slice the lower voice to a target
span, and resolve a TransformSpec by name. Re-exported from episode.render_grids so
external callers resolve the original module path unchanged.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_duration import GENERATOR_FLOOR, RUN_ON_MIN, RUN_ON_NOTES
from common.domain import PairedSkeleton
from episode.rhythm_transform import (
    TransformSpec,
    TransformedGrid,
    apply_transform,
)

# A directed free tail is a PATH -- it departs an opening and arrives at a target -- so its grid
# must carry a departure and an arrival: `RUN_ON_NOTES` positions, each at least the generator's
# finest note. One position is not a path: the solver refuses it (solver_path.solve_episode_voice
# asserts >= 2 grid positions and >= 2 knots), and rightly, since a single note cannot be directed
# anywhere.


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


def _tile(
    *, pattern: tuple[Fraction, ...], tail_onset: Fraction, episode_end: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """Lay *pattern* end to end from *tail_onset*, shortening the last tile to land exactly on
    *episode_end*. Pure: the window and the pattern decide everything."""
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
    return positions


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
    before. The final tile is shortened to land on episode_end.

    The window is whatever the episode has left, and the episode's LENGTH is not this
    function's business: a tail of any window at least `RUN_ON_MIN` long must be renderable. When
    the window is too short to hold two tiles, the pattern is DIMINISHED -- halved, keeping its
    proportions and so its rhythmic identity -- until it does (#0502), but never off the
    generator's lattice: a halving that would put a note below `GENERATOR_FLOOR` or off its
    multiples is not taken, and a window the pattern still cannot fill twice is tiled in the
    generator's finest note. Halving past the lattice turned a sixteenth-long tail into 5/128s,
    which no score can carry (invention C/1019); the planner no longer leaves a run-on that
    short, and this refuses one."""
    assert episode_end - tail_onset >= RUN_ON_MIN, (
        f"the free tail [{tail_onset}, {episode_end}) is {episode_end - tail_onset} long, under "
        f"the {RUN_ON_MIN} a directed run-on needs ({RUN_ON_NOTES} notes of at least "
        f"{GENERATOR_FLOOR}). The planner leaves a run-on that is empty or at least that long "
        f"(episode_planner_build._fill_schedule) -- the caller opened a tail it has no time for")
    base: TransformedGrid = apply_transform(
        base_durations=base_durations, transform=transform,
    )
    pattern: tuple[Fraction, ...] = tuple(d for _o, d in base.positions)
    assert pattern, "transform produced an empty duration pattern"
    positions: list[tuple[Fraction, Fraction]] = _tile(
        pattern=pattern, tail_onset=tail_onset, episode_end=episode_end)
    while len(positions) < RUN_ON_NOTES and _on_lattice(tuple(d / 2 for d in pattern)):
        pattern = tuple(d / 2 for d in pattern)
        positions = _tile(pattern=pattern, tail_onset=tail_onset, episode_end=episode_end)
    if len(positions) < RUN_ON_NOTES:
        # The pattern can halve no further on the lattice: the window is walked in its finest note.
        positions = _tile(pattern=(GENERATOR_FLOOR,), tail_onset=tail_onset,
                          episode_end=episode_end)
    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(False for _ in positions),
        transform_name=transform.name,
    )


def _on_lattice(pattern: tuple[Fraction, ...]) -> bool:
    """Whether every duration of *pattern* is a whole number of the generator's finest note."""
    return all(d >= GENERATOR_FLOOR and d % GENERATOR_FLOOR == 0 for d in pattern)


def _get_transform(name: str, transforms: list[TransformSpec]) -> TransformSpec:
    """Look up a TransformSpec by name."""
    for t in transforms:
        if t.name == name:
            return t
    assert False, f"Transform {name!r} not found in loaded transforms"
