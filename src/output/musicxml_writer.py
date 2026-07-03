"""MusicXML 4.0 backend -- the interchange floor (notation_output.md S5).

score-partwise; keyboard = ONE part, TWO staves, brace on the single part
(never two parts). Consumes the shared (NotatedNote, LayoutTag) stream; it
re-derives no layout. Round-trip invariants are asserted before write.
"""

import dataclasses
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, indent, tostring

from output.bar_geometry import BarGeometry
from output.layout_types import LayoutConfig, LayoutTag
from output.mx_measure import (
    attributes_element,
    backup,
    barline_element,
    tempo_direction,
    voice_run,
)
from output.mx_support import duration_to_divisions, sub
from output.score_types import NotatedNote, ScoreHeader

_DOCTYPE: str = (
    '<!DOCTYPE score-partwise PUBLIC '
    '"-//Recordare//DTD MusicXML 4.0 Partwise//EN" '
    '"http://www.musicxml.org/dtds/partwise.dtd">'
)


def _part_list(header: ScoreHeader, parts: list[tuple[str, str, bool]]) -> Element:
    """<part-list>: the brace wraps the ONE keyboard part (S5.2)."""
    el: Element = Element("part-list")
    for part_id, name, braced in parts:
        if braced:
            group: Element = SubElement(el, "part-group", {"number": "1", "type": "start"})
            sub(group, "group-symbol", "brace")
            sub(group, "group-barline", "yes")
        part: Element = SubElement(el, "score-part", {"id": part_id})
        sub(part, "part-name", name, **{"print-object": "no"} if braced else {})
        if braced:
            SubElement(el, "part-group", {"number": "1", "type": "stop"})
    return el


def _initial_clefs(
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


def _build_part(
    *, part_id: str, voices: list[int],
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    header: ScoreHeader, geometry: BarGeometry, grand_staff: bool,
    clefs: dict[int, str], opener_indices: set[int], extended: bool,
) -> Element:
    part: Element = Element("part", {"id": part_id})
    region_starts: dict[int, str] = {
        r.start_bar: r.key for r in header.key_regions[1:]
    }
    tags = tuple(
        t if i not in opener_indices
        else dataclasses.replace(t, clef_here=None)
        for i, t in enumerate(tags)
    )
    for bar in range(geometry.first_bar, geometry.total_bars + 1):
        measure: Element = SubElement(
            part, "measure",
            {"number": str(bar)} | ({"implicit": "yes"} if bar == 0 else {}),
        )
        if bar == geometry.first_bar:
            measure.append(attributes_element(
                header=header, key=header.key_at_bar(bar),
                staves=2 if grand_staff else 1, clefs=clefs, divisions=True,
            ))
            direction = tempo_direction(header, grand_staff)
            if direction is not None:
                measure.append(direction)
        elif bar in region_starts:
            measure.append(attributes_element(
                header=header, key=region_starts[bar], staves=1,
                clefs=None, divisions=False,
            ))
        bar_indices: list[int] = [i for i, n in enumerate(notes) if n.bar == bar]
        shared: set[int] = {
            s for s in (1, 2)
            if len({notes[i].voice for i in bar_indices if tags[i].staff_index == s}) > 1
        }
        bar_div: int = duration_to_divisions(geometry.bar_length_of(bar))
        cursor: int = 0
        for k, voice in enumerate(voices):
            if k > 0:
                backup(measure, bar_div, cursor)
            advanced: int = voice_run(
                measure=measure, notes=notes, tags=tags, bar_indices=bar_indices,
                voice=voice, geometry=geometry, bar=bar, grand_staff=grand_staff,
                shared_staves=shared, degree_lyric=extended,
            )
            assert advanced == bar_div, (
                f"measure {bar} voice {voice} advanced {advanced} of {bar_div}"
            )
            cursor = bar_div
        if bar == geometry.total_bars:
            barline_element(measure, "light-heavy")
        elif bar in header.section_marks:
            barline_element(measure, "light-light")
    return part


def write_musicxml(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    header: ScoreHeader,
    config: LayoutConfig,
    path: Path,
    extended: bool = False,
) -> None:
    """Serialise the shared stream to a MusicXML 4.0 file at *path*."""
    assert len(notes) == len(tags) and notes, "empty or mismatched stream"
    assert path.parent.exists(), f"output directory {path.parent} does not exist"
    geometry = BarGeometry(
        metre=header.metre, total_bars=header.total_bars,
        anacrusis=header.anacrusis,
    )
    grand: bool = config.policy == "grand_staff"
    voices: list[int] = sorted(header.scoring.assignments)
    root: Element = Element("score-partwise", {"version": "4.0"})
    work: Element = SubElement(root, "work")
    sub(work, "work-title", f"{header.genre.title()} in {header.home_key}")
    clefs, openers = _initial_clefs(notes, tags, voices, grand)
    if grand:
        root.append(_part_list(header, [("P1", "", True)]))
        root.append(_build_part(
            part_id="P1", voices=voices, notes=notes, tags=tags, header=header,
            geometry=geometry, grand_staff=True, clefs=clefs,
            opener_indices=openers, extended=extended,
        ))
    else:
        names: dict[int, str] = {
            v: inst.name for v, inst in header.scoring.assignments.items()
        }
        root.append(_part_list(
            header, [(f"P{v + 1}", names[v], False) for v in voices],
        ))
        for v in voices:
            root.append(_build_part(
                part_id=f"P{v + 1}", voices=[v], notes=notes, tags=tags,
                header=header, geometry=geometry, grand_staff=False,
                clefs={1: clefs[v]}, opener_indices=openers, extended=extended,
            ))
    indent(root)
    body: str = tostring(root, encoding="unicode")
    path.write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n{_DOCTYPE}\n{body}\n',
        encoding="utf-8",
    )
