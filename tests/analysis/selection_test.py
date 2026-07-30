"""Falsifiable checks for canonical movement selection (E007, spec S13).

The six legacy work-sets died because two of them pinned RAW PIECE IDS into bach.db, and
ids do not survive a rebuild (S13). So the property that matters here is not "the filter
filters" but "selection is addressed by CATALOGUE, and an empty result is an error rather
than a silently successful analysis of nothing".

The dedup tiebreak the legacy work-sets carried is deliberately absent: `vMovement`
exposes one canonical encoding per movement already. `check_no_duplicate_encodings`
asserts that absence is safe rather than assumed.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from analysis.io.corpus_reader import open_ro
from analysis.io.selection import DEFAULT_DB, Slice, select_movements

# (ID, catalog, catalog_number, ordinal) -- a two-work corpus, one work with two movements.
_ROWS = ((10, "BWV", 846, 1), (11, "BWV", 846, 2), (12, "BWV", 847, 1), (13, "TWV", 33, 1))


def _corpus(path: Path, rows: tuple[tuple[int, str, int, int], ...] = _ROWS) -> str:
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, catalog TEXT, "
                 "catalog_number INT, ordinal INT)")
    conn.executemany("INSERT INTO tMovement VALUES (?, ?, ?, ?)", rows)
    conn.execute("CREATE VIEW vMovement AS SELECT * FROM tMovement")
    conn.commit()
    conn.close()
    return str(path)


def check_default_db_is_canonical() -> None:
    """The default corpus must be the LIVE one. bach.db is retired read-only and its ids
    are dead, so defaulting there would hand every tool a corpus it may not regenerate."""
    assert DEFAULT_DB == "canonical.db"


def check_empty_slice_takes_everything(tmp_path: Path) -> None:
    """No filter means the whole canonical corpus, in catalogue order."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="all"))) == [10, 11, 12, 13]


def check_catalogue_filter_selects_by_name_not_id(tmp_path: Path) -> None:
    """Selection addresses the catalogue, which survives a rebuild; raw ids do not."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="bwv", catalog="BWV"))
    assert list(got) == [10, 11, 12], got


def check_number_and_ordinal_narrow_together(tmp_path: Path) -> None:
    """A work's single movement: catalogue + number + ordinal, ANDed."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    got = select_movements(conn, Slice(name="p1", catalog="BWV", numbers=(846,),
                                       ordinals=(1,)))
    assert list(got) == [10], got


def check_index_maps_to_itself(tmp_path: Path) -> None:
    """The `{index -> id}` shape the work-set API returned is preserved, so consumers
    that index by a stable key keep working."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert select_movements(conn, Slice(name="x", catalog="TWV")) == {13: 13}


def check_limit_caps_after_ordering(tmp_path: Path) -> None:
    """A smoke-run cap must be deterministic, so it applies AFTER the catalogue order."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    assert list(select_movements(conn, Slice(name="two", limit=2))) == [10, 11]


def check_empty_result_is_rejected(tmp_path: Path) -> None:
    """REJECT: a slice matching nothing. This is the bach_concerto 7->0 failure mode --
    it must fail rather than analyse nothing and report success."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError) as e:
        select_movements(conn, Slice(name="nope", catalog="HWV"))
    assert "no canonical movement matches" in str(e.value), str(e.value)


def check_misspelt_catalogue_is_rejected(tmp_path: Path) -> None:
    """REJECT: the realistic typo. `bwv` is not `BWV`, and silently returning nothing
    would look identical to a corpus that genuinely lacks the works."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError, match="catalogue spelling"):
        select_movements(conn, Slice(name="typo", catalog="bwv"))


def check_negative_limit_is_rejected(tmp_path: Path) -> None:
    """REJECT: a negative cap. Python would slice from the END and quietly analyse the
    wrong movements."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    with pytest.raises(AssertionError, match="limit must be"):
        select_movements(conn, Slice(name="bad", limit=-1))


def check_no_duplicate_encodings(tmp_path: Path) -> None:
    """The deleted tiebreak's precondition, asserted rather than assumed: vMovement holds
    ONE row per (catalog, number, ordinal). If a future corpus broke that, selection would
    silently return two encodings of one movement and the dedup would be needed again."""
    conn = open_ro(_corpus(tmp_path / "canonical.db"))
    chosen = select_movements(conn, Slice(name="all"))
    keys = conn.execute("SELECT catalog, catalog_number, ordinal FROM vMovement "
                        "WHERE ID IN (%s)" % ",".join(str(i) for i in chosen)).fetchall()
    assert len(set(keys)) == len(chosen), f"duplicate movement keys in selection: {keys}"
