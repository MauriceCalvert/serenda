"""Phase 1 -- every way bach_catalogue.yaml can be wrong, and the refusal it earns.

One fixture per assertion in `catalogue_parse`, because a validator that has never
failed proves nothing (E008). The reader SKIPS nothing: the old one counted records
whose key would not normalise and carried on, which was quiet loss dressed as
tolerance. The file is generated and checked, so a record this reader cannot understand
is a defect in the file and the build must stop.

Split from canonical_catalogue_test at M008, along a real seam: that module reads the
shipped catalogue and would fail on a bad conversion, this one constructs the fault it
names and never touches the real file.
"""
from __future__ import annotations

import pytest
import yaml

from corpus.tools.canonical.catalogue_parse import parse_catalogue


def _write(tmp_path, records: object) -> str:
    path = str(tmp_path / "cat.yaml")
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump(records, handle, sort_keys=False, allow_unicode=True)
    return path


def _work(number: str = "846", **over) -> dict:
    record = {"catalog": "BWV", "number": number, "title": "Prelude and Fugue",
              "section": "keyboard"}
    record.update(over)
    return record


def check_a_missing_file_is_named(tmp_path) -> None:
    with pytest.raises(AssertionError, match="catalogue not found"):
        parse_catalogue(str(tmp_path / "absent.yaml"))


def check_a_mapping_where_a_list_was_meant_is_rejected(tmp_path) -> None:
    """The shape a hand edit produces: wrapping the list in a `works:` key."""
    path = _write(tmp_path, {"works": [_work()]})
    with pytest.raises(AssertionError, match="expected a YAML list"):
        parse_catalogue(path)


def check_an_empty_catalogue_is_rejected(tmp_path) -> None:
    """Zero works would build an empty tWork and report success."""
    with pytest.raises(AssertionError, match="holds no works"):
        parse_catalogue(_write(tmp_path, []))


def check_a_record_that_is_not_a_mapping_is_rejected(tmp_path) -> None:
    with pytest.raises(AssertionError, match="record 2 is a str, not a mapping"):
        parse_catalogue(_write(tmp_path, [_work(), "BWV 847"]))


def check_an_unknown_work_field_is_rejected(tmp_path) -> None:
    """A misspelling is the failure mode: `scoreing:` would be dropped in silence, and
    a field the reader drops is a field the build loses."""
    path = _write(tmp_path, [_work(scoreing="Keyboard")])
    with pytest.raises(AssertionError, match="unknown field.*scoreing"):
        parse_catalogue(path)


def check_an_unknown_movement_field_is_rejected(tmp_path) -> None:
    path = _write(tmp_path, [_work(movements=[
        {"ordinal": 1, "title": "Prelude", "tempo": "allegro"}])])
    with pytest.raises(AssertionError, match="unknown field.*tempo"):
        parse_catalogue(path)


def check_a_work_level_metre_field_is_rejected_on_a_movement(tmp_path) -> None:
    """The aggregate names exist so the two cannot be confused (E13). Writing one on a
    movement is exactly the confusion the suffix was introduced to prevent."""
    path = _write(tmp_path, [_work(movements=[
        {"ordinal": 1, "title": "Prelude", "time_sig_aggregate": "3/4; 4/4"}])])
    with pytest.raises(AssertionError, match="unknown field.*time_sig_aggregate"):
        parse_catalogue(path)


def check_a_number_that_is_not_a_catalogue_number_is_rejected(tmp_path) -> None:
    """'161, v2' and '248I..VIa' were real keys in the flat file. Guessing an integer
    out of either attaches a work's sources to whichever number won the guess."""
    for bad in ("161, v2", "248I..VIa", "deest", ""):
        path = _write(tmp_path, [_work(number=bad)])
        with pytest.raises(AssertionError, match="catalogue number is digits"):
            parse_catalogue(path)


def check_a_work_with_no_catalog_is_rejected(tmp_path) -> None:
    record = _work()
    del record["catalog"]
    with pytest.raises(AssertionError, match="states no catalog"):
        parse_catalogue(_write(tmp_path, [record]))


def check_a_work_with_no_section_is_rejected(tmp_path) -> None:
    record = _work()
    del record["section"]
    with pytest.raises(AssertionError, match="states no section"):
        parse_catalogue(_write(tmp_path, [record]))


def check_a_non_integer_ordinal_is_rejected(tmp_path) -> None:
    """'145/a' and '246/40a' are sub-movement letters (POP D3 residue). An ordinal that
    is not the movement's position in the work cannot key a movement."""
    path = _write(tmp_path, [_work(movements=[{"ordinal": "1a", "title": "Prelude"}])])
    with pytest.raises(AssertionError, match="must be an integer >= 1"):
        parse_catalogue(path)


def check_a_zero_ordinal_is_rejected(tmp_path) -> None:
    path = _write(tmp_path, [_work(movements=[{"ordinal": 0, "title": "Prelude"}])])
    with pytest.raises(AssertionError, match="must be an integer >= 1"):
        parse_catalogue(path)


def check_a_movement_that_states_only_its_ordinal_is_rejected(tmp_path) -> None:
    path = _write(tmp_path, [_work(movements=[{"ordinal": 3}])])
    with pytest.raises(AssertionError, match="states nothing but its ordinal"):
        parse_catalogue(path)


def check_a_movement_that_is_not_a_mapping_is_rejected(tmp_path) -> None:
    path = _write(tmp_path, [_work(movements=["Prelude"])])
    with pytest.raises(AssertionError, match="a movement is a str, not a mapping"):
        parse_catalogue(path)


def check_repeated_ordinals_within_one_work_are_rejected(tmp_path) -> None:
    """UNIQUE (movement, ordinal) is a real constraint; a file that breaks it would fail
    the build far from the record that caused it."""
    path = _write(tmp_path, [_work(movements=[
        {"ordinal": 6, "title": "Gigue"}, {"ordinal": 6, "title": "Bourree"}])])
    with pytest.raises(AssertionError, match="movement ordinals repeat"):
        parse_catalogue(path)


def check_a_repeated_work_key_is_rejected(tmp_path) -> None:
    """catalog + number is a work's whole identity (E1), so two records under one key
    are two records claiming to be one work."""
    path = _write(tmp_path, [_work("812", title="French Suite (AMN copy)"),
                             _work("812", title="French Suite (Version B)")])
    with pytest.raises(AssertionError, match="work key.*appear twice"):
        parse_catalogue(path)


def check_the_same_number_under_two_catalogues_is_not_a_duplicate(tmp_path) -> None:
    """The mirror of the check above: BWV 113 and BWV Anh 113 are different works, and
    a duplicate rule keyed on the number alone would refuse a legitimate file."""
    path = _write(tmp_path, [_work("113"), _work("113", catalog="BWV Anh")])
    assert len(parse_catalogue(path).works) == 2
