"""Admit a complete pedal arpeggio ladder in the bound player's compass."""

from common.constants import CHROMATIC_RAISE_SEMITONES, DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicSlot, Instrument
from realizer.realize_ladder import chord_tone_midi, rungs_per_octave
from register.skeleton import key_pos_midi, octave_seats, root_degree_in_frame

_THIRD_FROM_ROOT = 2


def rotated_ladder(*, slot: HarmonicSlot, frame_key: str, instrument: Instrument,
                   root_target: int, rung_count: int) -> tuple[int, int, int]:
    """Return the root position, first rung and relative landing of a full-width ladder."""
    degree = root_degree_in_frame(slot=slot, frame_key=frame_key)
    pos_midi = key_pos_midi(key=frame_key)
    cycle = rungs_per_octave(slot=slot, include_root=True)
    choices: list[tuple[tuple[bool, int, int, int], tuple[int, int, int]]] = []
    for octave, midi in octave_seats(degree, frame_key, 0, 0, instrument.sounding_high):
        base = octave * DIATONIC_DEGREE_COUNT + degree - 1
        for start in range(cycle):
            notes = [chord_tone_midi(base_pos=base, rung=rung, slot=slot, pos_midi=pos_midi, include_root=True)
                     for rung in range(start, start + rung_count)]
            if not all(instrument.in_range(pitch=pitch) and (
                pitch % PIECE_OCTAVE_SEMITONES not in slot.raised_natural_pcs  # lawcheck: L028 pitch-class identity
                or instrument.in_range(pitch=pitch + CHROMATIC_RAISE_SEMITONES)
            ) for pitch, _ in notes):
                continue
            landing = next((index for index, (_, pos) in enumerate(notes)
                            if (pos - base) % DIATONIC_DEGREE_COUNT == _THIRD_FROM_ROOT), None)  # lawcheck: L028 chord-member identity
            if landing is not None:
                rank = (start != 0, abs(midi - root_target), start, midi)
                choices.append((rank, (base, start, landing)))
    assert choices, (
        f"No full {rung_count}-rung arpeggio in {slot.local_key} {slot.numeral} fits "
        f"{instrument.name} [{instrument.sounding_low}, {instrument.sounding_high}].")
    return min(choices)[1]
