"""Stamp the diminished-seventh hinge and the receiving dominant into the plan."""

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from common.domain_model_parts import PITCH_CLASSES
from planner.key_planner import key_above, tonic_midi_class
from theory.grid_harmony import alterations_from_chord, natural_scale_pcs, slot_at
from tracer import Tracer

_MINOR_THIRD = 3
_SEMITONE = 1
_DOMINANT_SEVENTH_AND_FLAT_NINTH = (3, 5)


def _hinge(slot: HarmonicSlot, *, target: str) -> HarmonicSlot:
    spelling = key_above(key=target, interval=_MINOR_THIRD, minor=True)
    leading = (tonic_midi_class(key=spelling) - _SEMITONE) % PITCH_CLASSES  # lawcheck: L028 pitch-class wrap
    chord = frozenset((leading + step) % PITCH_CLASSES for step in range(0, PITCH_CLASSES, _MINOR_THIRD))
    return replace(slot, local_key=spelling, root_pc=leading, chord_pcs=chord, function="D", numeral="viio7",
                   raised_natural_pcs=alterations_from_chord(chord_pcs=chord, local_key=spelling))


def _receiving_dominant(slot: HarmonicSlot) -> HarmonicSlot:
    scale = natural_scale_pcs(key=slot.local_key)
    chord = slot.chord_pcs | {scale[i] for i in _DOMINANT_SEVENTH_AND_FLAT_NINTH}
    return replace(slot, chord_pcs=chord, numeral="V7",
                   raised_natural_pcs=alterations_from_chord(chord_pcs=chord, local_key=slot.local_key))


def hinges(*, grid: HarmonicGrid, journey: list[tuple[int, str]], bar: Fraction, tracer: Tracer) -> HarmonicGrid:
    replacements: dict[Fraction, HarmonicSlot] = {}
    for start, key in journey[1:]:
        on = (start - 1) * bar
        outgoing = _hinge(slot_at(grid=grid, onset=on - bar), target=key)
        incoming = _receiving_dominant(slot_at(grid=grid, onset=on))
        assert outgoing.chord_pcs == incoming.chord_pcs - {incoming.root_pc}, (
            f"bar {start}: the diminished seventh must be retained over the new dominant")
        replacements[outgoing.start] = outgoing
        replacements[incoming.start] = incoming
        tracer.trace_decision(f"Chromatic hinge before bar {start}: {outgoing.local_key} vii diminished -> {key} V7b9")
    return HarmonicGrid(slots=tuple(replacements.get(slot.start, slot) for slot in grid.slots))
