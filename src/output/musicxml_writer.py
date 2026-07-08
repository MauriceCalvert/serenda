"""MusicXML 4.0 backend -- the interchange floor (notation_output.md S5).

score-partwise; keyboard = ONE part, TWO staves, brace on the single part
(never two parts). Consumes the shared (NotatedNote, LayoutTag) stream; it
re-derives no layout. Round-trip invariants are asserted before write.
"""

import dataclasses
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, indent, tostring

from annotation.model import Annotation
from output import annotation_mx
from output.bar_geometry import BarGeometry
from output.layout_types import LayoutConfig, LayoutTag
from output.mx_measure import (
    attributes_element,
    backup,
    barline_element,
    tempo_direction,
    voice_run,
)
from output.mx_front_matter import front_matter, initial_clefs
from output.mx_support import duration_to_divisions, sub
from output.musicxml_file import write_document
from output.score_types import NotatedNote, ScoreHeader
from output.staff_layout import vacant_bars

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


def _shared_staves(notes, tags, bar_indices: list[int]) -> set[int]:
    """Staves carrying more than one generator voice in this bar."""
    return {
        s for s in (1, 2)
        if len({notes[i].voice for i in bar_indices if tags[i].staff_index == s}) > 1
    }


def _vacant_staff_rest(measure: Element, bar_div: int, staff: int) -> None:
    """A whole-bar rest on a staff both voices have migrated away from
    (S3.9: a blank staff is not engraving) -- cursor backed to the bar start,
    advanced exactly once by the rest."""
    backup(measure, bar_div, bar_div)
    rest_note: Element = SubElement(measure, "note")
    SubElement(rest_note, "rest", {"measure": "yes"})
    sub(rest_note, "duration", str(bar_div))
    sub(rest_note, "voice", "1" if staff == 1 else "3")
    sub(rest_note, "staff", str(staff))


def _measure_head(
    measure: Element, bar: int, geometry: BarGeometry, header: ScoreHeader,
    grand_staff: bool, clefs: dict[int, str], region_starts: dict[int, str],
) -> None:
    """First-measure attributes + tempo, or a mid-piece key change."""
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


def _build_part(
    *, part_id: str, voices: list[int],
    notes: tuple[NotatedNote, ...], tags: tuple[LayoutTag, ...],
    header: ScoreHeader, geometry: BarGeometry, grand_staff: bool,
    clefs: dict[int, str], opener_indices: set[int], extended: bool,
    vacancies: dict[int, set[int]] | None = None,
    lyrics_by_note: dict[int, tuple[tuple[str, str], ...]] | None = None,
    marks_by_bar: dict[int, str] | None = None,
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
        _measure_head(measure, bar, geometry, header, grand_staff, clefs, region_starts)
        if marks_by_bar is not None and bar in marks_by_bar:
            annotation_mx.rehearsal_direction(measure, marks_by_bar[bar], grand_staff)
        bar_indices: list[int] = [i for i, n in enumerate(notes) if n.bar == bar]
        shared: set[int] = _shared_staves(notes, tags, bar_indices)
        bar_div: int = duration_to_divisions(geometry.bar_length_of(bar))
        cursor: int = 0
        for k, voice in enumerate(voices):
            if k > 0:
                backup(measure, bar_div, cursor)
            advanced: int = voice_run(
                measure=measure, notes=notes, tags=tags, bar_indices=bar_indices,
                voice=voice, geometry=geometry, bar=bar, grand_staff=grand_staff,
                shared_staves=shared, degree_lyric=extended,
                lyrics_by_note=lyrics_by_note,
            )
            assert advanced == bar_div, (
                f"measure {bar} voice {voice} advanced {advanced} of {bar_div}"
            )
            cursor = bar_div
        for staff in (1, 2) if vacancies is not None else ():
            if bar in vacancies.get(staff, set()):
                _vacant_staff_rest(measure, bar_div, staff)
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
    annotation: Annotation | None = None,
) -> None:
    """Serialise the shared stream to a MusicXML 4.0 file at *path*: a
    compressed ``.mxl`` container when *path* ends ``.mxl``, else a plain
    ``.musicxml`` / ``.xml`` document (see output.musicxml_file.write_document).

    When *annotation* is given (opt-in, annotation.md S2.1) the plan header,
    the boundary rehearsal marks and the per-voice Thematic/Textural lyric
    lines are written in; when None the score is the clean urtext baseline."""
    assert len(notes) == len(tags) and notes, "empty or mismatched stream"
    assert path.parent.exists(), f"output directory {path.parent} does not exist"
    geometry = BarGeometry(
        metre=header.metre, total_bars=header.total_bars,
        anacrusis=header.anacrusis,
    )
    grand: bool = config.policy == "grand_staff"
    voices: list[int] = sorted(header.scoring.assignments)
    lyrics_by_note, marks = annotation_mx.prepare(annotation, notes)
    root: Element = Element("score-partwise", {"version": "4.0"})
    front_matter(root, header)
    annotation_mx.header_credits(root, annotation)
    clefs, openers = initial_clefs(notes, tags, voices, grand)
    if grand:
        root.append(_part_list(header, [("P1", "", True)]))
        root.append(_build_part(
            part_id="P1", voices=voices, notes=notes, tags=tags, header=header,
            geometry=geometry, grand_staff=True, clefs=clefs,
            opener_indices=openers, extended=extended,
            vacancies=vacant_bars(notes, tags, geometry),
            lyrics_by_note=lyrics_by_note, marks_by_bar=marks,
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
                lyrics_by_note=lyrics_by_note, marks_by_bar=marks,
            ))
    indent(root)
    body: str = tostring(root, encoding="unicode")
    document: str = f'<?xml version="1.0" encoding="UTF-8"?>\n{_DOCTYPE}\n{body}\n'
    write_document(path, document)
