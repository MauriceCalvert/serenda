"""The annotated MusicXML subject demonstration (output.subject_demo_musicxml)."""
import sys
from fractions import Fraction
from pathlib import Path
from xml.etree.ElementTree import Element, parse

import pytest
import yaml

from output.subject_demo_musicxml import write_demo_musicxml
from output.subject_demo_prose import delay_text, describe_subject
from subject_generator.subject_dcp_render import pair_from_survivor

_MANIFEST: Path = (Path(__file__).resolve().parent.parent / "data" / "counterpoint" / "subjects"
                   / "4-4_2bar_bar_2v" / "subject_prizes.yaml")


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "composer"))


def _row() -> tuple[dict, dict]:
    data = yaml.safe_load(_MANIFEST.read_text(encoding="utf-8"))
    return data["subjects"][0], data["frame"]


def _score(tmp_path: Path) -> Element:
    row, frame = _row()
    pair, brief = pair_from_survivor(row=row, frame=frame)
    path = write_demo_musicxml(pair=pair, brief=brief, path=tmp_path / "d.musicxml", stem="d",
                               harmony=row.get("harmonic_skeleton") or ())
    return parse(path).getroot()


def check_every_voice_fills_every_measure(tmp_path: Path) -> None:
    root = _score(tmp_path)
    for measure in root.iter("measure"):
        totals: dict[str, int] = {}
        for note in measure.findall("note"):
            voice = note.findtext("voice")
            totals[voice] = totals.get(voice, 0) + int(note.findtext("duration"))
        assert set(totals.values()) == {384}, f"measure {measure.get('number')}: {totals}"


def check_lines_are_named_by_lyric(tmp_path: Path) -> None:
    names = {t.text for t in _score(tmp_path).iter("text") if t.text}
    assert {"Subject", "Countersubject"} <= names, names


def check_description_heads_the_score(tmp_path: Path) -> None:
    subtitle = next(c for c in _score(tmp_path).iter("credit")
                    if c.findtext("credit-type") == "subtitle").findtext("credit-words")
    assert "Subject:" in subtitle and "Counterpoint:" in subtitle and "Stretto" in subtitle


def check_composer_button_writes_the_file_and_opens_it(tmp_path: Path) -> None:
    from composer_subject_xml import write_subject_musicxml
    row, frame = _row()
    opened: list[Path] = []
    result = write_subject_musicxml(frame=frame, row=row, directory=tmp_path, opener=opened.append)
    assert opened == [tmp_path / f"{row['stem']}.musicxml"] and Path(result["path"]) == opened[0]
    assert opened[0].is_file()


def check_composer_button_refuses_a_name_that_escapes_the_folder(tmp_path: Path) -> None:
    from composer_subject_xml import write_subject_musicxml
    row, frame = _row()
    for bad in ("../x", "a\\b", "a/b"):
        with pytest.raises(AssertionError, match="cannot name a file"):
            write_subject_musicxml(frame=frame, row={**row, "stem": bad}, directory=tmp_path,
                                   opener=lambda p: None)


def check_delay_is_counted_in_bars_and_beats() -> None:
    assert delay_text(Fraction(1, 4), (4, 4)) == "one beat"
    assert delay_text(Fraction(5, 4), (4, 4)) == "one bar and one beat"
    assert delay_text(Fraction(3, 8), (3, 4)) == "1.5 beats"


def check_description_refuses_nothing_to_join() -> None:
    row, frame = _row()
    pair, _ = pair_from_survivor(row=row, frame=frame)
    assert describe_subject(pair, faults=None)[-1].startswith(("Stretto", "Counterpoint"))
    with pytest.raises(AssertionError):
        from output.subject_demo_prose import _join
        _join([])
