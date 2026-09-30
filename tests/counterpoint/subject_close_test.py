# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The library's close draws (counterpoint.subject_endings: read_close, CloseTable, close_approaches,
close_value_pairs; subject_quality_first.md addendum A5) over FIXTURE tables: the unison measured and never
offered, the value pairs restricted to what the caller admits, and every malformed table the loader must refuse.
The committed checks are relations the library relies on, never past output (E008)."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import MINED_DIR, NOTE_VALUE_IRREGULAR
from counterpoint.subject_endings import close_approaches, close_value_pairs, read_close, read_endings

_E, _Q, _H = Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)


def _close() -> dict[str, object]:
    """Ten closes: by step down (a tone and a semitone) and up, a fourth up, and two unisons (a repeat and a
    same-letter chromatic pair); an 8th or a crotchet into a crotchet or a minim, one irregular lead."""
    return {"subjects": 10, "skipped": {},
            "approach": {-1: {-2: 3, -1: 1}, 0: {0: 1, 1: 1}, 1: {1: 2, 2: 0}, 3: {5: 2}},
            "values": {"1/8": {"1/4": 5, "1/2": 0}, "1/4": {"1/4": 2, "1/2": 2}, NOTE_VALUE_IRREGULAR: {"1/4": 1}}}


def _write(path: Path, close: object) -> Path:
    path.write_text(yaml.safe_dump({"meta": {}, "spin": {}, "close": close}), encoding="utf-8")
    return path


# ---- what the table offers ----

def check_every_approach_but_the_unison_is_offered_with_its_count(tmp_path: Path) -> None:
    """MUST-REJECT: the unison is measured (both of its forms) and never offered; a zero count is not offered."""
    table = read_close(_write(tmp_path / "t.yaml", _close()))
    assert table.approach[0] == {0: 1, 1: 1}
    assert table.approaches() == {(-1, -2): 3, (-1, -1): 1, (1, 1): 2, (3, 5): 2}
    assert list(table.approaches()) == sorted(table.approaches())


def check_value_pairs_are_restricted_to_the_admitted_values_the_irregular_never(tmp_path: Path) -> None:
    table = read_close(_write(tmp_path / "t.yaml", _close()))
    assert table.value_pairs({_E, _Q, _H}) == {(_E, _Q): 5, (_Q, _Q): 2, (_Q, _H): 2}
    assert table.value_pairs([_Q]) == {(_Q, _Q): 2}
    assert table.value_pairs([_E, _H]) == {}                # Bach closed with none of them: the caller refuses
    assert list(table.value_pairs({_H, _Q, _E})) == sorted(table.value_pairs({_E, _Q, _H}))


def check_an_empty_or_foreign_admissible_set_is_refused(tmp_path: Path) -> None:
    table = read_close(_write(tmp_path / "t.yaml", _close()))
    for admissible in ([], [0.25], [Fraction(0)], [Fraction(-1, 4)], ["1/4"], [_Q, "1/8"]):
        with pytest.raises(AssertionError, match="positive whole-note Fractions"):
            table.value_pairs(admissible)


# ---- MUST-REJECT: a malformed table ----

def check_a_table_without_the_section_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "subject_spin.yaml"
    path.write_text(yaml.safe_dump({"meta": {}, "spin": {}}), encoding="utf-8")
    with pytest.raises(AssertionError, match="no close section.*mine_subject_openings"):
        read_close(path)
    with pytest.raises(AssertionError, match="missing"):
        read_close(tmp_path / "absent.yaml")


def check_a_malformed_grid_key_or_count_is_refused(tmp_path: Path) -> None:
    cases: list[tuple[str, dict[str, object]]] = [
        ("non-empty mapping", {"approach": {}}), ("non-empty mapping", {"values": {"1/8": 5}}),
        ("non-negative count", {"approach": {1: {1: -1}, -1: {-2: 3, -1: 1}, 0: {0: 1, 1: 1}, 3: {5: 2}}}),
        ("non-negative count", {"approach": {1: {1: True}}}), ("non-negative count", {"approach": {1: {1: 1.5}}}),
        ("no signed interval", {"approach": {"1": {1: 2}}}), ("no signed interval", {"approach": {True: {1: 2}}}),
        ("no signed interval", {"approach": {1: {"1": 2}}}),
    ]
    for bad in ("0", "1/0", "x", "-1/8", "01/8", 0.125):
        cases.append(("no note-value class", {"values": {bad: {"1/4": 10}}}))
    for match, override in cases:
        with pytest.raises(AssertionError, match=match):
            read_close(_write(tmp_path / "t.yaml", {**_close(), **override}))


def check_totals_that_disagree_are_refused(tmp_path: Path) -> None:
    for override in ({"subjects": 11}, {"subjects": True}, {"values": {"1/8": {"1/4": 9}}}):
        with pytest.raises(AssertionError, match="subjects|non-negative count"):
            read_close(_write(tmp_path / "t.yaml", {**_close(), **override}))


def check_semitones_running_against_the_steps_are_refused(tmp_path: Path) -> None:
    """A rising diatonic step can never fall in pitch: the table is corrupt."""
    close = _close()
    close["approach"] = {**close["approach"], 1: {-1: 2, 2: 0}}
    with pytest.raises(AssertionError, match="run against its diatonic steps"):
        read_close(_write(tmp_path / "t.yaml", close))


def check_a_close_offering_only_the_unison_is_refused(tmp_path: Path) -> None:
    close = {**_close(), "approach": {0: {0: 8, 1: 2}}}
    with pytest.raises(AssertionError, match="offers nothing"):
        read_close(_write(tmp_path / "t.yaml", close))


# ---- the committed table: what the library relies on ----

def check_the_committed_close_reads_the_endings_subjects_and_offers_steps_both_ways() -> None:
    """Every subject with a known end is a close or a counted lead-less skip; Bach reaches his last note by a
    step up and by a step down, and never by an offered unison."""
    path = MINED_DIR / "_corpus" / "subject_spin.yaml"
    close = yaml.safe_load(path.read_text(encoding="utf-8"))["close"]
    endings = sum(sum(row.values()) for row in read_endings(path).values())
    assert close["subjects"] + sum(close["skipped"].values()) == endings
    offered = close_approaches()
    assert all(steps != 0 for steps, _ in offered) and {1, -1} <= {steps for steps, _ in offered}
    assert close_value_pairs([Fraction(1, 16), _E, _Q, _H])
