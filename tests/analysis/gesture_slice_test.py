"""The gesture leg must mine the SLICE, not the corpus (#0228).

Phase 7 used to call `load_region(db_path)` and `mine_composer(db_path, slice_name)`.
Neither takes a filter: both open the DB and iterate every two-voice unit in it. The
slice reached the miner as its `composer` argument -- a naming label -- so a
four-movement slice emitted the whole corpus's 247-piece grammar into the slice's own run
directory, under the slice's own name, beside files that really were the slice's.

Every check here builds a corpus STRICTLY LARGER than the slice it asks for, which is the
shape the finding names: on the old code the mined count equalled the corpus, so each of
these fails; after the fix it equals the slice.
"""
from __future__ import annotations

import os

import pytest

from analysis.gesture.gesture_mine import mine_composer
from analysis.gesture.gesture_regions import (load_region, piece_notes, piece_tonics,
                                              restrict)
from analysis.io.corpus_reader import open_ro
from tests.analysis.analysis_slice_fixture import MovementSpec, build, build_file

_CORPUS = (1, 2, 3)          # three clean two-voice movements
_SLICE = (1, 2)              # the two a caller asked for
_NOTES = 40                  # over melody_bass's 30-melody / 20-bass floor


def _specs() -> tuple[MovementSpec, ...]:
    return tuple(MovementSpec(movement=m, actuators=2, notes=_NOTES) for m in _CORPUS)


def _db(tmp_path) -> str:
    return build_file(os.path.join(str(tmp_path), "fixture.db"), *_specs())


def check_the_corpus_is_strictly_larger_than_the_slice() -> None:
    """The premise. A fixture whose corpus equals its slice could not tell the two
    apart, so it would pass against the unfiltered code and prove nothing."""
    assert len(_CORPUS) > len(_SLICE)
    conn = build(*_specs())
    assert set(piece_tonics(conn)) == set(_CORPUS)


def check_tonics_honour_the_slice() -> None:
    conn = build(*_specs())
    assert set(piece_tonics(conn, movements=_SLICE)) == set(_SLICE)


def check_notes_honour_the_slice() -> None:
    conn = build(*_specs())
    assert set(piece_notes(conn, movements=_SLICE)) == set(_SLICE)


def check_the_region_is_the_slices(tmp_path) -> None:
    """REJECT fixture: 3 vectors on the old code, 2 on the new."""
    path = _db(tmp_path)
    assert len(load_region(path)) == len(_CORPUS)
    assert len(load_region(path, movements=_SLICE)) == len(_SLICE)


def check_the_mined_grammar_is_the_slices(tmp_path) -> None:
    """REJECT fixture: the mined piece count must equal the SLICE size, not the
    corpus's. This is the assertion the finding names."""
    path = _db(tmp_path)
    whole = mine_composer(path, "bach")
    assert whole["pieces"] == len(_CORPUS), whole["pieces"]
    sliced = mine_composer(path, "allemande", movements=_SLICE)
    assert sliced["pieces"] == len(_SLICE), sliced["pieces"]


def check_the_label_and_the_filter_are_separate(tmp_path) -> None:
    """The bug was the two being ONE argument. The emitted name must come from the
    label and the content from the filter, so a mislabelled mine is impossible."""
    mined = mine_composer(_db(tmp_path), "allemande", movements=(_CORPUS[0],))
    assert mined["composer"] == "allemande"
    assert mined["pieces"] == 1


def check_a_slice_with_no_two_voice_movement_is_a_reported_zero(tmp_path) -> None:
    """A narrow slice may legitimately hold nothing minable -- that is an answer, not a
    failure. The whole-corpus assert must not fire for it."""
    path = build_file(os.path.join(str(tmp_path), "thin.db"),
                      MovementSpec(movement=1, actuators=2, notes=_NOTES),
                      MovementSpec(movement=2, actuators=1, notes=_NOTES))
    assert mine_composer(path, "thin", movements=(2,))["pieces"] == 0


def check_a_whole_corpus_with_nothing_minable_still_throws(tmp_path) -> None:
    """The other direction: the assert is RELAXED for a slice, not removed. A corpus in
    which nothing reduces is a broken corpus and must stay loud."""
    path = build_file(os.path.join(str(tmp_path), "broken.db"),
                      MovementSpec(movement=1, actuators=1, notes=_NOTES))
    with pytest.raises(AssertionError, match="no clean two-voice pieces"):
        mine_composer(path, "broken")


def check_restrict_refuses_an_empty_movement_set() -> None:
    """REJECT fixture for the filter itself: `None` means the whole corpus and an empty
    tuple means nothing, so the two must not be confused into a silent zero."""
    untouched = restrict("SELECT 1 WHERE 1 = 1", column="ID", movements=None)
    assert untouched == "SELECT 1 WHERE 1 = 1"
    with pytest.raises(AssertionError, match="EMPTY movement set"):
        restrict("SELECT 1 WHERE 1 = 1", column="ID", movements=())


def check_the_slice_read_reaches_the_database_not_a_post_filter(tmp_path) -> None:
    """The restriction must be IN the SQL. A post-fetch filter would give the same
    counts while pulling the whole corpus across for a two-movement slice."""
    conn = open_ro(_db(tmp_path))
    sql = restrict("SELECT ID FROM tMovement WHERE 1 = 1", column="ID", movements=_SLICE)
    assert "IN (1, 2)" in sql, sql
    assert {int(r[0]) for r in conn.execute(sql)} == set(_SLICE)
