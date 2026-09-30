"""Tests for the per-frame `_readme.csv` prize index (subject_dcp_readme).

The index is purely derived from the committed manifest -- one row per library row (the
`subjects:` span in ranked order, then the prizes not listed there), flagged `prize` and
`listed`, summarising each subject's shape and its double-counterpoint capabilities. The
tests cover the derived-column arithmetic, the both-voices duration span, the listener-fault
column, the span union and its flags, a prize-less frame (its listed rows, never header-only), an empty manifest (header
only), and the falsifiable rejects of malformed rows.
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
        "prize": 1, "listed": 0,
        "notes": 5, "csnotes": 1,
        "ambitus": 7,        # max(0,5,4,7,0) - min = 7
        "leap3": 1,          # diffs |5|,|1|,|3|,|7| -> one 3rd/4th (the 3)
        "leap5": 2,          # ...and two >= a 5th (the 5 and 7)
        "shortest": 0.0625,  # 1/16 over BOTH voices, as a whole-note decimal
        "longest": 1.0,      # the whole-note countersubject
        "inv8": 1, "inv10": 1, "inv12": 1,
        "strettos": 1, "stretto_richness": 0.51, "grail_quality": 0.44,
        "inversions": 1,
        "faults": "",        # a 5-note line over a 7th, no pitch twice in a row: fault-free
    }


def check_the_faults_column_is_the_ledger_counted_from_the_row() -> None:
    """The `faults` column is the listener-fault ledger counted LIVE from the row's own subject line, ids in
    ledger order, space-separated -- so a frame written before rows stored their faults is indexed truly. The
    operator's 'the subject only has 2 notes' line carries three faults; a same-letter chromatic step is a move,
    not a re-strike, so the alteration is read."""
    named: dict = _prize(subject_degrees=[1, 3, 2, 3, 3, 3, 3], subject_durations=["1/8"] * 7,
                         subject_pitch_levels=[0, 2, 1, 2, 2, 2, 2])
    assert build_rows({"prizes": [named]})[0]["faults"] == "restruck within_a_third one_pitch_half"
    stepped: dict = _prize(subject_degrees=[1, 5, 5, 6, 1], subject_durations=["1/4"] * 5,
                           subject_pitch_levels=[0, 4, 4, 5, 7], subject_alteration=[0, 0, 1, 0, 0])
    assert build_rows({"prizes": [stepped]})[0]["faults"] == ""
    struck: dict = dict(stepped, subject_alteration=[0, 0, 0, 0, 0], subject_pitch_levels=[0, 4, 4, 5, 5])
    assert build_rows({"prizes": [struck]})[0]["faults"] == "restruck"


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
    for k in ("grail_quality", "stretto_richness", "inversion_richness"):
        legacy.pop(k, None)
    row: dict = build_rows({"prizes": [legacy]})[0]
    assert row["grail_quality"] == 0.0
    assert row["stretto_richness"] == 0.0


def check_the_index_is_every_library_row_once(tmp_path: Path) -> None:
    """The subjects span in ranked order, then the prize not listed there. A prize that is also listed is ONE row
    flagged both; the rows compose draws are all present. FALSIFIABLE against the prize-only index, which listed
    two rows and dropped the listed non-prize."""
    both: dict = _prize(stem="prize_C_37_00")
    plain: dict = _prize(stem="subject_C_38_01", seed=38, subject_degrees=[1, 2, 3, 4, 5],
                         invertible_at=[8], stretto_offsets=[], inversion_stretto_offsets=[])
    unlisted: dict = _prize(stem="prize_C_39_02", seed=39, subject_degrees=[5, 4, 3, 2, 1])
    rows: list[dict] = build_rows({"subjects": [both, plain], "prizes": [both, unlisted]})
    assert [(r["name"], r["prize"], r["listed"]) for r in rows] == [
        ("prize_C_37_00", 1, 1), ("subject_C_38_01", 0, 1), ("prize_C_39_02", 1, 0)], rows


def check_prizeless_frame_indexes_its_listed_rows() -> None:
    """A frame whose grail stratum is empty (the 2-bar line frame) still indexes the rows a compose draws."""
    rows: list[dict] = build_rows({"subjects": [_prize(stem="subject_C_37_00")], "prizes": []})
    assert [(r["name"], r["prize"], r["listed"]) for r in rows] == [("subject_C_37_00", 0, 1)]


def check_empty_manifest_yields_header_only(tmp_path: Path) -> None:
    """A manifest with no rows at all is written with the header and no rows, never refused."""
    (tmp_path / PRIZES_MANIFEST).write_text(
        yaml.safe_dump({"frame": {}, "subjects": [], "prizes": []}), "utf-8")
    count: int = write_frame_readme(frame_dir=tmp_path)
    assert count == 0
    lines: list[str] = (tmp_path / README_CSV_NAME).read_text(
        "utf-8").splitlines()
    assert len(lines) == 1 and lines[0].startswith("name,prize,listed,notes,csnotes,")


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
