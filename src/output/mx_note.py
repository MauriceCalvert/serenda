"""One MusicXML <note> element (notation_output.md S5.4, S5.5, S5.7).

The child order is schema-significant and fixed: chord? -> pitch|rest ->
duration -> tie* -> voice -> type -> dot* -> accidental? -> stem -> staff ->
beam* -> notations? -> lyric*. `<pitch>` is the SOUNDING spelling (step /
alter / octave fix the staff line); `<accidental>` is the printed GLYPH only
and never contradicts `<alter>` (asserted); the composed ornament sign
becomes `<ornaments>` inside `<notations>`.
"""

from xml.etree.ElementTree import Element, SubElement

from common.constants import NOTE_LETTERS
from output.accidental_state import GLYPH
from output.layout_types import LayoutTag
from output.mx_support import duration_to_divisions, sub
from output.rhythm_split import symbol_for
from output.score_types import NotatedNote


def _pitch_or_rest(
    el: Element, note: NotatedNote, whole_bar_rest: bool,
    rest_display_step: int | None,
) -> None:
    if note.is_rest:
        rest: Element = SubElement(
            el, "rest", {"measure": "yes"} if whole_bar_rest else {},
        )
        if not whole_bar_rest and rest_display_step is not None:
            sub(rest, "display-step", NOTE_LETTERS[rest_display_step % 7])
            sub(rest, "display-octave", str(rest_display_step // 7))
        return
    pitch: Element = SubElement(el, "pitch")
    sub(pitch, "step", note.letter)
    if note.alter != 0:
        sub(pitch, "alter", str(note.alter))
    sub(pitch, "octave", str(note.octave))


def _glyph(el: Element, note: NotatedNote, tag: LayoutTag) -> None:
    if tag.accidental is None:
        return
    assert note.is_rest is False and tag.accidental == GLYPH[note.alter], (
        f"<accidental> {tag.accidental} contradicts <alter> {note.alter} "
        f"at onset {note.onset}"
    )
    attrs: dict[str, str] = (
        {"cautionary": "yes", "parentheses": "yes"} if tag.courtesy else {}
    )
    sub(el, "accidental", tag.accidental, **attrs)


def _notations(el: Element, note: NotatedNote, tag: LayoutTag) -> None:
    if not (note.tie_start or note.tie_stop or note.ornament is not None):
        return
    notations: Element = SubElement(el, "notations")
    placement: str = "above" if tag.stem == "down" else "below"
    if note.tie_stop:
        SubElement(notations, "tied", {"type": "stop"})
    if note.tie_start:
        SubElement(notations, "tied", {"type": "start", "placement": placement})
    if note.ornament is not None:
        glyph = {"trill": "trill-mark", "turn": "turn", "mordent": "mordent",
                 "upper_mordent": "inverted-mordent", "inverted_turn": "inverted-turn"}.get(note.ornament)
        assert glyph is not None, (
            f"no MusicXML mapping for ornament {note.ornament!r} yet"
        )
        ornaments: Element = SubElement(notations, "ornaments")
        SubElement(ornaments, glyph)


def _lyrics(el: Element, note: NotatedNote, degree_lyric: bool) -> None:
    """The analytical degree as lyric line 1 (the ``extended`` opt-in). Never a
    syllable on a rest (a lyric attaches to a sounding note). The MusicXML sink
    carries no annotation lyric lines: annotations engrave to the LilyPond
    ``.ly`` only, so the ``.mxl`` stays the clean urtext MuseScore imports
    (operator 2026-07-09)."""
    if note.is_rest:
        return
    if degree_lyric:
        lyric: Element = SubElement(el, "lyric", {"number": "1"})
        sub(lyric, "text", str(note.degree))


def build_note(
    *,
    note: NotatedNote,
    tag: LayoutTag,
    grand_staff: bool,
    whole_bar_rest: bool,
    rest_display_step: int | None,
    degree_lyric: bool,
    invisible: bool = False,
) -> Element:
    # ``invisible`` (single_staff tacet rest): the note keeps its full duration
    # so the cursor accounting is unchanged, but prints no glyph -- a solo staff
    # shows no phantom rest for the silent companion voice (S3.9).
    el: Element = Element("note", {"print-object": "no"} if invisible else {})
    if tag.chord_member:
        SubElement(el, "chord")
    _pitch_or_rest(el, note, whole_bar_rest, rest_display_step)
    sub(el, "duration", str(duration_to_divisions(note.duration)))
    if note.tie_stop:
        SubElement(el, "tie", {"type": "stop"})
    if note.tie_start:
        SubElement(el, "tie", {"type": "start"})
    sub(el, "voice", str(tag.voice_number))
    if not whole_bar_rest:
        type_name, dots = symbol_for(note.duration)
        sub(el, "type", type_name)
        for _ in range(dots):
            SubElement(el, "dot")
    _glyph(el, note, tag)
    if not note.is_rest and tag.stem != "none":
        sub(el, "stem", tag.stem)
    if grand_staff:
        sub(el, "staff", str(tag.staff_index))
    for bl in tag.beam_levels:
        role: str = {
            "forward-hook": "forward hook", "backward-hook": "backward hook",
        }.get(bl.role, bl.role)
        sub(el, "beam", role, number=str(bl.level))
    _notations(el, note, tag)
    _lyrics(el, note, degree_lyric)
    return el
