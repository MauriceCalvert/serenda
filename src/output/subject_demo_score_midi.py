"""The annotated subject score's musical timeline as a MIDI file."""
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief
from midi.subject_demo import build_demo
from midi.subject_writer_midi import write_event_midi
from output.subject_demo_mx_layout import place_sections
from theory.metre import bar_length


def write_score_demo_midi(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief, path: Path, tempo: int,
) -> None:
    timeline = build_demo(pair, brief)
    sections = place_sections(timeline)
    events = [event for section in sections for line in section.lines.values() for event in line]
    duration = sum(section.bars for section in sections) * bar_length(metre=timeline.metre)
    write_event_midi(events=events, home_key=timeline.home_key, metre=timeline.metre,
                     path=path, tempo_bpm=tempo, end_at=duration)
