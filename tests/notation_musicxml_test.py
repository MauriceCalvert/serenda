"""MusicXML round-trip invariant fixtures (notation_output.md S5.13, S11.6)."""

import glob
import shutil
import subprocess
from fractions import Fraction
from xml.etree.ElementTree import Element, fromstring

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_instrument, a_note, a_scoring, a_slot
from tests.formed_scoring import formed
from output.musicxml_writer import write_musicxml
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _grid():
    return a_grid(slots=(a_slot(start=_f(0), end=_f(64)),))


def _emit(tmp_path, notes, *, total_bars=2, metre=(4, 4), scoring=None,
          tempo_term=None, extended=False, anacrusis=_f(0)):
    scoring = scoring if scoring is not None else formed(a_scoring(), formation="keyboard_2")
    brief = a_brief(metre=metre)
    if tempo_term is not None:
        import dataclasses
        brief = dataclasses.replace(brief, tempo_term=tempo_term)
    stream, header = build_score_source(
        notes=notes, grid=_grid(), brief=brief, scoring=scoring,
        total_bars=total_bars, tempo_bpm=96, anacrusis=anacrusis,
    )
    config = config_for(scoring)
    layout = resolve_layout(notes=stream, header=header, config=config, planned_homes=None)
    tags = layout.tags
    path = tmp_path / "piece.musicxml"
    write_musicxml(notes=stream, tags=tags, header=header, config=config,
                   path=path, extended=extended, homes=layout.homes)
    text = path.read_text(encoding="utf-8")
    return text, fromstring(text[text.index("<score-partwise"):])


def _bar_of_16ths():
    return [
        a_note(pitch=[72, 74, 76, 77, 79, 77, 76, 74][k % 8],
               onset=_f(k, 16), duration=_f(1, 16), voice=0,
               degree=[1, 2, 3, 4, 5, 4, 3, 2][k % 8])
        for k in range(16)
    ] + [
        a_note(pitch=p, onset=_f(k, 4), duration=_f(1, 4), voice=1, degree=d)
        for k, (p, d) in enumerate(zip([48, 52, 55, 52], [1, 3, 5, 3]))
    ]


class CheckDocumentStructure:
    def check_partwise_doctype_and_version(self, tmp_path) -> None:
        text, root = _emit(tmp_path, _bar_of_16ths())
        assert "DTD MusicXML 4.0 Partwise" in text
        assert root.tag == "score-partwise" and root.get("version") == "4.0"

    def check_keyboard_is_one_part_two_staves_braced(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        assert len(root.findall("part")) == 1, "keyboard is ONE part, never two"
        staves = root.find("part/measure/attributes/staves")
        assert staves is not None and staves.text == "2"
        group = root.find("part-list/part-group[@type='start']")
        assert group is not None
        assert group.find("group-symbol").text == "brace"
        name = root.find("part-list/score-part/part-name")
        assert name.get("print-object") == "no", "no printed 'Piano' bracket"

    def check_consort_is_one_part_per_voice_unbraced(self, tmp_path) -> None:
        consort = a_scoring(assignments={
            0: a_instrument(name="rec_s", body="rec_s"),
            1: a_instrument(name="rec_a", body="rec_a", sounding_low=29,
                            sounding_high=65),
        })
        _, root = _emit(tmp_path, _bar_of_16ths(), scoring=consort)
        assert len(root.findall("part")) == 2
        assert root.find("part-list/part-group") is None
        assert root.find("part/measure/attributes/staves") is None

    def check_attributes_order_and_common_symbol(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        attrs = root.find("part/measure/attributes")
        order = [child.tag for child in attrs]
        assert order == ["divisions", "key", "time", "staves", "clef", "clef"]
        assert attrs.find("time").get("symbol") == "common"
        assert attrs.find("divisions").text == "96"
