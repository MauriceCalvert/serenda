"""One MusicXML <note> element (notation_output.md S5.4, S5.5, S5.7).

The child order is schema-significant and fixed: chord? -> pitch|rest ->
duration -> tie* -> voice -> type -> dot* -> accidental? -> stem -> staff ->
beam* -> notations? -> lyric*. `<pitch>` is the SOUNDING spelling (step /
alter / octave fix the staff line); `<accidental>` is the printed GLYPH only
and never contradicts `<alter>` (asserted).
"""

from xml.etree.ElementTree import Element, SubElement

from output.accidental_state import GLYPH
from output.layout_types import LayoutTag
from output.mx_support import duration_to_divisions, sub
from output.pitch_letters import LETTERS
from output.rhythm_split import symbol_for
from output.score_types import NotatedNote


def _rest_display(el: Element, display_step: int | None) -> None:
    if display_step is None:
        return
    sub(el, "display-step", LETTERS[display_step % 7])
    sub(el, "display-octave", str(display_step // 7))


def _ties(parent: Element, note: NotatedNote) -> None:
    if note.tie_stop:
        SubElement(parent, "tie", {"type": "stop"})
    if note.tie_start:
        SubElement(parent, "tie", {"type": "start"})


def build_note(
    *,
    note: NotatedNote,
    tag: LayoutTag,
    grand_staff: bool,
    whole_bar_rest: bool,
    rest_display_step: int | None,
    degree_lyric: bool,
) -> Element:
    el: Element = Element("note")
    if tag.chord_member:
        SubElement(el, "chord")
    if note.is_rest:
        rest: Element = SubElement(
            el, "rest", {"measure": "yes"} if whole_bar_rest else {},
        )
        if not whole_bar_rest:
            _rest_display(rest, rest_display_step)
    else:
        pitch: Element = SubElement(el, "pitch")
        sub(pitch, "step", note.letter)
        if note.alter != 0:
            sub(pitch, "alter", str(note.alter))
        sub(pitch, "octave", str(note.octave))
    sub(el, "duration", str(duration_to_divisions(note.duration)))
    _ties(el, note)
    sub(el, "voice", str(tag.voice_number))
    if not whole_bar_rest:
        type_name, dots = symbol_for(note.duration)
        sub(el, "type", type_name)
        for _ in range(dots):
            SubElement(el, "dot")
    if tag.accidental is not None:
        assert note.is_rest is False and tag.accidental == GLYPH[note.alter], (
            f"<accidental> {tag.accidental} contradicts <alter> {note.alter} "
            f"at onset {note.onset}"
        )
        attrs: dict[str, str] = {"cautionary": "yes", "parentheses": "yes"} if tag.courtesy else {}
        sub(el, "accidental", tag.accidental, **attrs)
    if not note.is_rest and tag.stem != "none":
        sub(el, "stem", tag.stem)
    if grand_staff:
        sub(el, "staff", str(tag.staff_index))
    for bl in tag.beam_levels:
        role: str = {"forward-hook": "forward hook", "backward-hook": "backward hook"}.get(bl.role, bl.role)
        sub(el, "beam", role, number=str(bl.level))
    if note.tie_start or note.tie_stop:
        notations: Element = SubElement(el, "notations")
        placement: str = "above" if tag.stem == "down" else "below"
        if note.tie_stop:
            SubElement(notations, "tied", {"type": "stop"})
        if note.tie_start:
            SubElement(notations, "tied", {"type": "start", "placement": placement})
    if degree_lyric and not note.is_rest:
        lyric: Element = SubElement(el, "lyric", {"number": "1"})
        sub(lyric, "text", str(note.degree))
    return el
