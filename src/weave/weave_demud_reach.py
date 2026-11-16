"""Which notes the woven body's DEMUD may lift (`weaver._demud`, operator ruling 2026-08-31: a composed low note in the
sub-bass sounds an octave up): a note below the muddy floor whose octave stays in its part's compass, never a note of
a full subject statement or of an interior cadence's stamp (his R8). One predicate, read by the demud itself and by the
home steer (`weave_home_steer`), which must allow for every lift the demud may still make after the weave.
"""
from common.constants import MUDDY_FLOOR_MIDI
from common.domain_realisation import STAMP_ROLE, is_full_subject
from weave.weave_complex import Band
from weave.weave_note import Placed

_OCTAVE: int = 12


def liftable(note: Placed, compass: dict[int, Band]) -> bool:
    """True when the demud may lift *note* an octave (module docstring); whether it does depends on the gate."""
    return (note.pitch < MUDDY_FLOOR_MIDI and note.pitch + _OCTAVE <= compass[note.voice][1]
            and not is_full_subject(note.role) and note.role != STAMP_ROLE)


def lifted(note: Placed) -> int:
    """The pitch a lift sounds *note* at."""
    return note.pitch + _OCTAVE
