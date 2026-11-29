"""tools/research/grip_scan: the census of same-voice chords and the S11.4 item-3 scan (design S8.2 B0a, S11.4).

Falsifiers first (E007): the scan passes a clean two-hand piece and fails each of its twins -- a grip off the 8th, on
a 16th line note, outside the body spans, an upper member above its line (a lost `.lines` mark), a lower member below
its line, a span of 13, four notes in a hand, a key both hands sound. A malformed `.lines` is refused. The census
counts groups by size, wide spans, raised members and octave splits per genre."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grip_scan  # noqa: E402

_HEAD = "offset,midi,duration,track,bar,beat,pitch\n"
# (offset, midi, duration, track): bar 1 an upper third E5/C5 under its named top line over a held C3; bar 2 a held
# E5 over a lower octave G2/G3.
_CLEAN: tuple[tuple[str, int, str, int], ...] = (
    ("0", 76, "0.125", 0), ("0", 72, "0.125", 0), ("0", 48, "0.375", 1), ("0.125", 77, "0.125", 0),
    ("0.25", 79, "0.125", 0), ("0.375", 76, "0.375", 0), ("0.375", 43, "0.375", 1), ("0.375", 55, "0.375", 1))
_LINES = "offset,track,midi\n0,0,76\n"
_TRACE = "L2s surface bars 1-2 in C: register=two_voice\n"


def _piece(folder: Path, rows=_CLEAN, *, lines: str | None = _LINES, trace: str = _TRACE, genre: str = "g",
           stem: str = "p") -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    note = folder / f"{stem}.note"
    note.write_text(_HEAD + "".join(f"{o},{m},{d},{t},1,1.00,X\n" for o, m, d, t in rows), encoding="ascii")
    note.with_suffix(".brief").write_text(yaml.safe_dump({"genre": genre, "home_key": "C", "metre": [3, 8]}),
                                          encoding="utf-8")
    note.with_suffix(".trace").write_text(trace, encoding="utf-8")
    if lines is not None:
        note.with_suffix(".lines").write_text(lines, encoding="ascii")
    return note


@pytest.fixture()
def table(tmp_path: Path) -> Path:
    path = tmp_path / "grip_plan.yaml"
    path.write_text(yaml.safe_dump({"metres": {"3/8": {"eligible": {"grid": "1/8", "shortest": "1/8"}}}}),
                    encoding="utf-8")
    return path


def _swap(old: tuple[str, int, str, int], new: tuple[str, int, str, int]) -> tuple[tuple[str, int, str, int], ...]:
    return tuple(new if r == old else r for r in _CLEAN)


def check_a_clean_piece_scans_clean(tmp_path: Path, table: Path) -> None:
    assert grip_scan.scan_piece(_piece(tmp_path / "a"), table) == []


@pytest.mark.parametrize("rows, lines, trace, fault", [
    (tuple(r for r in _CLEAN if r[0] != "0.125") + (("0.125", 77, "0.0625", 0), ("0.1875", 77, "0.0625", 0),
                                                     ("0.1875", 74, "0.0625", 0)),
     _LINES + "0.1875,0,77\n", _TRACE, "off the eligible grid"),
    (tuple(r for r in _CLEAN if r[0] != "0" or r[3] != 0) + (("0", 76, "0.0625", 0), ("0", 72, "0.0625", 0)),
     _LINES, _TRACE, "shorter than"),
    (_CLEAN, _LINES, "L2s surface bars 1-1 in C: register=two_voice\n", "outside every body span"),
    (_CLEAN, None, _TRACE, "an upper member at or above its line"),                      # the lost mark
    (_CLEAN, _LINES + "0.375,1,55\n", _TRACE, "a lower member at or below its line"),
    (_swap(("0.375", 55, "0.375", 1), ("0.375", 56, "0.375", 1)), _LINES, _TRACE, "beyond the hand"),   # span 13
    (_CLEAN + (("0", 69, "0.125", 0), ("0", 67, "0.125", 0)), _LINES, _TRACE, "beyond the hand"),       # 4 notes
    (_swap(("0", 48, "0.375", 1), ("0", 64, "0.375", 1)) + (("0", 64, "0.125", 0),), _LINES, _TRACE,
     "a key the other hand sounds"),
])
def check_each_grip_fault_is_reported(tmp_path: Path, table: Path, rows, lines, trace, fault: str) -> None:
    """MUST-REJECT: each S11.4 item-3 fault, one twin of the clean piece apiece."""
    faults = grip_scan.scan_piece(_piece(tmp_path / "a", rows, lines=lines, trace=trace), table)
    assert any(fault in f for f in faults), faults


@pytest.mark.parametrize("lines, match", [("offset,voice,midi\n0,0,76\n", "columns"),
                                          ("offset,track,midi\n0,0,76\n0,0,72\n", "two rows named")])
def check_a_malformed_lines_file_is_refused(tmp_path: Path, table: Path, lines: str, match: str) -> None:
    """MUST-REJECT: a sidecar with the wrong columns, or naming two lines in one group."""
    with pytest.raises(AssertionError, match=match):
        grip_scan.scan_piece(_piece(tmp_path / "a", lines=lines), table)


def check_a_metre_the_table_does_not_hold_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: no measured eligibility, no grip may sound."""
    path = tmp_path / "t.yaml"
    path.write_text(yaml.safe_dump({"metres": {"3/4": {"eligible": {"grid": "1/8", "shortest": "1/8"}}}}),
                    encoding="utf-8")
    with pytest.raises(AssertionError, match="no eligibility"):
        grip_scan.scan_piece(_piece(tmp_path / "a"), path)


def check_the_census_counts_groups_wide_spans_raised_members_and_splits(tmp_path: Path) -> None:
    """A G2 under a G#3 in one group: a 13-semitone span, a raised member against C, an octave split."""
    _piece(tmp_path / "x", (("0", 43, "0.375", 0), ("0", 56, "0.375", 0), ("0", 72, "0.375", 1)), lines=None,
           genre="g1")
    _piece(tmp_path / "y", (("0", 60, "0.375", 0), ("0", 48, "0.375", 1)), lines=None, genre="g2")
    rows = grip_scan.census(tmp_path)
    assert dict(rows["g1"].counts) == {"pieces": 1, "with_groups": 1, "raised": 1, "splits": 1}
    assert dict(rows["g1"].sizes) == {2: 1} and dict(rows["g1"].wide) == {13: 1}
    assert rows["g2"].counts["pieces"] == 1 and rows["g2"].counts["with_groups"] == 0


def check_an_octave_doubling_of_one_pitch_class_is_no_split() -> None:
    assert not grip_scan._octave_split([43, 55]) and grip_scan._octave_split([43, 56])
