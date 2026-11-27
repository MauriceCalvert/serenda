"""One MusicXML measure of the subject demonstration (output.subject_demo_mx_layout).

Each active channel is a voice on its staff (staff 1 voices 1-4, staff 2 voices 5-8); a staff
with no voice in the section carries one whole-bar rest. Every stream spans the full bar, and
a <backup> returns the cursor to the barline between streams.
"""
from xml.etree.ElementTree import Element, SubElement

from output.mx_support import duration_to_divisions, sub
from output.rhythm_split import symbol_for
from output.score_types import NotatedNote
from output.subject_demo_mx_layout import DemoLayout

_SECOND_STAFF_VOICE: int = 5


def voice_id(staff: int, channel: int) -> int:
    return channel + (1 if staff == 1 else _SECOND_STAFF_VOICE)


def _note(measure: Element, n: NotatedNote, *, staff: int, lyric: str | None) -> None:
    el: Element = SubElement(measure, "note")
    if n.is_rest:
        SubElement(el, "rest")
    else:
        pitch: Element = SubElement(el, "pitch")
        sub(pitch, "step", n.letter)
        if n.alter:
            sub(pitch, "alter", str(n.alter))
        sub(pitch, "octave", str(n.octave))
    sub(el, "duration", str(duration_to_divisions(n.duration)))
    for flag, kind in ((n.tie_stop, "stop"), (n.tie_start, "start")):
        if flag:
            SubElement(el, "tie", {"type": kind})
    sub(el, "voice", str(voice_id(staff, n.voice)))
    name, dots = symbol_for(n.duration)
    sub(el, "type", name)
    for _ in range(dots):
        SubElement(el, "dot")
    sub(el, "staff", str(staff))
    notations: Element = SubElement(el, "notations")
    for flag, kind in ((n.tie_stop, "stop"), (n.tie_start, "start")):
        if flag:
            SubElement(notations, "tied", {"type": kind})
    if not len(notations):
        el.remove(notations)
    if lyric:
        text: Element = SubElement(el, "lyric", {"number": "1"})
        sub(text, "syllabic", "single")
        sub(text, "text", lyric)


def _whole_rest(measure: Element, staff: int, divisions: int) -> None:
    el: Element = SubElement(measure, "note")
    SubElement(el, "rest", {"measure": "yes"})
    sub(el, "duration", str(divisions))
    sub(el, "voice", str(voice_id(staff, 0)))
    sub(el, "staff", str(staff))


def fill_measure(measure: Element, layout: DemoLayout, bar: int) -> None:
    """The notes, rests and lyrics of *bar*, both staves, appended to *measure*."""
    divisions: int = duration_to_divisions(layout.geometry.bar_length_of(bar))
    active: dict[int, int] = layout.active[layout.section_of_bar[bar - 1]]
    streams: int = 0
    for staff in (1, 2):
        channels: list[int] = sorted(c for c, s in active.items() if s == staff)
        for chan in channels or [None]:
            if streams:
                back: Element = SubElement(measure, "backup")
                sub(back, "duration", str(divisions))
            streams += 1
            if chan is None:
                _whole_rest(measure, staff, divisions)
                continue
            for n in sorted((x for x in layout.notes if x.voice == chan and x.bar == bar),
                            key=lambda x: x.onset):
                _note(measure, n, staff=staff,
                      lyric=None if n.tie_stop else layout.lyrics.get((chan, n.onset)))
