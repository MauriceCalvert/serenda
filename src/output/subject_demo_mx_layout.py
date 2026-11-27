# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Lay the subject demonstration (midi.subject_demo) onto numbered bars for the MusicXML score.

One section after another on consecutive bars, each section padded to whole bars. A channel
is one MusicXML voice (its line is monophonic); its staff is the clef the section seated it
to. Every sound is split at the barline and the beat (output.subject_demo_spell.split_note),
every silence rest-filled, and the spoken name of a line (the timeline's roles) is keyed to
the onset of the note it sits under.
"""
import math
from dataclasses import dataclass
from fractions import Fraction

from common.note_event import NoteEvent
from midi.subject_demo_seat import GAP_BARS
from midi.subject_demo_timeline import DemoTimeline
from output.bar_geometry import BarGeometry
from output.rest_fill import fill_rests
from output.score_types import NotatedNote
from output.subject_demo_spell import label_parts, mode_of, split_note
from theory.metre import bar_length


# L022-exempt: a read-only bundle handed from the layout to the XML writer.
@dataclass(frozen=True)
class DemoLayout:
    notes: tuple[NotatedNote, ...]                   # sounds and rests; voice = channel
    lyrics: dict[tuple[int, Fraction], str]          # (channel, onset) -> name under the note
    active: tuple[dict[int, int], ...]               # per section: channel -> staff (1 top, 2 bottom)
    section_of_bar: tuple[int, ...]                  # section index of bar n, at position n-1
    headings: dict[int, tuple[str, str]]             # first bar of a section -> (headline, subtitle)
    geometry: BarGeometry


def _channels(tl: DemoTimeline, start: Fraction, end: Fraction) -> dict[int, list[NoteEvent]]:
    by: dict[int, list[NoteEvent]] = {}
    for ev in sorted(tl.events, key=lambda e: e.onset):
        if start <= ev.onset < end:
            by.setdefault(ev.channel, []).append(ev)
    return by


@dataclass(frozen=True)
class PlacedSection:
    """One section with absolute onsets on the score's bar grid."""
    first_bar: int
    bars: int
    lines: dict[int, list[NoteEvent]]


def place_sections(tl: DemoTimeline) -> list[PlacedSection]:
    """Pack the demo onto successive whole bars for the score and its MIDI."""
    bar: Fraction = bar_length(metre=tl.metre)
    starts = [start for start, _ in tl.markers]
    ends = [end - bar * GAP_BARS for end in starts[1:] + [tl.pos]]
    first_bar = 1
    sections: list[PlacedSection] = []
    for start, end in zip(starts, ends, strict=True):
        by = _channels(tl, start, end)
        length = max(e.onset + e.duration for events in by.values() for e in events) - start
        base = (first_bar - 1) * bar
        lines = {chan: [e._replace(onset=base + e.onset - start) for e in events]
                 for chan, events in by.items()}
        count = max(1, math.ceil(length / bar))
        sections.append(PlacedSection(first_bar=first_bar, bars=count, lines=lines))
        first_bar += count
    return sections


def build_layout(tl: DemoTimeline) -> DemoLayout:
    """The demonstration as notated bars (see the module docstring)."""
    sounds: list[tuple[Fraction, Fraction, int, int]] = []
    lyrics: dict[tuple[int, Fraction], str] = {}
    active: list[dict[int, int]] = []
    section_of_bar: list[int] = []
    headings: dict[int, tuple[str, str]] = {}
    for i, section in enumerate(place_sections(tl)):
        headings[section.first_bar] = label_parts(tl.markers[i][1])
        for chan, evs in section.lines.items():
            names: dict[int, str] = dict(tl.section_roles[i].get(chan, []))
            for k, ev in enumerate(evs):
                sounds.append((ev.onset, ev.duration, ev.pitch, chan))
                if k in names:
                    lyrics[(chan, ev.onset)] = names[k]
        active.append({c: 1 if tl.section_clef[i][c] == "treble" else 2 for c in section.lines})
        section_of_bar += [i] * section.bars
    geometry = BarGeometry(metre=tl.metre, total_bars=len(section_of_bar), anacrusis=Fraction(0))
    mode: str = mode_of(tl.home_key)
    notated: list[NotatedNote] = []
    for onset, dur, midi, chan in sounds:
        notated += split_note(onset, dur, midi, chan, geometry, mode)
    notated += fill_rests(notes=tuple(notated), voices=tuple(sorted({s[3] for s in sounds})),
                          geometry=geometry)
    return DemoLayout(notes=tuple(notated), lyrics=lyrics, active=tuple(active),
                      section_of_bar=tuple(section_of_bar), headings=headings, geometry=geometry)
