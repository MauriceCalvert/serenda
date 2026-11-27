"""Engrave a subject DEMONSTRATION (midi.subject_demo.build_demo) to an annotated MusicXML score.

The interchange counterpart of the PDF score (output.subject_demo_pdf) and the MIDI demo: one
grand-staff part, one labelled section per capability (the subject alone, the countersubject,
the upright pair, each certified exchange, the direct and mirror strettos, the inverted
subject), the name of every line -- Subject, Countersubject, Subject (leader) -- sung as a
lyric under its first note, and the subject's description set as a paragraph at the head of the
score (output.subject_demo_prose). Opens in MuseScore, Dorico, Finale, Sibelius.
"""
from pathlib import Path
from typing import Sequence
from xml.etree.ElementTree import Element, SubElement, indent, tostring

from common.domain import GeneratedSubjectPair, ResolvedBrief
from midi.subject_demo import DemoTimeline, build_demo
from output.mx_support import sub
from output.musicxml_file import write_document
from output.subject_demo_mx_front import first_measure_head, front_matter, part_list
from output.subject_demo_mx_layout import DemoLayout, build_layout
from output.subject_demo_mx_measure import fill_measure
from output.subject_demo_prose import describe_subject
from output.subject_demo_spell import mode_of

_DOCTYPE: str = (
    '<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" '
    '"http://www.musicxml.org/dtds/partwise.dtd">')
_SUBTITLE: str = "Subject - countersubject - double counterpoint - stretto"


def _heading(measure: Element, head: str, sub_text: str) -> None:
    """The section's headline, bold above the top staff (one line: 'Direct stretto - ...')."""
    direction: Element = SubElement(measure, "direction", {"placement": "above"})
    words: Element = sub(SubElement(direction, "direction-type"), "words",
                         f"{head} -- {sub_text}" if sub_text else head)
    words.set("font-weight", "bold")
    sub(direction, "staff", "1")


def _measures(part: Element, tl: DemoTimeline, layout: DemoLayout) -> None:
    total: int = layout.geometry.total_bars
    ends: set[int] = {b for b in range(1, total) if layout.section_of_bar[b - 1]
                      != layout.section_of_bar[b]}
    for bar in range(1, total + 1):
        measure: Element = SubElement(part, "measure", {"number": str(bar)})
        if bar == 1:
            first_measure_head(measure, mode=mode_of(tl.home_key), metre=tl.metre)
        if bar in layout.headings and bar > 1:
            SubElement(measure, "print", {"new-system": "yes"})
        if bar in layout.headings:
            _heading(measure, *layout.headings[bar])
        fill_measure(measure, layout, bar)
        if bar in ends or bar == total:
            style: Element = sub(SubElement(measure, "barline", {"location": "right"}),
                                 "bar-style", "light-heavy" if bar == total else "light-light")
            assert style.text, "barline without a style"


def build_demo_musicxml(
    tl: DemoTimeline, *, title: str, paragraphs: list[str],
) -> str:
    """The MusicXML document for the demonstration timeline *tl*."""
    root: Element = Element("score-partwise", {"version": "4.0"})
    front_matter(root, title=title, subtitle=_SUBTITLE, paragraphs=paragraphs)
    part_list(root)
    _measures(SubElement(root, "part", {"id": "P1"}), tl, build_layout(tl))
    indent(root)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n{_DOCTYPE}\n'
            f'{tostring(root, encoding="unicode")}\n')


def write_demo_musicxml(
    *, pair: GeneratedSubjectPair, brief: ResolvedBrief, path: Path, stem: str,
    harmony: Sequence[str] = (), faults: Sequence[str] | None = None,
) -> Path:
    """Write the annotated demonstration score to *path* (.musicxml, or .mxl compressed)."""
    paragraphs: list[str] = describe_subject(
        pair, bars=brief.subject_length_bars, harmony=harmony, faults=faults)
    document: str = build_demo_musicxml(build_demo(pair, brief), title=stem, paragraphs=paragraphs)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_document(path, document)
    return path
