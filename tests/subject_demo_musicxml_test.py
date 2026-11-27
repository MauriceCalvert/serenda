"""The annotated MusicXML subject demonstration (output.subject_demo_musicxml)."""
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from xml.etree.ElementTree import Element, parse

import mido
import pytest
import yaml

from common.constants import NATURAL_PC, QUARTERS_PER_WHOLE
from output.subject_demo_musicxml import write_demo_musicxml
from output.subject_demo_score_midi import write_score_demo_midi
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


def _xml_sounds(root: Element) -> list[tuple[int, int, Fraction, Fraction]]:
    divisions = int(root.findtext(".//divisions")) * QUARTERS_PER_WHOLE
    pending: dict[tuple[int, int], Fraction] = {}
    sounds: list[tuple[int, int, Fraction, Fraction]] = []
    cursor = Fraction(0)
    for measure in root.iter("measure"):
        for item in measure:
            if item.tag == "backup":
                cursor -= Fraction(int(item.findtext("duration")), divisions)
            if item.tag != "note":
                continue
            end = cursor + Fraction(int(item.findtext("duration")), divisions)
            pitch = item.find("pitch")
            if pitch is not None:
                midi = (int(pitch.findtext("octave")) + 1) * 12 + NATURAL_PC[pitch.findtext("step")]
                midi += int(pitch.findtext("alter", "0"))
                channel = (int(item.findtext("voice")) - 1) % 4
                ties = {tie.get("type") for tie in item.findall("tie")}
                start = pending.pop((channel, midi)) if "stop" in ties else cursor
                if "start" in ties:
                    pending[channel, midi] = start
                else:
                    sounds.append((channel, midi, start, end))
            cursor = end
    assert not pending
    return sorted(sounds)


def _midi_sounds(path: Path) -> list[tuple[int, int, Fraction, Fraction]]:
    score = mido.MidiFile(path)
    clock = score.ticks_per_beat * QUARTERS_PER_WHOLE
    sounds: list[tuple[int, int, Fraction, Fraction]] = []
    for track in score.tracks:
        tick = 0
        attacks: dict[tuple[int, int], int] = {}
        for message in track:
            tick += message.time
            if message.type == "note_on":
                attacks[message.channel, message.note] = tick
            if message.type == "note_off":
                start = attacks.pop((message.channel, message.note))
                sounds.append((message.channel, message.note, Fraction(start, clock), Fraction(tick, clock)))
    return sorted(sounds)


def check_score_midi_matches_the_composer_musicxml(tmp_path: Path) -> None:
    from composer_subject_xml import write_subject_musicxml

    row, frame = _row()
    result = write_subject_musicxml(frame=frame, row=row, directory=tmp_path, opener=lambda path: None)
    pair, brief = pair_from_survivor(row=row, frame=frame)
    midi = tmp_path / "score.mid"
    write_score_demo_midi(pair=pair, brief=brief, path=midi, tempo=110)
    assert _midi_sounds(midi) == _xml_sounds(parse(result["path"]).getroot())


def check_full_midi_preserves_the_canonical_key(tmp_path: Path) -> None:
    row, frame = _row()
    pair, brief = pair_from_survivor(row=row, frame=frame)
    midi = tmp_path / "exchange.mid"
    write_score_demo_midi(pair=pair, brief=brief, path=midi, tempo=110)
    track = mido.MidiFile(midi).tracks[0]
    markers = [msg.text for msg in track if msg.type == "marker"]
    assert markers[0] == "1. Subject" and any("Invertible @" in name for name in markers)
    expected = _midi_sounds(midi)
    assert max(end for _, _, _, end in expected) > 2 * frame["bars"] * Fraction(*frame["metre"])
    transposed = replace(pair, home_key="Dm" if pair.home_key.endswith("m") else "D")
    write_score_demo_midi(pair=transposed, brief=brief, path=midi, tempo=110)
    assert _midi_sounds(midi) == expected


def check_exchange_selection_reads_the_actual_demo_positions() -> None:
    from subject_generator.subject_dcp_audition_choice import choose_audition

    row, frame = _row()
    devices = {8: "octave", 10: "tenth", 12: "twelfth"}
    for interval in row["invertible_at"]:
        assert choose_audition([row], frame=frame, device=devices[interval]) == row
    assert row["invertible_at"]


def check_watcher_renders_arrivals_once_and_continues_past_bad_yaml(tmp_path: Path) -> None:
    from tools.dcp_watch_samples import scan_run

    _, frame = _row()
    frame = {**frame, "bars": 1}
    rhythm = ["1/8", "1/8", "1/16", "3/16", "1/2"]
    row = {"seed": 0, "home_mode": "major", "kopfmotiv_notes": 2,
           "subject_degrees": [1, 2, 3, 2, 1], "subject_pitch_levels": [0, 1, 2, 1, 0],
           "cs_degrees": [3, 4, 5, 4, 3], "cs_pitch_levels": [0, 1, 2, 1, 0],
           "subject_durations": rhythm, "cs_durations": rhythm, "invertible_at": [8],
           "inversion_shifts": [{"distance": 8, "diatonic_shift": 14}]}
    folder = tmp_path / "frame"
    receipts = folder / "candidates"
    receipts.mkdir(parents=True)
    (folder / "sweep.yaml").write_text(yaml.safe_dump({"frame": frame}), encoding="utf-8")
    seen: dict[Path, int] = {}
    assert scan_run(run=tmp_path, tempo=110, seen=seen) == (0, 0)
    (receipts / "candidate_bad.yaml").write_text(":", encoding="utf-8")
    row["stem"] = "candidate_valid_combination"
    second = {**row, "stem": "candidate_valid_second"}
    (receipts / "candidate_valid.yaml").write_text(yaml.safe_dump({"combinations": [row, second]}), encoding="utf-8")
    assert scan_run(run=tmp_path, tempo=110, seen=seen) == (1, 1)
    assert [p.name for p in (folder / "auditions" / "clean" / "general").glob("*.mid")] == ["candidate_valid.mid"]
    assert scan_run(run=tmp_path, tempo=110, seen=seen) == (0, 0)
    assert scan_run(run=tmp_path, tempo=110, seen={}) == (0, 1)
    interval = row["invertible_at"][0]
    device = {8: "octave", 10: "tenth", 12: "twelfth"}[interval]
    assert scan_run(run=tmp_path, tempo=110, seen={}, device=device) == (1, 1)
    full = folder / "auditions" / "clean" / "general" / "candidate_valid.mid"
    selected = folder / "auditions" / "clean" / device / "candidate_valid.mid"
    assert _midi_sounds(selected) == _midi_sounds(full)
    row["cs_durations"] = ["1/8"] * 4 + ["1/2"]
    (receipts / "candidate_valid.yaml").write_text(yaml.safe_dump({"combinations": [row]}), encoding="utf-8")
    assert scan_run(run=tmp_path, tempo=110, seen={}) == (0, 1)
    assert full.with_suffix(".rejected").is_file()
    assert not full.is_file()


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
