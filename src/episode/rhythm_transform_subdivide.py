"""Subdivision helpers for rhythm transforms.

Split single note durations into equal, dotted, or reverse-dotted parts,
with the dotted-short mask (#0019) that guards the snap downstream.
See docs/Tier4_Specs/rhythm_transform.md.
"""
from __future__ import annotations

from fractions import Fraction

from theory.sg_constants import VALID_DURATIONS


def _subdivide_undot(
    duration: Fraction,
) -> list[Fraction] | None:
    """Split a dotted duration into [undotted, dot-remainder] (long-short).

    Returns None if *duration* is not a dotted value or the parts are
    not in VALID_DURATIONS.  E.g. 3/16 -> [1/8, 1/16].
    """
    if duration.numerator != 3:
        return None
    undotted: Fraction = Fraction(1, duration.denominator)
    remainder: Fraction = duration - undotted
    if undotted not in VALID_DURATIONS or remainder not in VALID_DURATIONS:
        return None
    return [undotted, remainder]


def _subdivide_equal(
    duration: Fraction,
    n: int,
) -> list[Fraction]:
    """Split *duration* into *n* equal parts."""
    part: Fraction = duration / n
    return [part] * n


def _subdivide_dotted(
    duration: Fraction,
) -> list[Fraction]:
    """Split *duration* into dotted pair: [3d/4, d/4]."""
    long: Fraction = duration * Fraction(3, 4)
    short: Fraction = duration * Fraction(1, 4)
    return [long, short]


def _subdivide_reverse_dotted(
    duration: Fraction,
) -> list[Fraction]:
    """Split *duration* into reverse-dotted pair: [d/4, 3d/4]."""
    short: Fraction = duration * Fraction(1, 4)
    long: Fraction = duration * Fraction(3, 4)
    return [short, long]


def _pattern_parts(
    duration: Fraction,
    n: int,
    pattern: str,
) -> tuple[list[Fraction], list[bool]]:
    """(sub-durations, dotted-short mask) for a subdivision *pattern* (A001:
    early-return dispatch, not an if/elif chain). An unknown pattern is a
    construction error."""
    if pattern == "equal":
        # #0019 root cause: halving a DOTTED value "equally" produces
        # two dotted halves (3/8 -> 3/16+3/16), the dot without its
        # snap -- with the next note a 3+3+2 tresillo. A dotted note
        # divides in two as long-short (undotted + remainder), the
        # only baroque reading: 3/8 -> 1/4+1/8, 3/16 -> 1/8+1/16.
        if n == 2 and duration.numerator == 3:
            return (
                [duration * Fraction(2, 3), duration * Fraction(1, 3)],
                [False, True],
            )
        parts: list[Fraction] = _subdivide_equal(duration=duration, n=n)
        return (parts, [False] * len(parts))
    if pattern == "dotted":
        assert n == 2, (
            f"Dotted subdivision requires n=2, got n={n}"
        )
        return (_subdivide_dotted(duration=duration), [False, True])
    if pattern == "reverse_dotted":
        assert n == 2, (
            f"Reverse-dotted subdivision requires n=2, got n={n}"
        )
        return (_subdivide_reverse_dotted(duration=duration), [True, False])
    assert False, f"Unknown subdivision_pattern: {pattern!r}"


def _subdivide_note(
    duration: Fraction,
    n: int,
    pattern: str,
    min_input_duration: Fraction,
) -> tuple[list[Fraction], list[bool], list[bool]]:
    """Subdivide a single note.

    Returns (durations, knot_mask_segment, dotted_short_segment).
    First sub-note is always a knot; subsequent sub-notes are free.
    The dotted-short segment marks the SHORT of a dotted pair (#0019)
    so downstream grid surgery never stretches the snap.
    If the note is too short or the subdivision produces invalid
    durations, returns the original note unchanged (as a knot).
    """
    # Too short to subdivide
    if duration < min_input_duration:
        return [duration], [True], [False]

    # No subdivision requested
    if n <= 1:
        return [duration], [True], [False]

    # Compute sub-durations (pattern dispatch is data-shaped: _pattern_parts)
    parts: list[Fraction]
    shorts: list[bool]
    parts, shorts = _pattern_parts(duration=duration, n=n, pattern=pattern)

    # If any resulting duration falls outside the valid set, try
    # decomposing a dotted value into [undotted, remainder] instead
    # (e.g. 3/16 -> [1/8, 1/16]).  Otherwise keep the note intact.
    if not all(p in VALID_DURATIONS for p in parts):
        undot: list[Fraction] | None = _subdivide_undot(duration=duration)
        if undot is not None:
            # [undotted, dot-remainder]: the remainder is the snap.
            return undot, [True, False], [False, True]
        return [duration], [True], [False]

    # Knot mask: first is knot, rest are free
    mask: list[bool] = [True] + [False] * (len(parts) - 1)
    return parts, mask, shorts
