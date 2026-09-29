"""Tell a keyswitch ARM from a PLAYED note in MIDI that Serenda wrote.

A keyswitch arm is a note_on/note_off pair one tick before the note it conditions: it selects a
sample and never sounds (docs/Tier4_Specs/performance_render.md S3.2). Its ONLY mark in the file
is its velocity, `KEYSWITCH_VELOCITY` (1). The writer RESERVES that value: no played note is ever
written at it (`exordium.exordium_shape.shape_for_render` refuses one, the target and profile
validators refuse a source that could produce one). So a reader of Serenda's performance MIDI --
the `.mid` / `.human.mid` the exordium writer produces -- tells the two apart by velocity alone,
through these predicates, and never re-derives the rule as `velocity > 0` (which reads every arm as
a note).

The contract is Serenda's writer's, NOT MIDI's. Foreign MIDI makes no such promise: the Bach
corpus plays 601 notes at velocity 1 across 53 source files. Readers of source or corpus MIDI keep
`velocity > 0` -- `tools/corpus/midi_to_note.py`, `subject_generator.subject_import_read`, the
canonical `midi_load`, and `tools/midi_read.py` (what `tools/humanise_midi.py` reads any `.mid`
through) -- or they would silently drop real notes.
"""
from mido.messages import BaseMessage

from common.constants import KEYSWITCH_VELOCITY, MIN_PLAYED_VELOCITY


def is_switch_arm(msg: BaseMessage) -> bool:
    """True for a keyswitch arm's note_on: velocity `KEYSWITCH_VELOCITY`, reserved for it."""
    return msg.type == "note_on" and msg.velocity == KEYSWITCH_VELOCITY


def is_played_note_on(msg: BaseMessage) -> bool:
    """True for the note_on of a note that SOUNDS: neither a release (velocity 0) nor an arm."""
    return msg.type == "note_on" and msg.velocity >= MIN_PLAYED_VELOCITY
