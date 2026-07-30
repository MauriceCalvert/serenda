"""Phase 1 -- the catalogue reader and work resolution (population design S1a).

Split from canonical_identify_test at M008: this module is about `bach_catalogue.md`
and tWork, the other about filenames. The catalogue is external data and therefore
assumed faulty -- every check here pins what happens to a row the file gets wrong.
"""
from __future__ import annotations

import os

import pytest

from canonical_fixture import fresh_db
from corpus.tools.canonical.catalogue_parse import parse_catalogue
from corpus.tools.canonical.work_identify import populate_works, resolve_work

_HERE = os.path.dirname(os.path.abspath(__file__))
_CATALOGUE = os.path.normpath(os.path.join(
    _HERE, "..", "..", "docs", "Tier6_Reference", "bach_catalogue.md"))

_HEADER = ("| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | "
           "Score keys | Score source | DB ids |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|\n")


def _catalogue(tmp_path, rows: str) -> str:
    path = str(tmp_path / "cat.md")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(_HEADER + rows)
    return path


def check_only_work_rows_become_works(tmp_path) -> None:
    path = _catalogue(tmp_path, (
        "| 846 | work | 1722 | Prelude and Fugue | C major | Kbd | | | | | 1 |\n"
        "| 846/1 | movement | 1722 | Prelude | C major | Kbd | | | | | 1 |\n"
        "| 232I | section | 1749 | Kyrie | B minor | SATB | | | | | |\n"))
    parse = parse_catalogue(path)
    assert [w.catalog_number for w in parse.works] == ["846"]


def check_letter_and_version_are_different_mechanisms(tmp_path) -> None:
    path = _catalogue(tmp_path, (
        "| 846a | work | 1720 | Prelude | C major | Kbd | | | | | |\n"
        "| 4.1 | work | 1707 | Cantata | E minor | SATB | | | | | |\n"
        "| 4.2 | work | 1724 | Cantata | E minor | SATB | | | | | |\n"))
    works = parse_catalogue(path).works
    assert [(w.catalog_number, w.variant) for w in works] == [
        ("846a", ""), ("4", ".1"), ("4", ".2")]


def check_unparseable_bwv_cells_are_counted_not_guessed(tmp_path) -> None:
    path = _catalogue(tmp_path, (
        "| 846 | work | 1722 | Prelude | C | Kbd | | | | | |\n"
        "| 161, v2 | work | 1716 | Cantata | C | SATB | | | | | |\n"
        "| 248I..VIa | work | 1734 | Oratorio | D | SATB | | | | | |\n"))
    parse = parse_catalogue(path)
    assert len(parse.works) == 1
    assert len(parse.unparseable_rows) == 2


def check_colliding_keys_keep_the_first_row(tmp_path) -> None:
    path = _catalogue(tmp_path, (
        "| 812 | work | 1722 | French Suite (AMN copy) | D minor | Kbd | | | | | |\n"
        "| 812 | work | 1725 | French Suite (Version B) | D minor | Kbd | | | | | |\n"))
    conn = fresh_db()
    assert populate_works(conn, catalogue_path=path) == 1
    assert conn.execute("SELECT title FROM tWork").fetchone()[0].endswith(
        "(AMN copy)")


def check_populate_refuses_a_second_run(tmp_path) -> None:
    path = _catalogue(tmp_path,
                      "| 846 | work | 1722 | Prelude | C | Kbd | | | | | |\n")
    conn = fresh_db()
    populate_works(conn, catalogue_path=path)
    with pytest.raises(AssertionError, match="already holds"):
        populate_works(conn, catalogue_path=path)


def check_real_catalogue_parses_to_the_measured_shape() -> None:
    parse = parse_catalogue(_CATALOGUE)
    assert len(parse.works) > 1300
    assert not parse.unparseable_rows or len(parse.unparseable_rows) < 50


def check_letter_key_folds_to_its_integer_work(tmp_path) -> None:
    path = _catalogue(tmp_path,
                      "| 1074 | work | 1727 | Canon | G | Kbd | | | | | |\n")
    conn = fresh_db()
    populate_works(conn, catalogue_path=path)
    folded = resolve_work(conn, number="1074", letter="i")
    assert folded.kind == "letter_fold"
    assert "folded" in folded.note
    assert resolve_work(conn, number="9999", letter="").work_id is None
