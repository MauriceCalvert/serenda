"""Tests for the per-frame `_readme.csv` prize index (subject_dcp_readme).

The index is purely derived from the committed manifest -- one row per prize,
summarising each subject's shape and its double-counterpoint capabilities. The
tests cover the derived-column arithmetic, the both-voices duration span, a
prize-less frame (header only), and the falsifiable rejects of malformed rows.
"""
import csv
from pathlib import Path

import pytest

from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_readme import (
    README_CSV_NAME, build_rows, write_frame_readme,
)

import yaml


def _prize(**over: object) -> dict:
    """A minimal prize row; keyword args override individual fields."""
    base: dict = {
        "stem": "prize_C_37_00",
        "home_mode": "major", "seed": 37,
        "subject_degrees": [1, 6, 5, 1, 1],
        "subject_durations": ["1/4", "3/16", "1/16", "1/4", "1/4"],
        "subject_pitch_levels": [0, 5, 4, 7, 0],
        "cs_degrees": [6],
        "cs_durations": ["1"],
        "cs_pitch_levels": [0],
        "invertible_at": [8, 10, 12],
        "stretto_richness": 0.51,
        "inversion_richness": 0.44,
        "grail_quality": 0.44,
        "subject_interest": 0.1234,
        "stretto_offsets": [{"offset": "1/4", "overlap": 0.75, "quality": 1.0}],
        "inversion_stretto_offsets": [{"offset": "1/4", "quality": 1.0}],
    }
    base.update(over)
    return base


def check_columns_derived_from_a_prize() -> None:
    """Every derived column matches the hand-computed value for a known prize:
    5-note subject over a 1-note CS, leaps of a 3rd and two wider, and the
    longest value drawn from the whole-note countersubject."""
    row: dict = build_rows({"prizes": [_prize()]})[0]
    assert row == {
        "name": "prize_C_37_00",
        "notes": 5, "csnotes": 1,
        "ambitus": 7,        # max(0,5,4,7,0) - min = 7
        "leap3": 1,          # diffs |5|,|1|,|3|,|7| -> one 3rd/4th (the 3)
        "leap5": 2,          # ...and two >= a 5th (the 5 and 7)
        "shortest": 0.0625,  # 1/16 over BOTH voices, as a whole-note decimal
        "longest": 1.0,      # the whole-note countersubject
        "inv8": 1, "inv10": 1, "inv12": 1,
        "strettos": 1, "stretto_richness": 0.51, "grail_quality": 0.44,
        "inversions": 1, "subject_interest": 0.1234,
    }


def check_capability_flags_and_counts_reflect_absence() -> None:
    """A subject invertible only at the octave, with no stretto and no mirror
    stretto, reads 0 in exactly those columns -- flags are not defaulted true."""
    row: dict = build_rows({"prizes": [_prize(
        invertible_at=[8], stretto_offsets=[], inversion_stretto_offsets=[],
        stretto_richness=0.0)]})[0]
    assert (row["inv8"], row["inv10"], row["inv12"]) == (1, 0, 0)
    assert (row["strettos"], row["inversions"]) == (0, 0)
    assert row["stretto_richness"] == 0.0


def check_quality_columns_default_when_absent() -> None:
    """A legacy manifest row without the quality figures (pre-field sweep) is
    summarised with 0.0 in those columns, not refused -- the CSV is written from
    whatever the committed manifest carries."""
    legacy: dict = _prize()
    for k in ("grail_quality", "subject_interest", "stretto_richness",
              "inversion_richness"):
        legacy.pop(k, None)
    row: dict = build_rows({"prizes": [legacy]})[0]
    assert row["grail_quality"] == 0.0
    assert row["subject_interest"] == 0.0
    assert row["stretto_richness"] == 0.0


def check_prizeless_frame_yields_header_only(tmp_path: Path) -> None:
    """A frame whose grail stratum is empty is legitimate: the index is written
    with the header and no rows, never refused."""
    (tmp_path / PRIZES_MANIFEST).write_text(
        yaml.safe_dump({"frame": {}, "subjects": [], "prizes": []}), "utf-8")
    count: int = write_frame_readme(frame_dir=tmp_path)
    assert count == 0
    lines: list[str] = (tmp_path / README_CSV_NAME).read_text(
        "utf-8").splitlines()
    assert len(lines) == 1 and lines[0].startswith("name,notes,csnotes,")


def check_write_reads_manifest_and_round_trips(tmp_path: Path) -> None:
    """write_frame_readme reads the frame's manifest and the CSV round-trips
    through the csv reader to the same field values (LF-terminated)."""
    (tmp_path / PRIZES_MANIFEST).write_text(
        yaml.safe_dump({"prizes": [_prize()]}), encoding="utf-8")
    write_frame_readme(frame_dir=tmp_path)
    raw: str = (tmp_path / README_CSV_NAME).read_text("utf-8")
    assert "\r" not in raw   # LF blob, per repo .gitattributes
    read_back: list[dict] = list(csv.DictReader(raw.splitlines()))
    assert read_back[0]["name"] == "prize_C_37_00"
    assert read_back[0]["longest"] == "1.0"   # decimal, not "1/16"-style (Excel dates)
    assert read_back[0]["shortest"] == "0.0625"


def check_stemless_prize_uses_its_identity_name() -> None:
    """A live sweep's prize row is not stem-named until the end (write_top_n assigns
    stems), so the CSV falls back to the prize's identity `<mode>_<seed>` -- letting the
    index be written alongside EVERY manifest rewrite, not just the final one."""
    row: dict = build_rows({"prizes": [_prize(stem=None)]})[0]
    assert row["name"] == "major_37", row


def check_rejects_prize_without_pitch_levels() -> None:
    """FALSIFIABLE: a subject with no pitch levels cannot be summarised."""
    with pytest.raises(AssertionError, match="no pitch levels"):
        build_rows({"prizes": [_prize(subject_pitch_levels=[])]})
