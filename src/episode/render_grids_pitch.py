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
    """Transpose a voice by *diatonic_steps*: its degrees move, wrapped into [1, 7]; its pitch
    levels do NOT.

    A pitch level is RELATIVE to the voice's opening degree -- the skeleton stores `pl - base_pl`,
    so the first is 0, and a note sounds at `anchor_octave * 7 + (opening_degree - 1) + pl`
    (`_snap_pl_to_degree`: the emitted degree is `opening_degree + pl`). Moving the opening
    degree therefore already moves every note by *diatonic_steps*; shifting the pitch levels too
    moved each note by TWICE the step while its degree claimed once (W6 section 3.1: a sequence
    stepping +1 per bar sounded +2 and left the instrument's range). The octave the transposed
    opening sits in is the anchor's (`_pl_range_and_octave`), chosen inside the planned band."""
    new_degrees: tuple[int, ...] = tuple(
        wrap_degree(d=d + diatonic_steps) for d in degrees
    )
    return new_degrees, tuple(pitch_levels)


def octave_carry(*, degree: int, steps: int) -> int:
    """How many octaves a line opening on `degree` crosses when transposed by `steps`: the degree
    wraps into [1, 7] (`_transpose_voice`), so a seat anchored on an octave must add this or the
    line falls back almost an octave instead of stepping on (W6 section 3.3: blind Bob, *"at every
    link both voices fall back a ninth, so the climb is a sawtooth"*)."""
    return (degree - 1 + steps) // 7  # lawcheck: L028 a degree position divided into whole octaves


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
