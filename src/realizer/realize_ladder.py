"""The chord-tone ladder seam for the VM primitives (recipe_driven_realizer.md S5.1, L025).

The ladder itself is `register.chord_ladder_pos` -- ONE implementation (A007), which the
`figuration_pedal` renderer also used until T10 excised it. This module is the realizer's thin
seam onto it plus the
degree helper the RawNote field needs.

Until T3 the rungs here were `_TRIAD_POS_OFFSETS = (0, 2, 4)`: a fixed diatonic triad tiled
by 7, which never consulted `slot.chord_pcs` at all. On a dom7 slot it emitted root/3rd/5th,
all of which ARE in `chord_pcs`, so `realize_contract`'s assertion passed and the planned
seventh was never a candidate -- finding #0294. The ladder is now chord-derived and the root
is the bass's (D4).
"""
from __future__ import annotations

from typing import Callable

from common.domain import HarmonicSlot
from register.chord_ladder_pos import chord_tone_pos as _chord_tone_pos
from register.chord_ladder_pos import chord_tone_pos_and_pc as _chord_tone_pos_and_pc
from register.chord_ladder_pos import rungs_per_octave as _rungs_per_octave

_DEGREES_PER_OCTAVE: int = 7
_PITCH_CLASSES: int = 12


def chord_tone_pos(*, base_pos: int, rung: int, slot: HarmonicSlot,
                   include_root: bool = False) -> int:
    """The `rung`-th chord tone above (rung >= 0) or below (rung < 0) `base_pos`. `include_root`
    prepends the held-pedal root (chord_ladder_pos)."""
    return _chord_tone_pos(base_pos=base_pos, rung=rung, slot=slot, include_root=include_root)


def _snap_to_pc(midi: int, pc: int) -> int:
    """The MIDI NEAREST `midi` whose pitch class is `pc` (ties resolve upward). The alteration a
    chord tone carries over the frame key's diatonic pitch is at most a couple of semitones, and
    the ladder keeps its tones a third or wider apart, so this lands on the intended tone's real
    pitch without changing which chord tone sounds."""
    delta: int = (pc - midi) % _PITCH_CLASSES
    if delta > _PITCH_CLASSES // 2:
        delta -= _PITCH_CLASSES
    return midi + delta


def chord_tone_midi(
    *, base_pos: int, rung: int, slot: HarmonicSlot, pos_midi: Callable[[int], int],
    include_root: bool = False,
) -> tuple[int, int]:
    """The `rung`-th chord tone's (MIDI, diatonic position). The position comes from the ladder;
    its MIDI is `pos_midi(position)` SNAPPED to the chord's actual pitch class, so an altered chord
    tone -- a minor key's raised leading tone, a borrowed third -- sounds its real pitch instead of
    the frame key's diatonic approximation (#0294). BYTE-NEUTRAL on a diatonic triad, where the
    diatonic pitch already carries the chord's pitch class and the snap is a no-op. `include_root`
    prepends the held-pedal root (chord_ladder_pos)."""
    pos, pc = _chord_tone_pos_and_pc(base_pos=base_pos, rung=rung, slot=slot, include_root=include_root)
    return _snap_to_pc(pos_midi(pos), pc), pos


def rungs_per_octave(*, slot: HarmonicSlot, include_root: bool = False) -> int:
    """Rungs before this chord's ladder tiles an octave -- the unit D4 made variable. `include_root`
    counts the prepended held-pedal root (a triad becomes 3 rungs)."""
    return _rungs_per_octave(slot, include_root=include_root)


def degree_of_pos(*, pos: int) -> int:
    """The 1-based diatonic degree a diatonic position denotes (for the RawNote degree field)."""
    return pos % _DEGREES_PER_OCTAVE + 1
