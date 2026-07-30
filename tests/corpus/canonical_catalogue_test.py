"""Phase 1 -- the catalogue reader and work resolution (population design S1a).

Split from canonical_identify_test at M008: this module is about
`bach_catalogue.yaml` and tWork, the other about filenames. The catalogue is external
data and therefore assumed faulty -- every check here pins what happens to a record the
file gets wrong.

Repointed from the markdown catalogue 2026-07-30. The contract did not move with the
format: only `kind: work` records create works, and a `bwv` that does not normalise is
counted rather than guessed at.
"""
from __future__ import annotations

import os

import pytest
import yaml

from canonical_fixture import fresh_db
from corpus.tools.canonical.catalogue_parse import parse_catalogue
from corpus.tools.canonical.work_identify import populate_works, resolve_work

_HERE = os.path.dirname(os.path.abspath(__file__))
_CATALOGUE = os.path.normpath(os.path.join(
    _HERE, "..", "..", "docs", "Tier6_Reference", "bach_catalogue.yaml"))


def _catalogue(tmp_path, records: list[dict]) -> str:
    path = str(tmp_path / "cat.yaml")
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(records, handle, sort_keys=False, allow_unicode=True)
    return path


def _work(bwv: str, **over) -> dict:
    record = {"bwv": bwv, "kind": "work", "section": "keyboard", "genre": "prelude",
              "title": "Prelude", "key": "C major", "scoring": "Kbd", "date": "1722"}
    record.update(over)
    return record


def check_only_work_records_become_works(tmp_path) -> None:
    path = _catalogue(tmp_path, [
        _work("846", title="Prelude and Fugue", genre="prelude-and-fugue"),
        _work("846/1", kind="movement"),
        _work("232I", kind="section"),
    ])
    parse = parse_catalogue(path)
    assert [w.catalog_number for w in parse.works] == ["846"]


def check_section_and_genre_are_carried(tmp_path) -> None:
    """The two fields the format change added. Genre may legitimately be EMPTY -- 124 of
    1901 real records state none -- and empty must survive as empty, not become a guess."""
    path = _catalogue(tmp_path, [
        _work("846", section="keyboard", genre="prelude-and-fugue"),
        _work("1079", section="contrapuntal-cycle", genre=""),
    ])
    works = parse_catalogue(path).works
    assert [(w.section, w.genre) for w in works] == [
        ("keyboard", "prelude-and-fugue"), ("contrapuntal-cycle", "")]


def check_letter_and_version_are_different_mechanisms(tmp_path) -> None:
    path = _catalogue(tmp_path, [_work("846a"), _work("4.1"), _work("4.2")])
    works = parse_catalogue(path).works
    assert [(w.catalog_number, w.variant) for w in works] == [
        ("846a", ""), ("4", ".1"), ("4", ".2")]


def check_unparseable_bwv_values_are_counted_not_guessed(tmp_path) -> None:
    """REJECT: a bwv that fits no key. Guessing an integer out of '161, v2' would attach
    a work's sources to whichever number won the guess."""
    path = _catalogue(tmp_path,
                      [_work("846"), _work("161, v2"), _work("248I..VIa")])
    parse = parse_catalogue(path)
    assert len(parse.works) == 1
    assert len(parse.unparseable_rows) == 2


def check_a_numeric_bwv_is_coerced_not_crashed(tmp_path) -> None:
    """REJECT-adjacent: YAML will happily read `bwv: 1027` as an int. External data is
    assumed faulty, so it is coerced to text rather than crashing the build."""
    path = _catalogue(tmp_path, [{"bwv": 1027, "kind": "work", "section": "chamber",
                                  "genre": "sonata", "title": "Sonata"}])
    assert [w.catalog_number for w in parse_catalogue(path).works] == ["1027"]


def check_a_non_list_catalogue_is_rejected(tmp_path) -> None:
    """REJECT: a YAML mapping where a list was meant -- the shape a hand edit can produce."""
    path = str(tmp_path / "cat.yaml")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("works:\n  - bwv: '846'\n")
    with pytest.raises(AssertionError, match="expected a YAML list"):
        parse_catalogue(path)


def check_a_catalogue_with_no_works_is_rejected(tmp_path) -> None:
    """REJECT: every record skipped. Returning zero works would build an empty tWork and
    report success."""
    path = _catalogue(tmp_path, [_work("846/1", kind="movement")])
    with pytest.raises(AssertionError, match="no parseable work records"):
        parse_catalogue(path)


def check_colliding_keys_keep_the_first_record(tmp_path) -> None:
    path = _catalogue(tmp_path, [
        _work("812", title="French Suite (AMN copy)", date="1722"),
        _work("812", title="French Suite (Version B)", date="1725"),
    ])
    conn = fresh_db()
    assert populate_works(conn, catalogue_path=path) == 1
    assert conn.execute("SELECT title FROM tWork").fetchone()[0].endswith("(AMN copy)")


def check_populate_refuses_a_second_run(tmp_path) -> None:
    path = _catalogue(tmp_path, [_work("846")])
    conn = fresh_db()
    populate_works(conn, catalogue_path=path)
    with pytest.raises(AssertionError, match="already holds"):
        populate_works(conn, catalogue_path=path)


def check_real_catalogue_parses_to_the_measured_shape() -> None:
    parse = parse_catalogue(_CATALOGUE)
    assert len(parse.works) > 1300
    assert not parse.unparseable_rows or len(parse.unparseable_rows) < 50


def check_real_catalogue_carries_section_everywhere() -> None:
    """Every record got a section in the conversion; a blank one means a heading was
    added to the file that the migration never mapped."""
    works = parse_catalogue(_CATALOGUE).works
    blank = [w.catalog_number for w in works if not w.section]
    assert not blank, f"{len(blank)} works carry no section, e.g. {blank[:8]}"


def check_letter_key_folds_to_its_integer_work(tmp_path) -> None:
    path = _catalogue(tmp_path, [_work("1074", title="Canon", genre="canon")])
    conn = fresh_db()
    populate_works(conn, catalogue_path=path)
    folded = resolve_work(conn, number="1074", letter="i")
    assert folded.kind == "letter_fold"
    assert "folded" in folded.note
    assert resolve_work(conn, number="9999", letter="").work_id is None
