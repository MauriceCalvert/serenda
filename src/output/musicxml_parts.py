"""The MusicXML ``<part-list>``: which parts the score declares, and how they are braced.

Split from `musicxml_writer` for M008. The grouping rule is #0401's and is shared with the
LilyPond writer through `staff_layout.body_runs`: a run of parts riding ONE physical body is
braced together, a part riding its own is not.
"""
from __future__ import annotations

from xml.etree.ElementTree import Element, SubElement

from output.mx_support import sub
from output.score_types import ScoreHeader

def part_list(header: ScoreHeader, parts: list[tuple[str, str, str | None]]) -> Element:
    """<part-list>: a brace wraps each run of parts riding ONE physical body (S5.2, #0401).

    The third element of each entry is that body, or None for a part that rides its own. A
    keyboard is one part of two staves and braces alone; a consort's distinct instruments brace
    not at all; a keyboard AMONG a consort (`flute_harpsichord`) is two parts, one per hand, and
    the brace must span BOTH of them -- it engraved as three loose parts until this took a run
    rather than a flag."""
    el: Element = Element("part-list")
    # How many parts each body spans, so a run of TWO or more can carry the instrument's name on
    # the group (the individual hands print none). A keyboard is one part and keeps today's
    # unnamed brace.
    spans: dict[str, int] = {}
    # A group is named by its player's INSTRUMENT (the file stem, as engraved), never the formation's
    # body id, which is not a word for the page (nvoice_parts.md S8.1).
    stems: dict[str, str] = {inst.body: inst.stem for inst in header.scoring.assignments.values()}
    for _id, _name, body in parts:
        if body is not None:
            spans[body] = spans.get(body, 0) + 1
    open_body: str | None = None
    for part_id, name, body in parts:
        if body != open_body and open_body is not None:
            SubElement(el, "part-group", {"number": "1", "type": "stop"})
            open_body = None
        if body is not None and open_body is None:
            group: Element = SubElement(el, "part-group", {"number": "1", "type": "start"})
            if spans[body] > 1:
                sub(group, "group-name", stems[body])
            sub(group, "group-symbol", "brace")
            sub(group, "group-barline", "yes")
            open_body = body
        part: Element = SubElement(el, "score-part", {"id": part_id})
        sub(part, "part-name", name, **{"print-object": "no"} if body is not None else {})
    if open_body is not None:
        SubElement(el, "part-group", {"number": "1", "type": "stop"})
    return el
