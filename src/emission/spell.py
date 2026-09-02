"""Chord-tone spelling for a figure that computes its final MIDI directly.

Moved out of `figuration_chromatic` at T2. The chromatic FAMILY dies with the budget stack
at T10, but this does not: `device_schedule_gather_harmony` and `realizer/spun_parallel` both
import it, so it is shared emission substrate rather than one family's helper.

A MOVE, not a copy -- the origin imports it from here (A007).
"""
from __future__ import annotations

from common.domain import HarmonicSlot

_PC = 12          # the octave, as a modulus: pitch class is `midi % _PC`


def spell_chord_tone(natural_midi: int, slot: HarmonicSlot) -> int:
    """Raise a natural chord-tone MIDI by a semitone where the slot warrants
    it (a leading tone under a functioning dominant -- the OD-1/B2 chord
    raise). Inline equivalent of spell_lines' chord-raise pass for a leaping
    figure (no stepwise-descent exception applies to an arpeggio); used by
    the chromatic path, which computes final MIDI directly so its explicit
    chromatic neighbours bypass spell_lines."""
    if natural_midi % _PC in slot.raised_natural_pcs:
        return natural_midi + 1
    # The mirror pass (planner_authority.md S10.3): a declared LOWERING drops the tone.
    # Symmetric here, unlike in `spell_line`: a leaping figure has no stepwise-descent
    # exception to inherit, so there is no asymmetry to preserve at this site.
    if natural_midi % _PC in slot.lowered_natural_pcs:
        return natural_midi - 1
    return natural_midi
