"""Pure integer/geometry helpers for diminution-figure selection.

The stable-hash weighted draw seed (`_unit_interval`), the diatonic-degree
arithmetic (`_degree_of_pl`, `_outward_offsets`), the chord-tone snap
(`_snap_to_chord_tone`) and the anti-planing interior reflection
(`_inverted_interior`) -- split out of `figure_select` for M008. All are
deterministic and IO-free (A005/A008).
"""
from __future__ import annotations

import hashlib
from fractions import Fraction

from common.constants import FIGURE_TILE_SNAP_MAX
from common.domain import HarmonicGrid, HarmonicSlot
from theory.grid_harmony import chord_degrees_in_frame, slot_at


def _unit_interval(token: str) -> float:
    """Stable hash of *token* into [0, 1). Not RNG (A005): pure
    arithmetic on the gap's own coordinates, identical every run."""
    digest: bytes = hashlib.md5(token.encode("ascii")).digest()
    return int.from_bytes(digest[:8], "big") / 2 ** 64


def _inverted_interior(degrees: tuple[int, ...], delta: int) -> tuple[int, ...]:
    """Reflect a figure's interior degrees about the straight line through
    its endpoints (0 -> delta over len-1 positions), so a follower forced
    onto the leader's lone fitting figure traces the MIRROR contour
    (contrary motion) instead of copying it (#0095). The endpoints (the
    knots) are preserved exactly. Pure integer reflection: target[i] =
    round(2 * line[i]) - degrees[i] with line[i] = delta * i / (len-1)."""
    n: int = len(degrees)
    assert n >= 3, f"need an interior to invert, got {n} degrees"
    out: list[int] = [0]
    for i in range(1, n - 1):
        line2: int = round(2 * delta * i / (n - 1))
        out.append(line2 - degrees[i])
    out.append(delta)
    return tuple(out)


def _degree_of_pl(deg_a: int, pl_a: int, pl: int) -> int:
    """The 1-based diatonic degree at pitch level *pl*, given that
    *pl_a* sits on degree *deg_a* (each +1 pitch level == +1 degree)."""
    return ((deg_a - 1 + (pl - pl_a)) % 7) + 1


def _outward_offsets(limit: int) -> list[int]:
    """0, -1, +1, -2, +2, ... up to +/- *limit* -- nearest-first, with
    the descending side preferred at each tie for determinism."""
    out: list[int] = [0]
    for d in range(1, limit + 1):
        out.extend((-d, d))
    return out


def _snap_to_chord_tone(
    *,
    pl_lin: int,
    onset: Fraction,
    deg_a: int,
    pl_a: int,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
) -> int:
    """Pitch level nearest *pl_lin* whose degree is a chord tone of the
    slot sounding at *onset* (a consonant segment boundary). Falls back
    to *pl_lin* when no chord tone lies within FIGURE_TILE_SNAP_MAX
    diatonic steps."""
    slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=onset)
    chord: frozenset[int] = chord_degrees_in_frame(
        slot=slot, frame_key=frame_key,
    )
    for off in _outward_offsets(FIGURE_TILE_SNAP_MAX):
        pl: int = pl_lin + off
        if _degree_of_pl(deg_a=deg_a, pl_a=pl_a, pl=pl) in chord:
            return pl
    return pl_lin
