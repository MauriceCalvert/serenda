"""MusicXML round-trip invariant fixtures (notation_output.md S5.13, S11.6)."""

import glob
import shutil
import subprocess
from fractions import Fraction
from xml.etree.ElementTree import Element, fromstring

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_instrument, a_note, a_scoring, a_slot
from output.musicxml_writer import write_musicxml
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _grid():
    return a_grid(slots=(a_slot(start=_f(0), end=_f(64)),))


def _emit(tmp_path, notes, *, total_bars=2, metre=(4, 4), scoring=None,
          tempo_term=None, extended=False, anacrusis=_f(0)):
    scoring = scoring if scoring is not None else a_scoring()
    brief = a_brief(metre=metre)
    if tempo_term is not None:
        import dataclasses
        brief = dataclasses.replace(brief, tempo_term=tempo_term)
    stream, header = build_score_source(
        notes=notes, grid=_grid(), brief=brief, scoring=scoring,
        total_bars=total_bars, tempo_bpm=96, anacrusis=anacrusis,
    )
    config = config_for(scoring)
    tags = resolve_layout(notes=stream, header=header, config=config)
    path = tmp_path / "piece.musicxml"
    write_musicxml(notes=stream, tags=tags, header=header, config=config,
                   path=path, extended=extended)
    text = path.read_text(encoding="utf-8")
    return text, fromstring(text[text.index("<score-partwise"):])


def _assert_full_measure(measure: Element) -> None:
    cursor = 0
    for el in measure:
        if el.tag == "note" and el.find("chord") is None:
            cursor += int(el.find("duration").text)
        elif el.tag == "backup":
            cursor -= int(el.find("duration").text)
    assert cursor == 384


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


class CheckFurniture:
    def check_final_barline_light_heavy(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        last = root.findall("part/measure")[-1]
        assert last.find("barline/bar-style").text == "light-heavy", (
            "the final barline is NOT automatic -- it must be emitted"
        )

    def check_unmarked_page_has_no_tempo(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        assert root.find(".//direction") is None
        assert root.find(".//words") is None, "no fabricated tempo word (#0065)"

    def check_simple_metre_tempo_beat_unit(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths(), tempo_term="Andante")
        metro = root.find(".//metronome")
        assert metro.find("beat-unit").text == "quarter"
        assert metro.find("beat-unit-dot") is None
        assert metro.find("per-minute").text == "96"
        assert root.find(".//words").text == "Andante"

    def check_compound_metre_tempo_is_dotted_quarter(self, tmp_path) -> None:
        notes = [
            a_note(pitch=[72, 74, 76][k % 3], onset=_f(k, 8), duration=_f(1, 8),
                   voice=0, degree=[1, 2, 3][k % 3])
            for k in range(6)
        ]
        _, root = _emit(tmp_path, notes, metre=(6, 8), total_bars=1,
                        tempo_term="Andante")
        metro = root.find(".//metronome")
        assert metro.find("beat-unit").text == "quarter"
        assert metro.find("beat-unit-dot") is not None, (
            "a 6/8 metronome in plain quarters is the inherited #0065 bug"
        )
        assert metro.find("per-minute").text == "64", (
            "the dotted-quarter rate is 2/3 of the quarter bpm"
        )

    def check_anacrusis_first_measure_implicit(self, tmp_path) -> None:
        notes = [a_note(pitch=72, onset=_f(0), duration=_f(1, 8), voice=0, degree=1),
                 a_note(pitch=74, onset=_f(1, 8), duration=_f(1, 4), voice=0, degree=2)]
        _, root = _emit(tmp_path, notes, anacrusis=_f(1, 8))
        first = root.find("part/measure")
        assert first.get("number") == "0" and first.get("implicit") == "yes", (
            "a padded full first bar is the instant computer verdict"
        )
        pickup_notes = [n for n in first.findall("note")]
        total = sum(int(n.find("duration").text) for n in pickup_notes
                    if n.find("chord") is None)
        assert total == 48 * 2, "both voices cover exactly the pickup"

    def check_musescore_accepts_the_file(self, tmp_path) -> None:
        muse: str | None = shutil.which("MuseScore3") or next(
            iter(sorted(glob.glob(
                r"C:\Program Files\MuseScore *\bin\MuseScore?.exe",
            ))), None,
        )
        if muse is None:
            pytest.skip("MuseScore not installed (external oracle, S11.6)")
        text, _ = _emit(tmp_path, _bar_of_16ths(), tempo_term="Andante")
        result = subprocess.run(
            [muse, "-o", str(tmp_path / "piece.pdf"), str(tmp_path / "piece.musicxml")],
            capture_output=True, text=True, timeout=180,
        )
        assert result.returncode == 0 and (tmp_path / "piece.pdf").exists(), (
            f"MuseScore rejected the file:\n{result.stderr[-2000:]}"
        )

    def check_degree_lyrics_only_when_extended(self, tmp_path) -> None:
        notes = [a_note(pitch=76, onset=_f(0), duration=_f(1, 4), voice=0, degree=3)]
        _, root = _emit(tmp_path, notes, total_bars=1)
        assert root.find(".//lyric") is None
        _, root = _emit(tmp_path, notes, total_bars=1, extended=True)
        lyric = root.find(".//lyric[@number='1']")
        assert lyric is not None and lyric.find("text").text == "3"
        for note in root.iter("note"):
            if note.find("rest") is not None:
                assert note.find("lyric") is None, "never a lyric on a rest"
