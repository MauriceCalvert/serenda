"""MusicXML measure arithmetic and per-note encoding fixtures
(notation_output.md S5.4-5.7, S5.13; split from notation_musicxml_test
for M008)."""

from fractions import Fraction
from xml.etree.ElementTree import Element

from common.testing.dto_builders import a_note
from tests.notation_musicxml_test import _bar_of_16ths, _emit

_f = Fraction


def _assert_full_measure(measure: Element) -> None:
    cursor = 0
    for el in measure:
        if el.tag == "note" and el.find("chord") is None:
            cursor += int(el.find("duration").text)
        elif el.tag == "backup":
            cursor -= int(el.find("duration").text)
    assert cursor == 384



class CheckMeasureArithmetic:
    def check_measure_duration_invariant(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        for measure in root.findall("part/measure"):
            cursor = 0
            reach = 0
            per_voice: dict[str, int] = {}
            for el in measure:
                if el.tag == "note":
                    d = int(el.find("duration").text)
                    if el.find("chord") is None:
                        cursor += d
                        per_voice[el.find("voice").text] = (
                            per_voice.get(el.find("voice").text, 0) + d
                        )
                elif el.tag == "backup":
                    cursor -= int(el.find("duration").text)
                    assert cursor >= 0, "backup past the measure start"
                reach = max(reach, cursor)
            assert reach == 384, f"measure reach {reach} != 384 (4/4 at 96)"
            assert set(per_voice.values()) == {384}

    def check_chord_member_does_not_advance(self, tmp_path) -> None:
        notes = [
            a_note(pitch=60, onset=_f(0), duration=_f(1), voice=1, degree=1),
            a_note(pitch=64, onset=_f(0), duration=_f(1), voice=1, degree=3),
        ]
        _, root = _emit(tmp_path, notes, total_bars=1)
        measure = root.find("part/measure")
        chord_notes = [n for n in measure.findall("note") if n.find("chord") is not None]
        assert len(chord_notes) == 1
        _assert_full_measure(measure)


class CheckNotesAndBeams:
    def check_alter_never_contradicts_accidental(self, tmp_path) -> None:
        notes = [a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4)]
        _, root = _emit(tmp_path, notes, total_bars=1)
        for note in root.iter("note"):
            acc = note.find("accidental")
            if acc is None:
                continue
            alter = note.find("pitch/alter")
            value = int(alter.text) if alter is not None else 0
            expected = {"flat-flat": -2, "flat": -1, "natural": 0,
                        "sharp": 1, "double-sharp": 2}[acc.text]
            assert value == expected

    def check_per_level_beams_with_secondary_breaks(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        first_measure = root.find("part/measure")
        sixteenths = [
            n for n in first_measure.findall("note")
            if n.find("type") is not None and n.find("type").text == "16th"
        ]
        assert len(sixteenths) == 16
        b1 = [n.find("beam[@number='1']").text for n in sixteenths]
        b2 = [n.find("beam[@number='2']").text for n in sixteenths]
        assert b1 == (["begin"] + ["continue"] * 6 + ["end"]) * 2
        assert b2 == ["begin", "continue", "continue", "end"] * 4

    def check_dual_tie_encoding_balanced(self, tmp_path) -> None:
        notes = [a_note(pitch=72, onset=_f(3, 4), duration=_f(1, 2), voice=0, degree=1)]
        _, root = _emit(tmp_path, notes)
        starts = len(root.findall(".//tie[@type='start']"))
        stops = len(root.findall(".//tie[@type='stop']"))
        tied_starts = len(root.findall(".//tied[@type='start']"))
        tied_stops = len(root.findall(".//tied[@type='stop']"))
        assert starts == stops == tied_starts == tied_stops == 1

    def check_whole_bar_rest_is_measure_rest(self, tmp_path) -> None:
        notes = [a_note(pitch=72, onset=_f(0), duration=_f(1), voice=0, degree=1)]
        _, root = _emit(tmp_path, notes, total_bars=1)
        rest = root.find("part/measure/note/rest[@measure='yes']")
        assert rest is not None, "a silent bar is ONE centred whole-rest"
