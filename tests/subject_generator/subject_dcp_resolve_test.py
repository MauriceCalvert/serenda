"""One committed subject line re-solved and swapped into the library (subject_generator.subject_dcp_resolve).

Must-pass: the swap keeps every other row in the packer's order, updates the row tally, and moves the catalogue's
record for the frame from the old line to the new one, leaving the old line's other frames alone. Must-reject: a
malformed row stem, a line the manifest or catalogue does not hold, a second swap of the same line, and a swap with no
rows.
"""
import pytest

import subject_generator.subject_dcp_resolve as resolve
from subject_generator.subject_dcp_resolve import line_of, line_rows, replace_entry, replace_rows

_FRAME: dict = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar", "voice_count": 3}
_OTHER_FRAME: dict = {"metre": [3, 4], "bars": 1, "harmonic_rhythm": "bar", "voice_count": 3}


def _row(line: str, combination: str) -> dict:
    return {"stem": f"candidate_C_d1_{line}_{combination}", "seed": 1}


def _manifest() -> dict:
    return {"frame": _FRAME, "pairs_collected": 9,
            "subjects": [_row("aa", "1"), _row("cc", "1"), _row("cc", "2"), _row("ee", "1")],
            "listed_in_manifest": 4}


def check_the_line_of_a_row_stem() -> None:
    assert line_of("candidate_C_d1_cc_2") == "candidate_C_d1_cc"


def check_a_malformed_stem_is_refused() -> None:
    with pytest.raises(AssertionError):
        line_of("prize_C_42_09")
    with pytest.raises(AssertionError):
        line_of("candidate_C_d1_cc")


def check_a_line_the_manifest_lacks_is_refused() -> None:
    assert [r["stem"] for r in line_rows(_manifest(), "candidate_C_d1_cc")] == [
        "candidate_C_d1_cc_1", "candidate_C_d1_cc_2"]
    with pytest.raises(AssertionError):
        line_rows(_manifest(), "candidate_C_d1_zz")


def check_the_swap_keeps_the_packer_order_and_the_tally() -> None:
    """Line cc (two rows) becomes line dd (three rows): it sorts between cc's neighbours, everything else stays."""
    swapped = replace_rows(_manifest(), "candidate_C_d1_cc", [_row("dd", "1"), _row("dd", "2"), _row("dd", "3")])
    assert [r["stem"] for r in swapped["subjects"]] == [
        "candidate_C_d1_aa_1", "candidate_C_d1_dd_1", "candidate_C_d1_dd_2", "candidate_C_d1_dd_3",
        "candidate_C_d1_ee_1"]
    assert swapped["listed_in_manifest"] == 5
    assert swapped["pairs_collected"] == 9 and swapped["frame"] == _FRAME, "the header moved"


def check_a_bad_swap_is_refused() -> None:
    with pytest.raises(AssertionError):
        replace_rows(_manifest(), "candidate_C_d1_cc", [])
    with pytest.raises(AssertionError):
        replace_rows(_manifest(), "candidate_C_d1_zz", [_row("dd", "1")])
    with pytest.raises(AssertionError):
        replace_rows(_manifest(), "candidate_C_d1_cc", [_row("ee", "2")])
    with pytest.raises(AssertionError):
        replace_rows(_manifest(), "candidate_C_d1_cc", [_row("dd", "1"), _row("ff", "1")])


def _entry(line: str, *frames: dict) -> dict:
    return {"id": f"C{line.upper()}", "stem": f"candidate_C_d1_{line}", "key": "C", "opening_degree": 1,
            "line": {"degrees": [1]}, "frames": [{"frame": frame, "combinations": []} for frame in frames]}


def _catalogue() -> dict:
    return {"sources": ["run:x"], "subject_count": 3, "frame_count": 4,
            "subjects": [_entry("aa", _FRAME), _entry("cc", _FRAME, _OTHER_FRAME), _entry("ee", _FRAME)]}


def _converted(stem: str, rows: list[dict], frame: dict) -> dict:
    line = stem.split("_")[3]
    return {**_entry(line, frame), "line": {"degrees": [1]}}


def check_the_catalogue_record_moves_to_the_new_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(resolve, "convert_subject", _converted)
    swapped = replace_entry(_catalogue(), "candidate_C_d1_cc", _FRAME, [_row("dd", "1")])
    by_stem = {entry["stem"]: entry for entry in swapped["subjects"]}
    assert [record["frame"] for record in by_stem["candidate_C_d1_cc"]["frames"]] == [_OTHER_FRAME], (
        "the old line keeps only its other frame")
    assert [record["frame"] for record in by_stem["candidate_C_d1_dd"]["frames"]] == [_FRAME]
    assert swapped["subject_count"] == 4 and swapped["frame_count"] == 4, "aa, cc's other frame, dd, ee"
    assert swapped["sources"] == ["run:x", "resolved:candidate_C_d1_cc"]


def check_an_entry_with_no_frame_left_leaves_the_catalogue(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(resolve, "convert_subject", _converted)
    swapped = replace_entry(_catalogue(), "candidate_C_d1_aa", _FRAME, [_row("bb", "1")])
    assert [entry["stem"] for entry in swapped["subjects"]] == [
        "candidate_C_d1_bb", "candidate_C_d1_cc", "candidate_C_d1_ee"]
    assert swapped["subject_count"] == 3


def check_a_catalogue_without_the_line_or_frame_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(resolve, "convert_subject", _converted)
    with pytest.raises(AssertionError):
        replace_entry(_catalogue(), "candidate_C_d1_zz", _FRAME, [_row("dd", "1")])
    with pytest.raises(AssertionError):
        replace_entry(_catalogue(), "candidate_C_d1_aa", _OTHER_FRAME, [_row("dd", "1")])
