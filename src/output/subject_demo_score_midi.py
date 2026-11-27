"""The annotated subject score's musical timeline as a MIDI file."""
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief
from midi.subject_demo import build_demo
from midi.subject_demo_timeline import DemoTimeline
from midi.subject_writer_midi import write_event_midi
from output.subject_demo_mx_layout import place_sections
from theory.metre import bar_length


def write_score_demo_midi(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief, path: Path, tempo: int,
) -> None:
    write_timeline_midi(build_demo(pair, brief), path=path, tempo=tempo)


def write_timeline_midi(timeline: DemoTimeline, *, path: Path, tempo: int,
                        selected: tuple[int, ...] | None = None) -> None:
    sections = place_sections(timeline)
    bar = bar_length(metre=timeline.metre)
    duration = 0 * bar
    events = []
    markers = []
    for i, (section, (_, label)) in enumerate(zip(sections, timeline.markers, strict=True)):
        if selected is not None and i not in selected:
            continue
        offset = duration - (section.first_bar - 1) * bar
        events.extend(event._replace(onset=event.onset + offset)
                      for line in section.lines.values() for event in line)
        markers.append((duration, label))
        duration += section.bars * bar
    write_event_midi(events=events, home_key=timeline.home_key, metre=timeline.metre,
                     path=path, tempo_bpm=tempo, end_at=duration, markers=tuple(markers))
