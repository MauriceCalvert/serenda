"""The BARE-SUBJECT sheet: a subject alone, as the demo sounds it (subject_quality_first.md P1, Bob's reads).

Bob's calibration and gate reads judge a library subject with nothing beside it -- would he develop it, where
does it go, what fault, if any. `subject_alone_rows` gives exactly the demo's first section, "the subject
alone" of `midi.subject_demo.build_demo`: the same realisation, seating and spelling, taken from the one layout
source rather than re-realised here (A007), so a sheet and a committed demo never disagree about a note. Its
rows are the section's note events on the lead channel from onset 0 -- one track -- which the `.note` writer
(`exordium.exordium_writer.NOTE_WRITER`, `write_note`'s column layout) serialises; `tools/bob_subject_sheet.py`
writes them under unguessable tokens.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.note_event import NoteEvent
from midi.subject_demo import build_demo
from midi.subject_demo_seat import LEAD_CHANNEL

# build_demo's first section, which every layout (the 2-voice tour and the triple probe) opens with.
_SUBJECT_ALONE: str = "1. Subject"


def subject_alone_rows(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> list[NoteEvent]:
    """The note events of the demo's "subject alone" section, from onset 0, in the demo's onset order."""
    timeline = build_demo(pair=pair, brief=brief)
    assert len(timeline.markers) > 1 and timeline.markers[0] == (Fraction(0), _SUBJECT_ALONE), (
        f"build_demo no longer opens with {_SUBJECT_ALONE!r} followed by another section (markers "
        f"{timeline.markers[:2]}): re-read midi.subject_demo's layout before cutting a bare-subject sheet")
    section_end: Fraction = timeline.markers[1][0]
    rows: list[NoteEvent] = [event for event in timeline.events if event.onset < section_end]
    assert rows and all(event.channel == LEAD_CHANNEL for event in rows), (
        f"the demo's subject-alone section must hold the subject alone on the lead channel {LEAD_CHANNEL}, got "
        f"channels {sorted({event.channel for event in rows})}")
    return rows
