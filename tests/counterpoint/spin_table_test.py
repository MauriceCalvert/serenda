"""The spin table's loader (counterpoint.spin_table; subject_quality_first.md P4): what it refuses, what it
serves, and the band grid. Fixture tables are written by hand, one well-formed table per head length, each
must-reject check breaking it in the one way it names (E007)."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants import SPIN_RESTATEMENT_OPERATIONS, SPIN_OPERATIONS
from counterpoint.spin_table import SPIN_BANDS, band_of, read_spin
from counterpoint.subject_heads_library import HEAD_LENGTHS


def _table() -> dict:
    """One well-formed head length: two subjects, one a run, one a broken chord entering by a unison and a
    third."""
    roles = {operation: {"only": 0, "first": 0, "mid": 0, "last": 0} for operation in SPIN_OPERATIONS}
    roles["run"]["only"] = roles["arp"]["only"] = 1
    entry: dict[str, dict[int, int]] = {operation: {} for operation in SPIN_OPERATIONS}
    entry["run"], entry["arp"] = {-1: 1}, {0: 1, 2: 1}
    return {"subjects": 2, "no_operation": 0, "roles": roles,
            "k": {band: ({1: 2} if band == SPIN_BANDS[1] else {}) for band in SPIN_BANDS}, "entry": entry,
            "rhythm_kept": {operation: {"kept": 0, "fresh": 0} for operation in SPIN_RESTATEMENT_OPERATIONS},
            "hold": {band: {"held": 0, "total": 2 if band == SPIN_BANDS[1] else 0} for band in SPIN_BANDS},
            "hold_role": {"start": 0, "inside": 0, "end": 0}, "hold_operation": {"first": 0, "later": 0},
            "run": {"length": {3: 1}, "direction": {"down": 1}},
            "osc": {"form": {"alternation": 3, "pedal": 1}, "length": {5: 1}, "direction": {"up": 1}}}


def _write(tmp_path: Path, spin: dict) -> Path:
    path = tmp_path / "subject_spin.yaml"
    path.write_text(yaml.safe_dump({"meta": {}, "spin": spin}), encoding="utf-8")
    return path


def _spin() -> dict:
    return {h: _table() for h in HEAD_LENGTHS}


def check_a_well_formed_table_loads_and_never_offers_the_unison(tmp_path: Path) -> None:
    tables = read_spin(_write(tmp_path, _spin()))
    assert set(tables) == set(HEAD_LENGTHS)
    assert tables[3].entry["arp"] == {0: 1, 2: 1} and tables[3].entries("arp") == {2: 1}
    assert tables[3].params["run"] == {"length": {3: 1}, "direction": {"down": 1}}


def check_an_alternation_is_measured_and_never_offered(tmp_path: Path) -> None:
    """a b a b is counted (D006 bars drawing it): the osc form the composer draws is the pedal alone."""
    table = read_spin(_write(tmp_path, _spin()))[3]
    assert table.params["osc"]["form"]["alternation"] == 3
    assert table.offered("osc", "form") == {"pedal": 1}
    assert table.offered("run", "length") == {3: 1}
    with pytest.raises(AssertionError, match="no neigh.form section"):
        table.offered("neigh", "form")


@pytest.mark.parametrize("name", ["bigram", "operation_bigrams", "transition", "transitions"])
def check_a_bigram_or_transition_section_is_refused(tmp_path: Path, name: str) -> None:
    spin = _spin()
    spin[4][name] = {"run": {"arp": 1}}
    with pytest.raises(AssertionError, match="bigram or transition"):
        read_spin(_write(tmp_path, spin))


def check_a_transition_nested_in_a_operation_is_refused(tmp_path: Path) -> None:
    spin = _spin()
    spin[5]["run"]["transition"] = {"arp": 1}
    with pytest.raises(AssertionError, match="bigram or transition"):
        read_spin(_write(tmp_path, spin))


def check_a_list_valued_leaf_is_refused(tmp_path: Path) -> None:
    spin = _spin()
    spin[3]["run"]["cells"] = {"a": [1, 1]}
    with pytest.raises(AssertionError, match="not a count"):
        read_spin(_write(tmp_path, spin))


def check_a_operation_missing_for_one_head_length_is_refused(tmp_path: Path) -> None:
    spin = _spin()
    del spin[6]["roles"]["frag"]
    with pytest.raises(AssertionError, match="not every spin operation"):
        read_spin(_write(tmp_path, spin))


def check_a_negative_count_is_refused(tmp_path: Path) -> None:
    spin = _spin()
    spin[4]["entry"]["run"] = {-1: -1}
    with pytest.raises(AssertionError, match="not a count"):
        read_spin(_write(tmp_path, spin))


def check_a_operation_entered_only_by_the_unison_loads_and_is_not_drawable(tmp_path: Path) -> None:
    """MUST-PASS (addendum A9): a rare operation Bach entered only by the unison is measured, loads, and is never drawn
    at that h -- the table is not refused for it. Its role mass alone does not make it drawable."""
    spin = _spin()
    spin[3]["entry"]["arp"] = {0: 2}
    table = read_spin(_write(tmp_path, spin))[3]
    assert table.entry["arp"] == {0: 2} and table.entries("arp") == {}
    assert any(table.roles["arp"].values()) and not table.drawable("arp")


def check_drawable_is_role_mass_and_a_non_unison_entry(tmp_path: Path) -> None:
    """run and arp (role mass, a non-unison entry) are drawable; an operation the census never saw is not; an operation with
    only zero-count non-unison intervals is not; a name outside SPIN_OPERATIONS is refused."""
    spin = _spin()
    spin[4]["entry"]["run"] = {-1: 0, 0: 1}
    tables = read_spin(_write(tmp_path, spin))
    assert tables[3].drawable("run") and tables[3].drawable("arp")
    assert not tables[3].drawable("frag") and not tables[3].drawable("seq")
    assert not tables[4].drawable("run")
    with pytest.raises(AssertionError, match="not a spin operation"):
        tables[3].drawable("trill")


def check_role_mass_with_no_entry_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: the census counts an entry for every operation segment, so an operation placed in a chain with no entry
    is an inconsistent table."""
    spin = _spin()
    spin[5]["entry"]["run"] = {}
    with pytest.raises(AssertionError, match="role mass and no entry"):
        read_spin(_write(tmp_path, spin))


def check_entries_with_no_role_mass_are_refused(tmp_path: Path) -> None:
    """MUST-REJECT: entries for an operation no chain places -- a unison-only entry included -- are inconsistent."""
    for entry in ({2: 1}, {0: 1}):
        spin = _spin()
        spin[6]["entry"]["seq"] = entry
        with pytest.raises(AssertionError, match="entries and no role mass"):
            read_spin(_write(tmp_path, spin))


def check_a_operation_whose_counts_are_not_a_mapping_is_refused(tmp_path: Path) -> None:
    spin = _spin()
    spin[3]["roles"]["run"] = 1
    with pytest.raises(AssertionError, match="each with its counts"):
        read_spin(_write(tmp_path, spin))


def check_the_committed_table_is_consistent_and_frag_is_not_drawable_at_three() -> None:
    """The committed table loads under the inconsistency refusal, and a 3-note head has no fragment (frag needs a
    longer head: zero role mass at h = 3), so frag is never a candidate there."""
    from counterpoint.spin_table import spin_tables
    tables = spin_tables()
    assert not tables[3].drawable("frag") and all(tables[h].drawable("frag") for h in (4, 5, 6))
    assert all(tables[h].drawable("run") for h in HEAD_LENGTHS)


def check_a_missing_head_length_is_refused(tmp_path: Path) -> None:
    spin = _spin()
    del spin[6]
    with pytest.raises(AssertionError, match="head lengths"):
        read_spin(_write(tmp_path, spin))


def check_the_band_grid_cuts_at_half_bars() -> None:
    assert [band_of(Fraction(n, 4)) for n in range(8)] == [
        "0-1/2", "0-1/2", "1/2-1", "1/2-1", "1-3/2", "1-3/2", "3/2+", "3/2+"]
