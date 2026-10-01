"""The bare-subject sheet (midi.subject_line_sheet) and its blind-read writer (tools/bob_subject_sheet.py;
subject_quality_first.md P1): one subject alone per single-track `.note`, named by a token that says nothing
about where its row stood, with the key refused anywhere inside the read folder."""
import csv
import random
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from midi.subject_line_sheet import subject_alone_rows
from subject_generator.subject_dcp_render import pair_from_survivor

# A tool script imports its siblings flat (blas_caps), so it is importable once tools/ is on the path.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import bob_subject_sheet  # noqa: E402

_FRAME: dict = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar", "voice_count": 2, "invertible": True}
# Two committed-shape rows (a major one and a minor one with a raised countersubject), as renderable fixtures.
_MAJOR: dict = {
    "seed": 82, "home_mode": "major", "kopfmotiv_notes": 3, "fortspinnung_notes": 10,
    "subject_degrees": [5, 6, 7, 3, 4, 5, 1, 2, 3, 3, 5],
    "subject_durations": ["1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8", "1/16", "1/4"],
    "subject_pitch_levels": [0, 1, 2, -2, -1, 0, -4, -3, -2, 5, 7],
    "cs_degrees": [3, 4, 3, 2, 1, 3, 5, 5, 5, 5],
    "cs_durations": ["1/16", "1/8", "1/8", "1/8", "1/8", "1/8", "1/8", "1/16", "1/16", "1/16"],
    "cs_pitch_levels": [0, 1, 0, -1, -2, 0, 2, 2, 2, 2],
}
_MINOR: dict = {
    "seed": 26, "home_mode": "minor", "kopfmotiv_notes": 5, "fortspinnung_notes": 10,
    "subject_degrees": [5, 6, 7, 6, 5, 3, 4, 5, 4, 3, 3],
    "subject_durations": ["1/16", "1/16", "1/16", "1/16", "1/8", "1/16", "1/16", "1/8", "1/16", "1/16", "1/4"],
    "subject_pitch_levels": [0, 1, 2, 1, 0, -2, -1, 0, -1, -2, -2],
    "cs_degrees": [3, 7, 3, 4, 5, 7], "cs_durations": ["1/4", "1/4", "1/8", "1/8", "1/8", "1/8"],
    "cs_pitch_levels": [0, 4, 0, 1, 2, 4], "cs_alteration": [0, 1, 0, 0, 0, 1],
}
_SHEETS: int = 8


def _manifest(tmp_path: Path) -> Path:
    """A finalized manifest of _SHEETS subject rows, alternating the two fixtures, each with its own stem."""
    rows = [dict(fixture, stem=f"subject_{'C' if fixture is _MAJOR else 'Am'}_{fixture['seed']}_{i:02d}")
            for i, fixture in enumerate([_MAJOR, _MINOR] * (_SHEETS // 2))]
    path = tmp_path / "subject_prizes.yaml"
    path.write_text(yaml.safe_dump({"frame": _FRAME, "prizes": [], "subjects": rows}), encoding="ascii")
    return path


def _track_values(sheet: Path) -> set[str]:
    with sheet.open(newline="", encoding="ascii") as handle:
        return {row["track"] for row in csv.DictReader(handle)}


def check_the_sheet_is_the_subject_alone_on_one_track() -> None:
    """Every event of the section is the subject: one per note, on one channel, from onset 0, with the subject's
    durations and its contour (a rising level sounds a rising pitch)."""
    for fixture in (_MAJOR, _MINOR):
        pair, brief = pair_from_survivor(row=fixture, frame=_FRAME)
        rows = subject_alone_rows(pair, brief)
        assert len({event.channel for event in rows}) == 1
        assert [event.duration for event in rows] == [Fraction(d) for d in fixture["subject_durations"]]
        assert rows[0].onset == 0
        levels = fixture["subject_pitch_levels"]
        for (a, b), (low, high) in zip(zip(levels, levels[1:]), zip(rows, rows[1:])):
            assert b == a or (b > a) == (high.pitch > low.pitch), (fixture["seed"], a, b)


def check_one_track_per_sheet_and_nothing_else_in_the_folder(tmp_path: Path) -> None:
    """Each written sheet is a single-track .note, and the read folder holds the sheets and nothing else."""
    manifest = _manifest(tmp_path)
    jobs = bob_subject_sheet.span_jobs(manifest=manifest, span="subjects", first=_SHEETS)
    sheets = bob_subject_sheet.write_sheets(jobs=jobs, out_dir=tmp_path / "read", key_path=tmp_path / "key.csv",
                                            rng=random.Random(0))
    assert sorted(p.name for p in (tmp_path / "read").iterdir()) == sorted(p.name for p in sheets)
    assert len(sheets) == _SHEETS and all(_track_values(sheet) == {"0"} for sheet in sheets)


def check_tokens_are_not_in_sheet_order(tmp_path: Path) -> None:
    """The folder's name order is not the manifest's order, the tokens are distinct, and none names its row."""
    manifest = _manifest(tmp_path)
    for seed in range(4):
        key = tmp_path / f"key{seed}.csv"
        bob_subject_sheet.write_sheets(
            jobs=bob_subject_sheet.span_jobs(manifest=manifest, span="subjects", first=_SHEETS),
            out_dir=tmp_path / f"read{seed}", key_path=key, rng=random.Random(seed))
        with key.open(newline="", encoding="utf-8") as handle:
            keyed = list(csv.DictReader(handle))
        tokens = [row["token"] for row in keyed]
        assert [row["stem"] for row in keyed] == [f"subject_{m}_{s}_{i:02d}" for i, (m, s) in
                                                  enumerate([("C", 82), ("Am", 26)] * (_SHEETS // 2))]
        assert len(set(tokens)) == _SHEETS and sorted(tokens) != tokens
        assert not any(row["stem"] in row["token"] for row in keyed)


def check_a_key_inside_the_read_folder_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: --key in the read folder, or anywhere below it, is refused before a sheet is written."""
    manifest = _manifest(tmp_path)
    read = tmp_path / "read"
    for key in (read / "key.csv", read / "deeper" / "key.csv"):
        with pytest.raises(AssertionError, match="OUTSIDE"):
            bob_subject_sheet.main(["--manifest", str(manifest), "--span", "subjects", "--first", "2",
                                    "--out", str(read), "--key", str(key)])
    assert not read.exists()


def check_a_read_folder_that_is_not_empty_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a read folder already holding a file, so a sheet never shares it with anything."""
    manifest = _manifest(tmp_path)
    read = tmp_path / "read"
    read.mkdir()
    (read / "stray.txt").write_text("x", encoding="ascii")
    with pytest.raises(AssertionError, match="not empty"):
        bob_subject_sheet.write_sheets(
            jobs=bob_subject_sheet.span_jobs(manifest=manifest, span="subjects", first=2), out_dir=read,
            key_path=tmp_path / "key.csv", rng=random.Random(0))


def check_a_rows_csv_selects_by_stem_and_carries_its_columns(tmp_path: Path) -> None:
    """--rows names rows by manifest,stem; a further column rides into the key beside the live ledger recount."""
    manifest = _manifest(tmp_path)
    rows_csv = tmp_path / "rows.csv"
    rows_csv.write_text(f"manifest,stem,drawn_for\n{manifest.as_posix()},subject_C_82_00,sequenced_thrice\n",
                        encoding="utf-8")
    key = tmp_path / "key.csv"
    bob_subject_sheet.main(["--rows", str(rows_csv), "--out", str(tmp_path / "read"), "--key", str(key)])
    with key.open(newline="", encoding="utf-8") as handle:
        (row,) = list(csv.DictReader(handle))
    assert (row["stem"], row["drawn_for"], row["faults"]) == ("subject_C_82_00", "sequenced_thrice",
                                                              "sequenced_thrice")
    assert (row["head_class"], row["notes"]) == ("scale", "11")


def check_a_selection_must_be_one_of_the_two(tmp_path: Path) -> None:
    """MUST-REJECT: both selections at once, or a partial --manifest selection."""
    manifest = _manifest(tmp_path)
    with pytest.raises(AssertionError, match="EITHER"):
        bob_subject_sheet.main(["--manifest", str(manifest), "--span", "subjects", "--out", str(tmp_path / "r"),
                                "--key", str(tmp_path / "k.csv")])
