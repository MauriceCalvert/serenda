"""Pitch-space steps for a free line over a held harmony (docs/Tier3_Design/toccata.md S6d.3): the shared vocabulary
of the sweep (`realizer.realize_sweep`) and the running line over a struck support (`realizer.realize_support`).

A line here walks DIATONIC POSITIONS of its frame key (`register.skeleton.key_pos_midi`, L025: every pitch an
explicit position). A position SOUNDS its natural pitch unless the slot raises that natural (the grid's one
alteration channel, `HarmonicSlot.raised_natural_pcs`: a minor key's leading tone under V), so a scale over the
dominant runs through the raised seventh, and the speller reads the same fact.

The path rule both lines walk lives in `realizer.step_paths` (split out at the M008 gate).
"""
from __future__ import annotations

from bisect import bisect_left

from common.domain import HarmonicSlot, Scoring
from register.skeleton import PosMidi

_PITCH_CLASSES: int = 12
_DEGREES_PER_OCTAVE: int = 7
_KEYBOARD_OCTAVES: int = 11          # positions 0..76 cover MIDI 12..127, every key an instrument here owns
_SIXTH, _SEVENTH = 5, 6              # the sixth and seventh degrees' positions in the frame's lowest octave
# Every diatonic position a line here may take, ascending.
KEYBOARD_POSITIONS: range = range(_KEYBOARD_OCTAVES * _DEGREES_PER_OCTAVE)


def hand_range(*, scoring: Scoring, voice: int) -> tuple[int, int]:
    """The range of the HAND a part rides (its instrument actuator's `range`, harpsichord.yaml), not the shared
    body's union `Scoring.voice_compass` gives every keyboard voice: the sweep's hand rule and the support's
    chord read the hand itself (toccata.md S6c.3)."""
    inst = scoring.assignments[voice]
    return inst.sounding_low, inst.sounding_high


def sounding(*, pos: int, pm: PosMidi, slot: HarmonicSlot) -> int:
    """The MIDI *pos* sounds over *slot*: its natural pitch, raised a semitone where the slot raises that natural."""
    natural: int = pm(pos)
    return natural + 1 if natural % _PITCH_CLASSES in slot.raised_natural_pcs else natural  # lawcheck: L028 pc


def nearest_pos(*, pm: PosMidi, midi: int) -> int:
    """The position whose natural pitch is nearest *midi*, the lower on a tie."""
    return min(KEYBOARD_POSITIONS, key=lambda q: (abs(pm(q) - midi), q))


def pos_sounding(*, pm: PosMidi, slot: HarmonicSlot, midi: int) -> int:
    """The position that SOUNDS exactly *midi* over *slot*; refused where none does (a pitch outside the key and
    the slot's raised naturals has no position, and is never snapped to one, L025)."""
    # A position's sounding pitch never falls as the position rises (its natural rises at least a semitone a degree,
    # the raise is one), so the first position sounding at least *midi* is the only one that can sound it first.
    first: int = bisect_left(KEYBOARD_POSITIONS, midi, key=lambda q: sounding(pos=q, pm=pm, slot=slot))
    candidates: list[int] = [first] if first < len(KEYBOARD_POSITIONS) and sounding(
        pos=first, pm=pm, slot=slot) == midi else []
    assert candidates, (
        f"MIDI {midi} is no position of the frame over the slot {slot.numeral} in {slot.local_key} (raised naturals "
        f"{sorted(slot.raised_natural_pcs)}): a line pitch must be a key degree or a raised natural the grid states")
    return candidates[0]


def scale_positions(*, pm: PosMidi, slot: HarmonicSlot, lo: int, hi: int) -> list[int]:
    """Ascending positions inside [*lo*, *hi*] (MIDI) a scale over *slot* steps through: every degree, save the
    natural sixth where the slot raises the seventh and not the sixth -- the step between them is an augmented second
    (B-flat to C-sharp over A in D minor), which Bach's running lines over the dominant leave out or smooth; a line
    here leaves it out, outlining the dominant 5 -> 7 (S6d.6: Bob, Dm/1002, eight augmented seconds in two bars)."""
    sixth: int = pm(_SIXTH) % _PITCH_CLASSES  # lawcheck: L028 pc
    seventh: int = pm(_SEVENTH) % _PITCH_CLASSES  # lawcheck: L028 pc
    gap: bool = seventh in slot.raised_natural_pcs and sixth not in slot.raised_natural_pcs
    return [q for q in KEYBOARD_POSITIONS if lo <= sounding(pos=q, pm=pm, slot=slot) <= hi
            and not (gap and pm(q) % _PITCH_CLASSES == sixth)]  # lawcheck: L028 pc


def chord_positions(*, pm: PosMidi, slot: HarmonicSlot, lo: int, hi: int) -> list[int]:
    """Ascending positions inside [*lo*, *hi*] (MIDI) that sound a member of *slot*'s chord."""
    return [q for q in KEYBOARD_POSITIONS
            if lo <= sounding(pos=q, pm=pm, slot=slot) <= hi
            and sounding(pos=q, pm=pm, slot=slot) % _PITCH_CLASSES in slot.chord_pcs]  # lawcheck: L028 pc


