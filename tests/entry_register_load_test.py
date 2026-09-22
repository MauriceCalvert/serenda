"""The genre's mined ENTRY FLOOR reader (planner.entry_register_load, #0414).

Falsifiers first: every malformed table must refuse, naming the fix; the committed tables must read
as one MIDI note each, and a genre that names no slice has no floor.
"""
from pathlib import Path

import pytest

from planner.entry_register_load import entry_floor


def _table(tmp_path: Path, body: str) -> Path:
    path = tmp_path / "entry_register.yaml"
    path.write_text(body, encoding="utf-8")
    return path


def check_no_slice_means_no_floor() -> None:
    assert entry_floor(slice_name="") is None


def check_the_committed_tables_state_one_midi_note() -> None:
    """The two genres that name a table read one MIDI note each, inside the harpsichord's left
    hand (29-65) -- a value outside it would be a corrupt table, not a floor."""
    for slice_name in ("inventions", "duetti"):
        floor = entry_floor(slice_name=slice_name)
        assert isinstance(floor, int) and 29 <= floor <= 65, (slice_name, floor)


def check_a_missing_table_refuses(tmp_path: Path) -> None:
    """MUST REJECT: a genre naming a slice nobody mined."""
    with pytest.raises(AssertionError, match="mine_entry_register"):
        entry_floor(slice_name="inventions", path=tmp_path / "absent.yaml")


@pytest.mark.parametrize("body", [
    "population: {slice: x}\n",                 # the key is missing
    "lower_led_entry_floor: thirty-eight\n",    # not a number
    "lower_led_entry_floor: true\n",            # a bool is not a note
    "lower_led_entry_floor: 38.5\n",            # not one note
    "lower_led_entry_floor: 200\n",             # beyond MIDI
    "lower_led_entry_floor: -1\n",              # below MIDI
    "- 38\n",                                   # not a mapping
])
def check_a_malformed_table_refuses(tmp_path: Path, body: str) -> None:
    """MUST REJECT: each malformed shape names the regeneration fix."""
    with pytest.raises(AssertionError, match="mine_entry_register"):
        entry_floor(slice_name="inventions", path=_table(tmp_path, body))


def check_a_well_formed_fixture_reads_back(tmp_path: Path) -> None:
    assert entry_floor(slice_name="inventions",
                       path=_table(tmp_path, "lower_led_entry_floor: 38\n")) == 38
