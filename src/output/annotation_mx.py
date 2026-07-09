"""MusicXML annotation sink (annotation.md S2, S4, S5).

The engraved score gets three annotation channels, all optional and OFF by
default (S2.1): the plan header as a stack of left-aligned ``<credit>`` lines
below the title block; the Tonal/Rhetorical boundary marks as
``<direction>``/``<rehearsal>`` above the barline; and the per-voice
Thematic/Textural spans as numbered ``<lyric>`` lines under the owning voice.
Every accidental is upgraded to its glyph here (MusicXML is UTF-8); the IR
stays ASCII (S6). This module consumes the annotation read-only -- it never
re-derives it.
"""

from xml.etree.ElementTree import Element, SubElement

from annotation import vocab
from annotation.model import Annotation, LAYER_TEXTURAL, LAYER_THEMATIC, Span
from annotation.render import header_lines
from common.constants import NOTATION_TEXT_FONT
from output.mx_front_matter import _MARGIN, _PAGE_H, _PAGE_W
from output.mx_support import sub
from output.score_types import NotatedNote

# The lyric line number per span layer (S5): the analytical degree, when
# present, is line 1 (mx_note); the running analysis stacks above it.
_LYRIC_NUMBER: dict[str, str] = {LAYER_THEMATIC: "2", LAYER_TEXTURAL: "3"}

_HEADER_TOP:  float = _PAGE_H - _MARGIN - 120.0   # below the title / composer block
_HEADER_STEP: float = 15.0                        # line leading, tenths
_HEADER_SIZE: str = "8"


def header_credits(root: Element, annotation: Annotation | None) -> None:
    """The plan header as left-aligned credit lines below the title block;
    a no-op when the MusicXML sink is not annotated."""
    if annotation is None:
        return
    left: float = _MARGIN
    for index, line in enumerate(header_lines(annotation.header)):
        credit: Element = SubElement(root, "credit", {"page": "1"})
        sub(credit, "credit-type", "other")
        sub(
            credit, "credit-words", vocab.to_glyphs(line),
            **{
                "default-x": f"{left:.2f}",
                "default-y": f"{_HEADER_TOP - index * _HEADER_STEP:.2f}",
                "justify": "left", "valign": "top", "font-size": _HEADER_SIZE,
                "font-family": NOTATION_TEXT_FONT, "xml:space": "preserve",
            },
        )


def rehearsal_direction(measure: Element, text: str, grand_staff: bool) -> None:
    """One rehearsal mark above the barline carrying the bar's joined marks."""
    direction: Element = SubElement(measure, "direction", {"placement": "above"})
    dtype: Element = SubElement(direction, "direction-type")
    sub(dtype, "rehearsal", text, **{"font-weight": "normal"})
    if grand_staff:
        sub(direction, "staff", "1")


def prepare(
    annotation: Annotation | None, notes: tuple[NotatedNote, ...],
) -> tuple[dict[int, tuple[tuple[str, str], ...]] | None, dict[int, str] | None]:
    """The per-note lyric lines and the per-bar rehearsal marks the writer
    threads through the measures -- derived once from the annotation; (None,
    None) when the MusicXML sink is not annotated."""
    if annotation is None:
        return None, None
    from annotation.render import marks_by_bar
    lyrics: dict[int, tuple[tuple[str, str], ...]] = {
        index: tuple(lines) for index, lines in lyric_anchors(annotation, notes).items()
    }
    return lyrics, marks_by_bar(annotation)


def lyric_anchors(
    annotation: Annotation, notes: tuple[NotatedNote, ...],
) -> dict[int, list[tuple[str, str]]]:
    """Map a note index -> the (lyric number, glyph text) lines that anchor to
    it (S7): each span hangs on the first fresh attack of its voice within its
    bar range (a rest or a tie continuation carries no syllable)."""
    anchors: dict[int, list[tuple[str, str]]] = {}
    for span in annotation.spans:
        index: int | None = _anchor_index(span, notes)
        if index is None:
            continue
        number: str = _LYRIC_NUMBER[span.layer]
        lines: list[tuple[str, str]] = anchors.setdefault(index, [])
        if any(existing_number == number for existing_number, _text in lines):
            continue                                   # one syllable per line per note
        lines.append((number, vocab.to_glyphs(span.text)))
    return anchors


def _anchor_index(span: Span, notes: tuple[NotatedNote, ...]) -> int | None:
    for index, note in enumerate(notes):
        if (
            note.voice == span.voice and not note.is_rest and not note.tie_stop
            and span.start_bar <= note.bar <= span.end_bar
        ):
            return index
    return None
