"""Front matter of the subject-demonstration MusicXML: title, description paragraphs, parts.

The description rides in the SUBTITLE credit, wrapped to the page, one line per wrapped line
and a blank line between paragraphs: MuseScore sizes its title frame from the subtitle, so the
first system starts below the whole text (a free credit, or a top-system-distance, left the
text printed over the first system -- measured in MuseScore 3, 2026-11-27).
"""

import textwrap
from xml.etree.ElementTree import Element, SubElement

from output.mx_support import DIVISIONS_PER_QUARTER, clef_element, sub

PAGE_WIDTH: int = 1200           # tenths (A4 portrait at the 7 mm / 40 tenths scaling)
PAGE_HEIGHT: int = 1697
MARGIN: int = 80
WRAP_CHARS: int = 96             # characters per description line at the body size
BODY_SIZE: int = 10


def wrapped(paragraphs: list[str]) -> list[list[str]]:
    return [textwrap.wrap(p, WRAP_CHARS) for p in paragraphs]


def _credit(root: Element, kind: str | None, text: str, *, x: int, y: int, size: int,
            justify: str, weight: str = "normal") -> None:
    credit: Element = SubElement(root, "credit", {"page": "1"})
    if kind:
        sub(credit, "credit-type", kind)
    sub(credit, "credit-words", text, **{
        "default-x": str(x), "default-y": str(y), "justify": justify, "valign": "top",
        "font-size": str(size), "font-weight": weight})


def front_matter(root: Element, *, title: str, subtitle: str, paragraphs: list[str]) -> None:
    """<work>, <identification>, <defaults> and the page credits."""
    sub(sub(root, "work"), "work-title", title)
    sub(sub(sub(root, "identification"), "encoding"), "software", "Serenda subject demonstration")
    defaults: Element = SubElement(root, "defaults")
    scaling: Element = SubElement(defaults, "scaling")
    sub(scaling, "millimeters", "7.0")
    sub(scaling, "tenths", "40")
    page: Element = SubElement(defaults, "page-layout")
    sub(page, "page-height", str(PAGE_HEIGHT))
    sub(page, "page-width", str(PAGE_WIDTH))
    margins: Element = SubElement(page, "page-margins", {"type": "both"})
    for side in ("left", "right", "top", "bottom"):
        sub(margins, f"{side}-margin", str(MARGIN))
    middle: int = PAGE_WIDTH // 2
    _credit(root, "title", title, x=middle, y=PAGE_HEIGHT - 60, size=22, justify="center",
            weight="bold")
    body: str = "\n\n".join("\n".join(lines) for lines in wrapped(paragraphs))
    _credit(root, "subtitle", f"{subtitle}\n\n{body}\n", x=middle, y=PAGE_HEIGHT - 100,
            size=BODY_SIZE, justify="left")


def part_list(root: Element) -> None:
    listing: Element = SubElement(root, "part-list")
    part: Element = SubElement(listing, "score-part", {"id": "P1"})
    sub(part, "part-name", "Harpsichord", **{"print-object": "no"})


def first_measure_head(measure: Element, *, mode: str, metre: tuple[int, int]) -> None:
    """The opening <attributes>: divisions, key, time, two staves and their clefs."""
    attributes: Element = SubElement(measure, "attributes")
    sub(attributes, "divisions", str(DIVISIONS_PER_QUARTER))
    key: Element = SubElement(attributes, "key")
    sub(key, "fifths", "0")
    sub(key, "mode", mode)
    time: Element = SubElement(attributes, "time")
    sub(time, "beats", str(metre[0]))
    sub(time, "beat-type", str(metre[1]))
    sub(attributes, "staves", "2")
    clef_element(attributes, "treble", 1, False)
    clef_element(attributes, "bass", 2, False)
