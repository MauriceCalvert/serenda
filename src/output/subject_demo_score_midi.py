"""The annotated subject score's musical timeline as a MIDI file."""
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief
from midi.subject_demo import build_demo
from midi.subject_writer_midi import write_event_midi
from output.subject_demo_mx_layout import place_sections
from theory.metre import bar_length


def write_score_demo_midi(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief, path: Path, tempo: int, sections_with: tuple[str, ...] = (),
) -> None:
    timeline = build_demo(pair, brief)
    sections = place_sections(timeline)
    bar = bar_length(metre=timeline.metre)
    events = []
    duration = 0 * bar
    for (_, label), section in zip(timeline.markers, sections, strict=True):
        if sections_with and not label.partition(". ")[2].startswith(sections_with):
            continue
        shift = duration - (section.first_bar - 1) * bar
        events.extend(event._replace(onset=event.onset + shift) for line in section.lines.values() for event in line)
        duration += section.bars * bar
    write_event_midi(events=events, home_key=timeline.home_key, metre=timeline.metre,
                     path=path, tempo_bpm=tempo, end_at=duration)
