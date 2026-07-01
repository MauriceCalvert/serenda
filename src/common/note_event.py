"""The `.note`/`.mid` output primitives: the lowered note event + pitch naming.

`NoteEvent` is the value type the output writers (`exordium_writer`, the engine's
`subject_writer`) emit and the buffer-writer test fakes independently serialise;
`midi_name` renders the `.note` pitch column. They live in `common` (the infra
base) so neither the output writers nor `common.testing.fakes` reach into the
`subject_generator` engine for them (the former misfiling). Fields, order, and
the naming table are identical to the old `subject_writer._Event` / `_midi_name`
/ `NOTE_NAMES`, so this is a drop-in relocation.
"""
from fractions import Fraction
from typing import NamedTuple


class NoteEvent(NamedTuple):
    onset:    Fraction
    duration: Fraction
    pitch:    int
    channel:  int
    velocity: int


NOTE_NAMES: tuple[str, ...] = (
    "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B",
)


def midi_name(midi: int) -> str:
    """Note name string e.g. 'C4' for MIDI 60."""
    return f"{NOTE_NAMES[midi % 12]}{midi // 12 - 1}"
