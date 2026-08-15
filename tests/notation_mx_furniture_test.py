"""MusicXML furniture fixtures: barlines, tempo, credits, anacrusis,
lyrics (notation_output.md S5.10-5.12, S10; split from
notation_musicxml_test for M008)."""

import glob
import shutil
import subprocess
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_note
from tests.notation_musicxml_test import _bar_of_16ths, _emit

_f = Fraction


class CheckFurniture:
    def check_final_barline_light_heavy(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        last = root.findall("part/measure")[-1]
        assert last.find("barline/bar-style").text == "light-heavy", (
            "the final barline is NOT automatic -- it must be emitted"
        )

    def check_unmarked_page_prints_metronome_only(self, tmp_path) -> None:
        # Operator ruling 2026-07-03: the page always carries a tempo; with
        # no affect term the metronome mark stands alone -- the WORD is
        # still never fabricated (#0065).
        _, root = _emit(tmp_path, _bar_of_16ths())
        assert root.find(".//metronome") is not None
        assert root.find(".//words") is None, "no fabricated tempo word (#0065)"

    def check_front_matter_credits(self, tmp_path) -> None:
        _, root = _emit(tmp_path, _bar_of_16ths())
        assert root.find("identification/creator[@type='composer']").text == "S\u00e9renda"
        types = {c.find("credit-type").text: c.find("credit-words").text
                 for c in root.findall("credit")}
        assert types["composer"] == "S\u00e9renda"
        assert types["subtitle"] == "Harpsichord", "the instrument line"
        for credit in root.findall("credit/credit-words"):
            assert credit.get("font-weight") == "normal", "no bold titling"
            assert credit.get("font-family") == "Optima nova LT Pro Light"
        assert "in C" in types["title"]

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
