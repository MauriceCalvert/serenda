"""tools/research/nvoice_note_delta: the S1 delta classifier over two hand-written compose folders.

Every folder is written here (tmp_path), in the composed `.note` format the driver writes (the header row, one note
per row), so nothing is composed. Falsifiers (E007): an UNLISTED delta, a LISTED cell that did not change, a piece in
one folder only and a listed piece in neither each FAIL (the CLI exits 1); a malformed listed file and a `.note` row
without its bar or track are REFUSED.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_note_delta as delta  # noqa: E402

HEADER = "offset,midi,duration,track,bar,beat,pitch"
BASE = ["0,64,0.0625,0,1,1.00,E4", "0,48,0.25,1,1,1.00,C3", "1,62,0.0625,0,2,1.00,D4", "1,47,0.25,1,2,1.00,B2"]
MOVED = [*BASE[:2], "1,74,0.0625,0,2,1.00,D5", BASE[3]]   # bar 2, track 0: D4 up an octave
PIECE = "fixture_C_1"


def _folder(root: Path, name: str, rows: list[str] | None, *, brief: Sequence[str] = (),
            trace: Sequence[str] = ()) -> Path:
    folder = root / name
    folder.mkdir()
    if rows is not None:
        (folder / f"{PIECE}.note").write_text("\n".join([HEADER, *rows]) + "\n", encoding="utf-8")
    (folder / f"{PIECE}.brief").write_text("\n".join(brief) + "\n", encoding="utf-8")
    (folder / f"{PIECE}.trace").write_text("\n".join(trace) + "\n", encoding="utf-8")
    return folder


def _listed(root: Path, pieces: object) -> Path:
    path = root / "listed.yaml"
    path.write_text(yaml.safe_dump({"schema": delta.LISTED_SCHEMA, "version": delta.LISTED_VERSION,
                                    "pieces": pieces}), encoding="utf-8")
    return path


def _one(before: Path, after: Path, listed: dict[str, set[tuple[int, int]]] | None = None) -> dict[str, object]:
    (piece,) = delta.classify(before=before, after=after, listed=listed or {})
    return piece


def check_identical_folders_pass(tmp_path: Path) -> None:
    piece = _one(_folder(tmp_path, "a", BASE), _folder(tmp_path, "b", BASE))
    assert (piece["verdict"], piece["changed"]) == (delta.IDENTICAL, [])
    assert delta.failures([piece]) == []


def check_a_listed_change_passes(tmp_path: Path) -> None:
    piece = _one(_folder(tmp_path, "a", BASE), _folder(tmp_path, "b", MOVED), {PIECE: {(2, 0)}})
    assert (piece["verdict"], piece["changed"], piece["unlisted"]) == (delta.LISTED, [[2, 0, 1]], [])
    assert delta.failures([piece]) == []


def check_an_unlisted_delta_fails(tmp_path: Path) -> None:
    piece = _one(_folder(tmp_path, "a", BASE), _folder(tmp_path, "b", MOVED), {PIECE: {(2, 1)}})
    assert (piece["verdict"], piece["unlisted"]) == (delta.UNLISTED, [[2, 0]])
    assert delta.failures([piece]) == [f"{PIECE}: {delta.UNLISTED}"]


def check_a_listed_bar_that_did_not_change_fails(tmp_path: Path) -> None:
    piece = _one(_folder(tmp_path, "a", BASE), _folder(tmp_path, "b", MOVED), {PIECE: {(2, 0), (1, 1)}})
    assert (piece["verdict"], piece["listed_unchanged"]) == (delta.LISTED_UNCHANGED, [[1, 1]])
    assert delta.failures([piece]) == [f"{PIECE}: {delta.LISTED_UNCHANGED}"]


def check_a_piece_in_one_folder_only_or_a_listed_piece_in_neither_fails(tmp_path: Path) -> None:
    piece = _one(_folder(tmp_path, "a", BASE), _folder(tmp_path, "b", None))
    assert piece["verdict"] == delta.MISSING
    pieces = delta.classify(before=_folder(tmp_path, "c", BASE), after=_folder(tmp_path, "d", BASE),
                            listed={"no_such_piece": {(1, 0)}})
    assert [(p["piece"], p["verdict"]) for p in pieces] == [(PIECE, delta.IDENTICAL), ("no_such_piece", delta.MISSING)]


def check_the_brief_and_trace_deltas_are_reported_and_never_judged(tmp_path: Path) -> None:
    tee, rule = chr(0x251C), chr(0x2500)
    before = _folder(tmp_path, "a", BASE, brief=["genre: g", "texture: x"],
                     trace=["R1 Register frame [script]: a", f"{tee}{rule} b3  F.subject bass-led", "R4 Ladder rung 1: 0"])
    after = _folder(tmp_path, "b", BASE, brief=["genre: g", "texture: y"],
                    trace=["R1 Register frame [script]: b", f"{tee}{rule} b3  F.subject bass-led"])
    piece = _one(before, after)
    assert piece["verdict"] == delta.IDENTICAL, "a non-note delta never decides the verdict"
    assert piece["brief"] == {"removed": ["texture: x"], "added": ["texture: y"]}
    assert piece["trace"] == {"R1": {"removed": 1, "added": 1}, "R4": {"removed": 1, "added": 0}}


def check_the_cli_exits_one_on_a_failure_and_zero_otherwise(tmp_path: Path) -> None:
    before, after = _folder(tmp_path, "a", BASE), _folder(tmp_path, "b", MOVED)
    out = tmp_path / "report.yaml"
    assert delta.main(["--before", str(before), "--after", str(after), "--out", str(out)]) == 1
    assert yaml.safe_load(out.read_text(encoding="utf-8"))[0]["verdict"] == delta.UNLISTED
    listed = _listed(tmp_path, {PIECE: [[2, 0]]})
    assert delta.main(["--before", str(before), "--after", str(after), "--listed", str(listed)]) == 0


@pytest.mark.parametrize("pieces", [{PIECE: [[2]]}, {PIECE: [["2", 0]]}, {PIECE: [[2, -1]]}, {PIECE: (2, 0)}])
def check_a_malformed_listed_cell_is_refused(tmp_path: Path, pieces: object) -> None:
    with pytest.raises(AssertionError, match="not \\[\\[bar, track\\]"):
        delta.load_listed(_listed(tmp_path, pieces))


def check_a_listed_file_with_a_stray_key_or_schema_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "listed.yaml"
    path.write_text(yaml.safe_dump({"schema": delta.LISTED_SCHEMA, "version": delta.LISTED_VERSION, "pieces": {},
                                    "extra": 1}), encoding="utf-8")
    with pytest.raises(AssertionError, match="must be exactly"):
        delta.load_listed(path)
    path.write_text(yaml.safe_dump({"schema": "other", "version": delta.LISTED_VERSION, "pieces": {}}),
                    encoding="utf-8")
    with pytest.raises(AssertionError, match="must be exactly"):
        delta.load_listed(path)


def check_a_note_row_without_its_bar_is_refused(tmp_path: Path) -> None:
    folder = _folder(tmp_path, "a", ["0,64,0.0625,0,,1.00,E4"])
    with pytest.raises(AssertionError, match="not a composed .note"):
        delta.note_cells(folder / f"{PIECE}.note")
