"""Pitch arithmetic the phrase-exchange executor shares (`docs/Tier3_Design/intrada/_readme.md` S6.2): a window's
scale (its key's naturals with the slot's raises), a diatonic step, the nearest pitch of a pitch-class set inside a
compass, the bass a chord stands on, and the parallel-perfect test every choice prices."""
from __future__ import annotations

from common.domain import HarmonicSlot
from theory.grid_harmony import natural_scale_pcs

_OCTAVE = 12
_PERFECT = frozenset({0, 7})
_MINOR_THIRD, _TRITONE = 3, 6
_MIDI_LOW, _MIDI_HIGH = 12, 120


def scale_of(slot: HarmonicSlot) -> tuple[int, ...]:
    """The window's seven pitch classes, low to high from its tonic, each raised natural raised."""
    return tuple((pc + 1) % _OCTAVE if pc in slot.raised_natural_pcs else pc  # lawcheck: L028 pitch-class wrap
                 for pc in natural_scale_pcs(key=slot.local_key))


def degree_pc(slot: HarmonicSlot, degree: int) -> int:
    return scale_of(slot)[degree - 1]


def stepped(pitch: int, steps: int, scale: tuple[int, ...]) -> int:
    """*pitch* moved *steps* scale steps (from the nearest scale tone at or below it)."""
    ladder = pitches(frozenset(scale), _MIDI_LOW, _MIDI_HIGH)
    position = max(i for i, p in enumerate(ladder) if p <= pitch)
    assert 0 <= position + steps < len(ladder), f"{steps} steps from MIDI {pitch} leave the MIDI range"
    return ladder[position + steps]


def pitches(pcs: frozenset[int], low: int, high: int) -> list[int]:
    return [p for p in range(low, high + 1) if p % _OCTAVE in pcs]  # lawcheck: L028 pitch-class fold


def bass_pc(slot: HarmonicSlot) -> int:
    """The chord's bass: its root, or its third where the triad is diminished (it stands in first inversion)."""
    diminished = {(slot.root_pc + _MINOR_THIRD) % _OCTAVE, (slot.root_pc + _TRITONE) % _OCTAVE} <= slot.chord_pcs  # lawcheck: L028 pitch-class fold
    return (slot.root_pc + _MINOR_THIRD) % _OCTAVE if diminished else slot.root_pc  # lawcheck: L028 pitch-class fold


def parallel(a0: int | None, a1: int, b0: int | None, b1: int) -> bool:
    """Two parts moving in the same direction from one perfect interval into another of the same size."""
    if a0 is None or b0 is None or a0 == a1 or b0 == b1:
        return False
    before, after = (a0 - b0) % _OCTAVE, (a1 - b1) % _OCTAVE  # lawcheck: L028 interval class
    return before == after and after in _PERFECT and (a1 - a0) * (b1 - b0) > 0
