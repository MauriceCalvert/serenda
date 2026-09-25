"""The exact MIDI-to-position inverse (`theory.harmony_scale.diatonic_pos_of_midi`; prelude_voices.md S10 S1.5a R0).

It is `diatonic_pos_to_midi` run backwards on the same origin, stated once: the solo line's `solo_line_pitch.to_pos`
is its asserting reader, and the N-voice companion thread reads it across a key seam. Must-reject (E007): a
chromatic pitch has no position -- None, never the nearest degree (L025) -- and `to_pos`, which seats natural pitches
only, still refuses one by name.
"""
import pytest

from common.constants import KEY_PC
from composition_model.solo_line_pitch import to_pos
from theory.harmony_scale import (MAJOR_SCALE_ST, MINOR_HARMONIC_ST, MINOR_MELODIC_ST, MINOR_SCALE_ST,
                                  diatonic_pos_of_midi, diatonic_pos_to_midi)

_SCALES = {"major": MAJOR_SCALE_ST, "minor": MINOR_SCALE_ST, "harmonic": MINOR_HARMONIC_ST,
           "melodic": MINOR_MELODIC_ST}


@pytest.mark.parametrize("scale_name", sorted(_SCALES))
def check_every_position_round_trips_in_every_key(scale_name: str) -> None:
    """Every root the key table names, every position from 14 to 56 (MIDI about 24 to 100): the inverse gives back
    the position its pitch came from."""
    scale = _SCALES[scale_name]
    for root_pc in sorted(set(KEY_PC.values())):
        for pos in range(14, 57):
            midi = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
            assert diatonic_pos_of_midi(midi=midi, root_pc=root_pc, scale=scale) == pos, (root_pc, pos, midi)


def check_a_wrapping_degree_keeps_its_octave() -> None:
    """B major's A#, its 7th degree (root 11 + 11 wraps past the octave): position 27 is A#4 (70) and inverts to 27;
    the next position, 28, is the octave's B4 (71), not a B an octave low."""
    assert diatonic_pos_to_midi(pos=27, root_pc=11, scale=MAJOR_SCALE_ST) == 70
    assert diatonic_pos_of_midi(midi=70, root_pc=11, scale=MAJOR_SCALE_ST) == 27
    assert diatonic_pos_of_midi(midi=71, root_pc=11, scale=MAJOR_SCALE_ST) == 28


@pytest.mark.parametrize("midi, root_pc, scale", [
    (63, 5, MAJOR_SCALE_ST),        # D#4 in F major
    (61, 0, MAJOR_SCALE_ST),        # C#4 in C major
    (68, 9, MINOR_SCALE_ST),        # G#4 in natural A minor
], ids=["D# in F", "C# in C", "G# in natural A minor"])
def check_a_chromatic_pitch_has_no_position(midi: int, root_pc: int, scale: tuple[int, ...]) -> None:
    """Must-reject: a pitch class off the scale returns None -- never snapped to a neighbour (L025)."""
    assert diatonic_pos_of_midi(midi=midi, root_pc=root_pc, scale=scale) is None


def check_the_scale_decides_what_is_chromatic() -> None:
    """G#4 is a degree of HARMONIC A minor (its raised 7th), so it has a position there and none in the natural."""
    pos = diatonic_pos_of_midi(midi=68, root_pc=9, scale=MINOR_HARMONIC_ST)
    assert pos is not None and diatonic_pos_to_midi(pos=pos, root_pc=9, scale=MINOR_HARMONIC_ST) == 68


def check_to_pos_refuses_a_chromatic_pitch_by_name() -> None:
    """Must-reject: the solo line seats natural pitches only, so `to_pos` asserts where the inverse finds none."""
    with pytest.raises(AssertionError, match="is not on .*natural scale; the line seats natural pitches only"):
        to_pos(63, (5, "major"))
    assert to_pos(65, (5, "major")) == diatonic_pos_of_midi(midi=65, root_pc=5, scale=MAJOR_SCALE_ST)
