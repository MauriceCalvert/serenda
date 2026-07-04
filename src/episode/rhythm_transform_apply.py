"""apply_transform and its per-type appliers (original / diminish / augment).

See docs/Tier4_Specs/rhythm_transform.md.
"""
from __future__ import annotations

from fractions import Fraction

from theory.sg_constants import VALID_DURATIONS
from theory.metre import split_to_valid

from episode.rhythm_transform_types import TransformSpec, TransformedGrid
from episode.rhythm_transform_subdivide import _subdivide_note


def apply_transform(
    base_durations: tuple[Fraction, ...],
    transform: TransformSpec,
    onset_offset: Fraction = Fraction(0),
) -> TransformedGrid:
    """Apply a rhythm transform to a base duration sequence.

    For type "original": durations unchanged, all positions are knots.

    For type "diminish": each note at position i is subdivided into
    subdivisions[i] equal parts (or dotted parts per subdivision_pattern).
    The first sub-note of each group is a knot; the rest are free.
    Notes shorter than min_input_duration are not subdivided.

    For type "augment": all durations doubled. All positions are knots.

    onset_offset shifts all onsets by a fixed amount.
    """
    assert len(base_durations) > 0, "base_durations must not be empty"
    assert all(d > Fraction(0) for d in base_durations), (
        f"All base_durations must be positive, got {base_durations}"
    )

    if transform.type == "original":
        return _apply_original(
            base_durations=base_durations,
            onset_offset=onset_offset,
            transform_name=transform.name,
        )
    if transform.type == "diminish":
        return _apply_diminish(
            base_durations=base_durations,
            transform=transform,
            onset_offset=onset_offset,
        )
    if transform.type == "augment":
        return _apply_augment(
            base_durations=base_durations,
            onset_offset=onset_offset,
            transform_name=transform.name,
        )
    assert False, f"Unknown transform type: {transform.type!r}"


def _apply_original(
    base_durations: tuple[Fraction, ...],
    onset_offset: Fraction,
    transform_name: str,
) -> TransformedGrid:
    """Original: no changes, all knots."""
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = onset_offset
    for dur in base_durations:
        positions.append((onset, dur))
        onset += dur
    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(True for _ in positions),
        transform_name=transform_name,
    )


def _apply_diminish(
    base_durations: tuple[Fraction, ...],
    transform: TransformSpec,
    onset_offset: Fraction,
) -> TransformedGrid:
    """Diminish: subdivide notes per the subdivisions list."""
    all_durs: list[Fraction] = []
    all_mask: list[bool] = []
    all_shorts: list[bool] = []

    for i, dur in enumerate(base_durations):
        # Get subdivision count; default to 1 if index beyond list
        n: int = (
            transform.subdivisions[i]
            if i < len(transform.subdivisions)
            else 1
        )
        parts, mask, shorts = _subdivide_note(
            duration=dur,
            n=n,
            pattern=transform.subdivision_pattern,
            min_input_duration=transform.min_input_duration,
        )
        all_durs.extend(parts)
        all_mask.extend(mask)
        all_shorts.extend(shorts)

    # Build positions with onsets
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = onset_offset
    for dur in all_durs:
        positions.append((onset, dur))
        onset += dur

    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(all_mask),
        transform_name=transform.name,
        dotted_short_mask=tuple(all_shorts),
    )


def _apply_augment(
    base_durations: tuple[Fraction, ...],
    onset_offset: Fraction,
    transform_name: str,
) -> TransformedGrid:
    """Augment: double all durations. Split overlong notes via split_to_valid."""
    all_durs: list[Fraction] = []
    all_mask: list[bool] = []

    for dur in base_durations:
        doubled: Fraction = dur * 2
        if doubled in VALID_DURATIONS:
            all_durs.append(doubled)
            all_mask.append(True)
        else:
            # Split overlong duration into valid pieces; all are knots
            parts: list[Fraction] = split_to_valid(dur=doubled)
            all_durs.extend(parts)
            all_mask.extend([True] * len(parts))

    # Build positions with onsets
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = onset_offset
    for dur in all_durs:
        positions.append((onset, dur))
        onset += dur

    return TransformedGrid(
        positions=tuple(positions),
        knot_mask=tuple(all_mask),
        transform_name=transform_name,
    )
