"""MusicXML page front matter (operator ruling 2026-07-03).

Title / composer credit / instrument line as positioned, typed <credit>
elements over explicit A4 page geometry -- MuseScore stacks coordinate-less
credits on top of one another at the origin, so the positions are absolute.
`identification` carries the same credit as metadata.
"""

from xml.etree.ElementTree import Element, SubElement

from common.constants import NOTATION_TEXT_FONT
from output.layout_types import LayoutTag
from output.mx_support import sub
from output.score_types import NotatedNote, ScoreHeader


# A4 page geometry in tenths at the conventional 40-tenths scaling --
# needed so the page-1 credits can carry ABSOLUTE positions (MuseScore
# stacks coordinate-less credits on top of one another at the origin).
_SCALING_MM: str = "7.05556"
_PAGE_H: float = 1683.78
_PAGE_W: float = 1190.55
_MARGIN: float = 85.04


def _defaults(root: Element) -> None:
    defaults: Element = SubElement(root, "defaults")
    scaling: Element = SubElement(defaults, "scaling")
    sub(scaling, "millimeters", _SCALING_MM)
    sub(scaling, "tenths", "40")
    layout: Element = SubElement(defaults, "page-layout")
    sub(layout, "page-height", f"{_PAGE_H:.2f}")
    sub(layout, "page-width", f"{_PAGE_W:.2f}")
    margins: Element = SubElement(layout, "page-margins", {"type": "both"})
    for side in ("left", "right", "top", "bottom"):
        sub(margins, f"{side}-margin", f"{_MARGIN:.2f}")
    # The page text face at NORMAL weight (operator ruling 2026-07-03).
    SubElement(defaults, "word-font", {"font-family": NOTATION_TEXT_FONT})


def front_matter(root: Element, header: ScoreHeader) -> None:
    """Title / composer credit / instrument line (operator ruling
    2026-07-03): identification carries the metadata; positioned, typed
    <credit> elements carry the page-1 text -- title centred, instrument
    line under it, the credit right-aligned below the title."""
    work: Element = SubElement(root, "work")
    title: str = f"{header.genre.title()} in {header.home_key}"
    sub(work, "work-title", title)
    ident: Element = SubElement(root, "identification")
    sub(ident, "creator", header.composer, type="composer")
    _defaults(root)
    top: float = _PAGE_H - _MARGIN
    centre: float = _PAGE_W / 2
    right: float = _PAGE_W - _MARGIN
    for credit_type, words, x, y, justify, size in (
        ("title", title, centre, top, "center", "24"),
        ("subtitle", header.instrument_label(), centre, top - 60, "center", "14"),
        ("composer", header.composer, right, top - 60, "right", "12"),
    ):
        credit: Element = SubElement(root, "credit", {"page": "1"})
        sub(credit, "credit-type", credit_type)
        sub(
            credit, "credit-words", words,
            **{
                "default-x": f"{x:.2f}", "default-y": f"{y:.2f}",
                "justify": justify, "valign": "top", "font-size": size,
                "font-family": NOTATION_TEXT_FONT, "font-weight": "normal",
            },
        )


def initial_clefs(
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    voices: list[int], grand_staff: bool,
) -> tuple[dict[int, str], set[int]]:
    """(staff -> opening clef, note indices whose clef_here IS the opener)."""
    if grand_staff:
        return {1: "treble", 2: "bass"}, set()
    consumed: set[int] = set()
    clefs: dict[int, str] = {}
    for voice in voices:
        first: int | None = next(
            (i for i, n in enumerate(notes) if n.voice == voice and not n.is_rest),
            None,
        )
        clefs[voice] = "treble"
        if first is not None and tags[first].clef_here is not None:
            clefs[voice] = tags[first].clef_here
            consumed.add(first)
    return clefs, consumed
