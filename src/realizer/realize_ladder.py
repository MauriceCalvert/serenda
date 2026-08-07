"""The chord-tone ladder seam for the VM primitives (recipe_driven_realizer.md S5.1, L025).

The ladder itself is `register.chord_ladder_pos` -- ONE shared implementation (A007), which
`figuration_pedal` also uses. This module is the realizer's thin seam onto it plus the
degree helper the RawNote field needs.

Until T3 the rungs here were `_TRIAD_POS_OFFSETS = (0, 2, 4)`: a fixed diatonic triad tiled
by 7, which never consulted `slot.chord_pcs` at all. On a dom7 slot it emitted root/3rd/5th,
all of which ARE in `chord_pcs`, so `realize_contract`'s assertion passed and the planned
seventh was never a candidate -- finding #0294. The ladder is now chord-derived and the root
is the bass's (D4).
"""
from __future__ import annotations

from common.domain import HarmonicSlot
from register.chord_ladder_pos import chord_tone_pos as _chord_tone_pos
from register.chord_ladder_pos import rungs_per_octave as _rungs_per_octave

_DEGREES_PER_OCTAVE: int = 7


def chord_tone_pos(*, base_pos: int, rung: int, slot: HarmonicSlot) -> int:
    """The `rung`-th chord tone above (rung >= 0) or below (rung < 0) `base_pos`."""
    return _chord_tone_pos(base_pos=base_pos, rung=rung, slot=slot)


def rungs_per_octave(*, slot: HarmonicSlot) -> int:
    """Rungs before this chord's ladder tiles an octave -- the unit D4 made variable."""
    return _rungs_per_octave(slot)


def degree_of_pos(*, pos: int) -> int:
    """The 1-based diatonic degree a diatonic position denotes (for the RawNote degree field)."""
    return pos % _DEGREES_PER_OCTAVE + 1
