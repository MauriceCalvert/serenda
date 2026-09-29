"""Checks for `midi.midi_played`: in MIDI Serenda writes, a keyswitch arm and a played note are told
apart by velocity alone (docs/Tier4_Specs/performance_render.md S3.2).

The arm's velocity is RESERVED by the writer, so the truth table below is the whole contract. Its
must-reject half is the velocity-1 row: an arm is NOT a played note, which is exactly what the old
readers' `velocity > 0` got wrong. The literal velocities pin the spec's values, not the constants'.
"""
import mido

from common.constants import KEYSWITCH_VELOCITY, MIN_PLAYED_VELOCITY
from midi.midi_played import is_played_note_on, is_switch_arm


def check_the_spec_values_are_pinned() -> None:
    assert (KEYSWITCH_VELOCITY, MIN_PLAYED_VELOCITY) == (1, 2)


def check_the_arm_and_the_played_note_are_told_apart_by_velocity() -> None:
    table: list[tuple[mido.Message | mido.MetaMessage, bool, bool]] = [
        (mido.Message("note_on", note=24, velocity=0), False, False),     # a release
        (mido.Message("note_on", note=24, velocity=1), True, False),      # the arm: NOT played
        (mido.Message("note_on", note=60, velocity=2), False, True),      # the softest played note
        (mido.Message("note_on", note=60, velocity=127), False, True),
        (mido.Message("note_off", note=60, velocity=64), False, False),
        (mido.Message("note_off", note=24, velocity=1), False, False),    # an off is never an arm
        (mido.Message("control_change", control=1, value=1), False, False),
        (mido.MetaMessage("set_tempo", tempo=500_000), False, False),
    ]
    for msg, arm, played in table:
        assert is_switch_arm(msg) is arm, f"is_switch_arm({msg}) should be {arm}"
        assert is_played_note_on(msg) is played, f"is_played_note_on({msg}) should be {played}"
