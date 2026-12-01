"""A per-frame manifest becomes catalogue entries: devices certified, zero kept, merged by subject line."""
import pytest

from subject_generator.subject_dcp_manifest_catalogue import (
    by_subject, convert_subject, manifest_rows, merge_entries)

_FRAME = {"metre": [4, 4], "bars": 1, "harmonic_rhythm": "bar", "voice_count": 3}
_LINE = "candidate_C_d1_aaaa"


def _row(combination: str, *, line: str = _LINE, mode: str = "major", degrees: tuple = (1, 2, 3, 4, 5, 6)) -> dict:
    return {"stem": f"{line}_{combination}", "home_mode": mode, "subject_degrees": list(degrees),
            "subject_durations": ["1/8"] * len(degrees), "subject_pitch_levels": list(range(len(degrees))),
            "cs_degrees": [1, 2, 3], "cs2_degrees": [3, 2, 1], "invertible_at": [10, 12], "stretto_offsets": [{"offset": "1/4"}]}


def _certified(devices: int):
    return lambda rows, frame: (list(reversed(rows)), devices)


def check_rows_of_both_spans_are_listed_once() -> None:
    row = _row("b1")
    assert manifest_rows({"subjects": [row], "prizes": [row, _row("b2")]}) == [row, _row("b2")]


def check_a_row_not_named_by_line_and_combination_is_refused() -> None:
    with pytest.raises(AssertionError, match="is not named"):
        manifest_rows({"subjects": [{"stem": "prize_C_42_09"}]})


def check_rows_are_grouped_by_the_line_they_combine() -> None:
    groups = by_subject([_row("b1"), _row("b2"), _row("b3", line="candidate_C_d1_cccc")])
    assert {stem: len(rows) for stem, rows in groups.items()} == {_LINE: 2, "candidate_C_d1_cccc": 1}


def check_a_subject_with_no_device_keeps_zero_and_its_combinations() -> None:
    entry = convert_subject(_LINE, [_row("b1"), _row("b2")], _FRAME, certify=_certified(0))
    record = entry["frames"][0]
    assert record["devices"] == 0 and len(record["combinations"]) == 2
    assert record["audition"].startswith("C633120")
    assert entry["id"].startswith("C") and entry["key"] == "C" and "subject_degrees" not in record["combinations"][0]


def check_the_certified_device_count_is_the_audition_names_last_fixed_digit() -> None:
    entry = convert_subject(_LINE, [_row("b1")], _FRAME, certify=_certified(5))
    assert entry["frames"][0]["devices"] == 5 and entry["frames"][0]["audition"][6] == "5"


def check_rows_that_disagree_on_the_subject_are_refused() -> None:
    with pytest.raises(AssertionError, match="disagree on the subject"):
        convert_subject(_LINE, [_row("b1"), _row("b2", degrees=(1, 2, 3, 4, 5, 7))], _FRAME, certify=_certified(0))


def check_a_mode_that_does_not_fit_the_key_is_refused() -> None:
    with pytest.raises(AssertionError, match="do not fit the key"):
        convert_subject(_LINE, [_row("b1", mode="minor")], _FRAME, certify=_certified(0))


def _catalogue(*entries: dict) -> dict:
    return {"version": 2, "sources": ["run"], "subject_count": len(entries), "frame_count": 0, "subjects": list(entries)}


def check_a_line_already_in_the_catalogue_gains_the_three_voice_record() -> None:
    new = convert_subject(_LINE, [_row("b1")], _FRAME, certify=_certified(2))
    two = {**new, "frames": [{**new["frames"][0], "frame": {**_FRAME, "voice_count": 2}}]}
    merged = merge_entries(_catalogue(two), [new], sources=["manifest:x"])
    assert merged["subject_count"] == 1 and merged["frame_count"] == 2
    assert [record["frame"]["voice_count"] for record in merged["subjects"][0]["frames"]] == [2, 3]
    assert merged["sources"] == ["run", "manifest:x"]


def check_merging_twice_replaces_the_record_instead_of_adding_one() -> None:
    new = convert_subject(_LINE, [_row("b1")], _FRAME, certify=_certified(2))
    once = merge_entries(_catalogue(), [new], sources=["manifest:x"])
    twice = merge_entries(once, [new], sources=["manifest:x"])
    assert twice["frame_count"] == 1 and twice["sources"] == once["sources"]


def check_an_entry_whose_line_disagrees_with_the_catalogue_is_refused() -> None:
    new = convert_subject(_LINE, [_row("b1")], _FRAME, certify=_certified(2))
    other = {**new, "line": {**new["line"], "degrees": [9]}}
    with pytest.raises(AssertionError, match="disagrees"):
        merge_entries(_catalogue(other), [new], sources=[])
