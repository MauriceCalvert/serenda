"""MusicXML 4.0 backend -- the interchange floor (notation_output.md S5).

score-partwise; keyboard = ONE part, TWO staves, brace on the single part
(never two parts). Consumes the shared (NotatedNote, LayoutTag) stream; it
re-derives no layout. Round-trip invariants are asserted before write.
"""

import dataclasses
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, indent, tostring

from annotation.model import Annotation
from common.constants import NOTATION_POLICY_GRAND_STAFF, NOTATION_POLICY_SINGLE_STAFF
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
from output.staff_clef import marked_clef
from output.mx_support import duration_to_divisions, sub
from output.musicxml_file import write_document
from output.score_types import NotatedNote, ScoreHeader
from output.musicxml_parts import part_list
from output.staff_layout import body_runs, hidden_rest_indices, vacant_bars

_DOCTYPE: str = (
    '<!DOCTYPE score-partwise PUBLIC '
    '"-//Recordare//DTD MusicXML 4.0 Partwise//EN" '
    '"http://www.musicxml.org/dtds/partwise.dtd">'
)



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
    hide_rests: frozenset[int] = frozenset(),
    bar_directions: dict[int, list[tuple[str, int, str, bool]]] | None = None,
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
        annotation_mx.append_directions(
            measure=measure, entries=(bar_directions or {}).get(bar, []), grand_staff=grand_staff)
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
                shared_staves=shared, degree_lyric=extended, hide_rests=hide_rests,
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
        elif bar in header.span_marks:
            barline_element(measure, "light-light")
    return part


def write_musicxml(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    header: ScoreHeader,
    config: LayoutConfig,
    path: Path,
    homes: dict[int, int],
    extended: bool = False,
    annotation: Annotation | None = None,
) -> None:
    """Serialise the shared stream to a MusicXML 4.0 file at *path*: a
    compressed ``.mxl`` container when *path* ends ``.mxl``, else a plain
    ``.musicxml`` / ``.xml`` document (see output.musicxml_file.write_document).

    ``annotation`` (opt-in, off by default) overlays the analysis for AUDITIONING: the tonal
    journey and boundary marks above the treble, the harmonic grid's per-bar roman numerals below
    the bass, each as a ``<direction>`` (never a ``<lyric>``, whose import the operator retired
    2026-07-09) -- a MuseScore import stays clean while carrying the analysis. None keeps the clean
    urtext. ``extended`` opts the analytical scale-degree lyric line in -- the score's own degree
    channel, not annotation. *homes* is each voice's A1 home staff, as the resolver returns it (S1.0 C23):
    an annotated span sits on its voice's home."""
    assert len(notes) == len(tags) and notes, "empty or mismatched stream"
    assert path.parent.exists(), f"output directory {path.parent} does not exist"
    geometry = BarGeometry(
        metre=header.metre, total_bars=header.total_bars,
        anacrusis=header.anacrusis,
    )
    voices: list[int] = sorted(header.scoring.assignments)
    assert all(v in homes for v in voices), (
        f"voices {[v for v in voices if v not in homes]} have no home staff in {homes}: the resolver homes every "
        f"voice of the stream (staff_assign), and every scored voice is in it (rest_fill)")
    # The analysis overlay (None unless annotated): all directions go on ONE part (the keyboard
    # part, or the first of a consort) so a joined analysis reads in one place; a grand staff
    # selects treble/bass by <staff>.
    bar_directions = annotation_mx.bar_directions(annotation=annotation, geometry=geometry, homes=homes)
    root: Element = Element("score-partwise", {"version": "4.0"})
    front_matter(root, header)
    if config.policy == NOTATION_POLICY_SINGLE_STAFF:
        # One unbraced part, every voice on staff 1 (a solo melodic instrument).
        # grand_staff=False => staves=1, no <staff> element, both voices looped
        # with a <backup> between them; the part's ONE clef is the one the layout read off its
        # register (staff_assign), treble for a violin part and bass for a cello line.
        root.append(part_list(header, [("P1", "", None)]))
        root.append(_build_part(
            part_id="P1", voices=voices, notes=notes, tags=tags, header=header,
            geometry=geometry, grand_staff=False, clefs={1: marked_clef(tuple(t.clef_here for t in tags))},
            opener_indices=set(), extended=extended, vacancies=None,
            hide_rests=hidden_rest_indices(notes, [t.staff_index for t in tags]),
            bar_directions=bar_directions,
        ))
    else:
        clefs, openers = initial_clefs(notes, tags, voices, config.policy == NOTATION_POLICY_GRAND_STAFF)
        if config.policy == NOTATION_POLICY_GRAND_STAFF:
            root.append(part_list(header, [("P1", "", "keyboard")]))
            root.append(_build_part(
                part_id="P1", voices=voices, notes=notes, tags=tags, header=header,
                geometry=geometry, grand_staff=True, clefs=clefs,
                opener_indices=openers, extended=extended,
                vacancies=vacant_bars(notes, tags, geometry),
                bar_directions=bar_directions,
            ))
        else:
            names: dict[int, str] = {
                v: inst.name for v, inst in header.scoring.assignments.items()
            }
            # A run of voices on ONE body (a keyboard's two hands among a consort) braces
            # together; a voice riding its own instrument does not (#0401).
            part_body: dict[int, str | None] = {
                v: body for body, run in body_runs(header.scoring, voices) for v in run}
            root.append(part_list(
                header, [(f"P{v + 1}", names[v], part_body[v]) for v in voices],
            ))
            # A consort: all directions on the FIRST part (analysis reads in one place, no dupes).
            for pos, v in enumerate(voices):
                root.append(_build_part(
                    part_id=f"P{v + 1}", voices=[v], notes=notes, tags=tags,
                    header=header, geometry=geometry, grand_staff=False,
                    clefs={1: clefs[v]}, opener_indices=openers, extended=extended,
                    bar_directions=bar_directions if pos == 0 else None,
                ))
    indent(root)
    document: str = (
        f'<?xml version="1.0" encoding="UTF-8"?>\n{_DOCTYPE}\n'
        f'{tostring(root, encoding="unicode")}\n'
    )
    write_document(path, document)
