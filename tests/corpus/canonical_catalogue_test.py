"""Phase 1 -- what the catalogue reader promises about a WELL-FORMED file (ENT E16).

The rejects live next door in canonical_catalogue_reject_test: this module is about the
shape the reader hands the build, that one about every way the file can be wrong. The
seam is real -- these checks read `docs/Tier6_Reference/bach_catalogue.yaml` itself and
would fail on a bad conversion, those construct the fault they name.

Repointed to the nested shape 2026-07-31. `kind` is gone: a record is a work because it
is top-level and a movement because it is nested, and a movement's `ordinal` IS its
position in the work, so (catalog, number, ordinal) joins tMovement with no bridge.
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


def _work(number: str, **over) -> dict:
    record = {"catalog": "BWV", "number": number, "title": "Prelude",
              "section": "keyboard", "genre": "prelude", "key": "C major",
              "scoring": "Keyboard", "date": "1722"}
    record.update(over)
    return record


def check_a_nested_record_is_a_movement_and_a_top_level_one_a_work(tmp_path) -> None:
    path = _catalogue(tmp_path, [_work("846", movements=[
        {"ordinal": 1, "title": "Prelude", "genre": "prelude"},
        {"ordinal": 2, "title": "Fugue", "genre": "fugue"}])])
    works = parse_catalogue(path).works
    assert len(works) == 1
    assert [(m.ordinal, m.title) for m in works[0].movements] == [
        (1, "Prelude"), (2, "Fugue")]


def check_a_work_with_no_movements_carries_an_empty_tuple(tmp_path) -> None:
    """Most works have no movement records. Absence must read as absence, not as a
    work whose movements were lost somewhere in the reader."""
    works = parse_catalogue(_catalogue(tmp_path, [_work("846")])).works
    assert works[0].movements == ()


def check_a_numeric_number_is_coerced_not_crashed(tmp_path) -> None:
    """YAML will happily read `number: 1027` as an int. External data is assumed faulty,
    so it is coerced to text rather than crashing the build."""
    path = _catalogue(tmp_path, [{"catalog": "BWV", "number": 1027,
                                  "section": "chamber", "title": "Sonata"}])
    assert parse_catalogue(path).works[0].catalog_number == "1027"


def check_an_untitled_work_is_a_real_answer(tmp_path) -> None:
    """33 Anhang works state a number and nothing else. An empty title is what the
    catalogue says, and inventing one from the section would launder a guess (E15)."""
    path = _catalogue(tmp_path, [{"catalog": "BWV Anh", "number": "10",
                                  "section": "fragment"}])
    work = parse_catalogue(path).works[0]
    assert work.title == "" and work.genre == "" and work.work_key is None


def check_real_catalogue_parses_to_the_measured_shape() -> None:
    """The shipped file's shape, pinned so a conversion or an authoring pass cannot lose
    records in silence. These three numbers GROW as movements are authored and must be
    updated deliberately in the same commit -- a failure here is either real loss or an
    un-recorded pass, and both need a person. Last moved 2026-08-02 by the movement-genre
    pass (162/356 -> 290/730), then 2026-08-03 by the straggler pass (290/730 -> 294/799):
    BWV 838 +2 and BWV 563 +2 (both newly enumerated), BWV 988 +31 to a COMPLETE 1..32,
    BWV 1080 +20 as a deliberately SPARSE 1..16 / 21..24 -- see #0274's resolution for why
    the two big works take opposite decisions -- and BWV 1087 +14, newly enumerated because
    #0275 gave that work its movements at all. Moved 2026-09-17 by the cello-suite split
    (#0461, 294/799 -> 299/834): BWV 1008-1012 +7 each, newly enumerated, so their split
    sources carry genre and a per-movement key (Menuet II of 1008 and Bourree II of 1009 differ
    in mode from their suite). The 2026-11-22 genre review added eight records
    (307/842), including the title-only combined span of BWV 582."""
    works = parse_catalogue(_CATALOGUE).works
    movements = sum(len(w.movements) for w in works)
    enumerated = sum(1 for w in works if w.movements)
    assert len(works) == 1497, len(works)
    assert movements == 842, movements
    assert enumerated == 307, enumerated


def check_real_catalogue_holds_exactly_two_catalogues() -> None:
    """`catalog` is half of a work's identity (E1), so a third value appearing is a
    conversion that invented a catalogue rather than a work."""
    assert {w.catalog for w in parse_catalogue(_CATALOGUE).works} == {"BWV", "BWV Anh"}


def check_real_catalogue_carries_section_everywhere() -> None:
    works = parse_catalogue(_CATALOGUE).works
    blank = [w.catalog_number for w in works if not w.section]
    assert not blank, f"{len(blank)} works carry no section, e.g. {blank[:8]}"


def check_real_catalogue_movement_ordinals_are_positions_in_the_work() -> None:
    """BWV 807 is the case that mislabelled four movements when ordinal meant anything
    else: the English Suite has EIGHT movements, and the Gigue is the eighth."""
    works = {(w.catalog, w.catalog_number): w for w in parse_catalogue(_CATALOGUE).works}
    suite = works[("BWV", "807")]
    assert [m.ordinal for m in suite.movements] == [1, 2, 3, 4, 5, 6, 7, 8]
    assert suite.movements[7].title == "Gigue"
    assert suite.movements[5].title.startswith("Bourree")


def check_christmas_oratorio_parts_are_works_not_movements() -> None:
    """A part is a group of movements. BWV 248's movement list is the continuous 1-64
    numbering, so folding the parts into it would collide -- they are works."""
    works = {(w.catalog, w.catalog_number): w for w in parse_catalogue(_CATALOGUE).works}
    assert ("BWV", "248I") in works and ("BWV", "248VI") in works
    ordinals = [m.ordinal for m in works[("BWV", "248")].movements]
    assert min(ordinals) >= 5 and max(ordinals) <= 64


def check_works_present_only_as_movement_rows_have_gained_their_parent() -> None:
    """The corpus holds the only copies of BWV 541 and 545, and every one of their files
    was refused as unidentified while the catalogue named them only inside a movement
    key. The entity model requires the parent, so the parent exists."""
    numbers = {w.catalog_number for w in parse_catalogue(_CATALOGUE).works
               if w.catalog == "BWV"}
    assert {"541", "545", "706", "897", "872a", "299", "145"} <= numbers
    assert not [n for n in range(1, 1129) if str(n) not in numbers]


def check_populate_writes_one_work_row_per_catalogue_key(tmp_path) -> None:
    """The reader's one-record-per-key promise is what lets phase 1 insert plainly. It
    used to INSERT OR IGNORE and count a surplus, which meant a duplicated key lost a
    work in silence; now the catalogue cannot hold one."""
    path = _catalogue(tmp_path, [_work("846"), _work("846a"), _work("847")])
    conn = fresh_db()
    assert populate_works(conn, catalogue_path=path) == 3
    assert [r[0] for r in conn.execute(
        "SELECT catalog_number FROM tWork ORDER BY catalog_number")] == [
            "846", "846a", "847"]


def check_populate_refuses_a_second_run(tmp_path) -> None:
    conn = fresh_db()
    populate_works(conn, catalogue_path=_catalogue(tmp_path, [_work("846")]))
    with pytest.raises(AssertionError, match="already holds"):
        populate_works(conn, catalogue_path=_catalogue(tmp_path, [_work("846")]))


def check_a_letter_key_with_no_work_folds_to_its_integer(tmp_path) -> None:
    """'957v' and '1074i' are the filename's letters, not the catalogue's. Refusing the
    file over one would lose music the catalogue does name."""
    conn = fresh_db()
    populate_works(conn, catalogue_path=_catalogue(tmp_path, [_work("1074")]))
    folded = resolve_work(conn, catalog="BWV", number="1074", letter="i")
    assert folded.kind == "letter_fold" and "folded" in folded.note
    assert resolve_work(conn, catalog="BWV", number="1074", letter="").kind == "exact"
    assert resolve_work(conn, catalog="BWV", number="9999", letter="").work_id is None


def check_only_a_movement_states_a_metre() -> None:
    """A work-level kern field is an AGGREGATE over every digitised movement of the BWV
    and must never be read as a metre (E13). It is not on CatalogueWork at all, so the
    mistake is not available; a movement's own time_sig is."""
    works = parse_catalogue(_CATALOGUE).works
    assert not hasattr(works[0], "time_sig")
    stated = [m for w in works for m in w.movements if m.time_sig]
    assert len(stated) == 156, len(stated)
