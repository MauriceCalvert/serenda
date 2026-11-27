"""The canonical starting register of a swept subject."""
from collections.abc import Sequence

from common.note_event import NoteEvent
from counterpoint.subject_search_meterless import UNMETERED_GESTURE
from theory.harmony_scale import degrees_to_midi_with_octave, parse_key
from theory.metre import build_onset_list
from midi.subject_demo_seat import LEAD_CHANNEL, V_LEAD
from common.domain import Subject

__all__ = ["UNMETERED_GESTURE", "subject_octave", "subject_solo_events"]

_ASCENDING_MAJOR: int = 4
_ASCENDING_MINOR: int = 3


def subject_octave(key: str, levels: Sequence[int]) -> int:
    """Seat from the first motion, using the tonic's octave as the reference."""
    base = _ASCENDING_MINOR if parse_key(key)[1] == "minor" else _ASCENDING_MAJOR
    first_motion = next((level for level in levels if level != levels[0]), 0)
    return base + int(first_motion < 0)


def subject_solo_events(subject: Subject) -> list[NoteEvent]:
    values = list(subject.durations)
    levels = list(subject.pitch_levels)
    pitches = degrees_to_midi_with_octave(
        degrees=list(subject.degrees), pitch_levels=levels, home_key=subject.home_key,
        opening_degree=subject.degrees[0], opening_octave=subject_octave(subject.home_key, levels),
        alterations=list(subject.alteration) if subject.alteration is not None else None)
    return [NoteEvent(onset=onset, duration=duration, pitch=pitch, channel=LEAD_CHANNEL, velocity=V_LEAD)
            for onset, duration, pitch in zip(build_onset_list(values), values, pitches, strict=True)]
