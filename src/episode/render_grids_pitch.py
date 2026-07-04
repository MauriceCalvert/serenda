"""Pitch-level <-> degree/MIDI conversion and degree-snap primitives.

Split from render_grids.py (M008 size): the leaf helpers that transpose a voice's
degrees/pitch-levels, snap a pitch level onto a desired degree (or the nearest of a
set), and convert a pitch level to (degree, octave, midi). Re-exported from
episode.render_grids so external callers resolve the original module path unchanged.
"""
from __future__ import annotations

from theory.harmony import (
    diatonic_pos_to_midi,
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
