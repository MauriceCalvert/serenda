"""The chord-tone ladder -- explicit diatonic positions, no proximity (recipe_driven_realizer.md S5.1, L025).

A monotonic chord-tone sweep is laid on a ladder of the bar chord's TRIAD tones (root/3rd/5th)
tiled octave by octave upward from the bar's `fig_base_pos`. Using the triad (not the 7th chord)
keeps every adjacent rung a third or wider apart, so a monotonic run is a chord-tone LEAP run (the
V.arpeggio predicate) AND osc-clean by construction (no rung ever equals the rung two positions
away). `rung` may be negative (a descending run reaches below the base). Every position is EXPLICIT
(octave + degree), never inferred from proximity (L025).
"""
from __future__ import annotations

_TRIAD_POS_OFFSETS: tuple[int, int, int] = (0, 2, 4)   # root, 3rd, 5th as diatonic-position offsets
_DEGREES_PER_OCTAVE: int = 7                            # diatonic positions per octave


def chord_tone_pos(*, base_pos: int, rung: int) -> int:
    """The `rung`-th triad tone above (rung >= 0) or below (rung < 0) `base_pos`, ascending
    monotonically: root, 3rd, 5th, then the next octave's root, and so on."""
    n = len(_TRIAD_POS_OFFSETS)
    return base_pos + _TRIAD_POS_OFFSETS[rung % n] + _DEGREES_PER_OCTAVE * (rung // n)


def degree_of_pos(*, pos: int) -> int:
    """The 1-based diatonic degree a diatonic position denotes (for the RawNote degree field)."""
    return pos % _DEGREES_PER_OCTAVE + 1
