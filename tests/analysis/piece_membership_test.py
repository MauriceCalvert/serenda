"""Falsifiable tests for the discovery-to-corpus membership gate (E007, #0201).

Piece ids are PORTABLE between bach.db and bach_clean.db: the clean build copies then
deletes, so a survivor keeps its source row id and the five pieces `p3_segment` added took
ids past bach.db's maximum. Measured 2026-07-28 -- 877 shared ids, 877 identical
`sourceFile`, 0 mismatches. That is what makes `--db` safe at all: an id never silently
means a DIFFERENT piece.

What it CAN be is absent, and absence is the whole remaining risk. Ungated, the first
missing piece surfaces downstream as `total_bars`' "missing/bad metre", which is a lie --
the metre is fine, the piece is not in this corpus -- and a caller that skipped instead of
failing would mine a silent subset while reporting success.

Every check here is synthetic (no corpus DB), so they run everywhere rather than skipping.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from analysis.device.extract_type_grammars import build_grammars
from analysis.io.corpus_reader import assert_pieces_present, open_ro


def _corpus(path: Path, ids: list[int]) -> str:
    """A minimal corpus DB: a vPiece carrying just the columns the gate and total_bars read."""
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE vPiece (ID INTEGER PRIMARY KEY, TimeNum INT, TimeDen INT)")
    conn.executemany("INSERT INTO vPiece (ID, TimeNum, TimeDen) VALUES (?, 4, 4)",
                     [(i,) for i in ids])
    conn.commit()
    conn.close()
    return str(path)


def check_present_ids_pass(tmp_path: Path) -> None:
    """Every id resolving is the whole precondition -- the gate must then be silent."""
    conn = open_ro(_corpus(tmp_path / "c.db", [1, 2, 3]))
    assert_pieces_present(conn, [1, 3], db_label="c.db", source="fixture")


def check_absent_id_is_rejected(tmp_path: Path) -> None:
    """REJECT: ids the corpus does not hold. This is the bach_prelude 54->47 case, and
    the message must name the missing pieces rather than merely counting them."""
    conn = open_ro(_corpus(tmp_path / "c.db", [1, 2, 3]))
    with pytest.raises(AssertionError) as e:
        assert_pieces_present(conn, [2, 7, 9], db_label="clean.db", source="fixture")
    msg = str(e.value)
    assert "7" in msg and "9" in msg, f"missing ids not named: {msg}"
    assert "clean.db" in msg, f"target DB not named: {msg}"
    assert "MEMBERSHIP" in msg, f"cause not explained: {msg}"


def check_empty_id_list_is_rejected(tmp_path: Path) -> None:
    """REJECT: an empty join. This is bach_concerto 7->0 -- concerti are exactly what the
    2-to-4-voice filter removes -- and it must fail rather than analyse nothing successfully."""
    conn = open_ro(_corpus(tmp_path / "c.db", [1, 2, 3]))
    with pytest.raises(AssertionError, match="no piece ids"):
        assert_pieces_present(conn, [], db_label="clean.db", source="fixture")


def check_missing_id_list_is_capped(tmp_path: Path) -> None:
    """A wholesale mismatch must stay readable: name the first 12, count the rest."""
    conn = open_ro(_corpus(tmp_path / "c.db", [1]))
    with pytest.raises(AssertionError) as e:
        assert_pieces_present(conn, list(range(100, 140)), db_label="clean.db", source="fixture")
    msg = str(e.value)
    assert "and 28 more" in msg, f"long id list not capped: {msg}"
    assert "139" not in msg, f"capped list leaked the tail: {msg}"


def check_extract_type_grammars_gates_before_mining(tmp_path: Path) -> None:
    """REJECT: a discovery covering a piece the target corpus filtered out.

    Discriminating, not merely raising: ungated, piece 99 reaches `total_bars`, which
    fails with "missing/bad metre". Requiring the MEMBERSHIP wording rejects that path,
    so the check fails if the gate is removed OR moved after the mining loop.
    """
    db = _corpus(tmp_path / "clean.db", [1, 2])
    discovery = tmp_path / "discovery_raw.json"
    discovery.write_text(json.dumps([
        {"piece_id": 1, "mode": "major", "devices": [{"name": "D.imitate", "bars": "1-4"}]},
        {"piece_id": 99, "mode": "minor", "devices": [{"name": "D.imitate", "bars": "1-4"}]},
    ]), encoding="utf-8")
    with pytest.raises(AssertionError) as e:
        build_grammars(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
                       out_dir=tmp_path / "out")
    msg = str(e.value)
    assert "99" in msg and "MEMBERSHIP" in msg, f"gate did not fire first: {msg}"
    assert not (tmp_path / "out").exists(), "grammars were written despite the failed gate"


def check_empty_discovery_is_rejected(tmp_path: Path) -> None:
    """REJECT: an empty discovery would emit zero grammars and report success."""
    db = _corpus(tmp_path / "clean.db", [1])
    discovery = tmp_path / "discovery_raw.json"
    discovery.write_text("[]", encoding="utf-8")
    with pytest.raises(AssertionError, match="no pieces"):
        build_grammars(discovery=discovery, corpus_dir=str(tmp_path), db=Path(db).name,
                       out_dir=tmp_path / "out")
