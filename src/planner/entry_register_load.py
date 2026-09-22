"""The genre's ENTRY FLOOR: how low a lower-voice lead may go at an entry (#0414).

Read from `data/mined/<slice>/entry_register.yaml` (`tools/mine_entry_register.py`): the lowest note
Bach's lower voice strikes as it opens a statement it leads -- inventions 38, Duetti 41 on the
current corpus. The slice is the genre YAML's `entry_register_source:` (M010: membership is data);
a genre that declares none has no entry floor, and its lead keeps its planning floor.

The OD-C ruling of 2026-09-23 (the coordinator's, delegated by the operator) is why the value is
read at all: `tessitura_low` is a SOFT planning hint (L003, `playability.md` S5), so a lead that
VISITS below it at an entry is within the ruling, down to the floor Bach writes and never below
the instrument (`entry_pair_yield` applies both bounds).
"""
from __future__ import annotations

from pathlib import Path

import yaml

from common.constants_root import _ROOT

_MINED: Path = _ROOT / "data" / "mined"
_TABLE: str = "entry_register.yaml"
_KEY: str = "lower_led_entry_floor"
_MIDI_TOP: int = 127


def entry_floor(*, slice_name: str, path: Path | None = None) -> int | None:
    """The slice's lower-led entry floor in MIDI, or None when *slice_name* is empty.

    *path* overrides the mined location (a test fixture). A missing file, a missing key or a value
    that is not one MIDI note refuses naming the fix: a genre that names a slice without the table
    has asked for a floor nobody measured."""
    if not slice_name:
        return None
    where: Path = path if path is not None else _MINED / slice_name / _TABLE
    assert where.is_file(), (
        f"missing {where}: the genre names `entry_register_source: {slice_name}`; run "
        f"tools/mine_entry_register.py --db <canonical.db> --slice {slice_name} to measure it")
    doc: object = yaml.safe_load(where.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and _KEY in doc, (
        f"{where}: no `{_KEY}:` -- regenerate it with tools/mine_entry_register.py")
    value: object = doc[_KEY]
    assert isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= _MIDI_TOP, (
        f"{where}: `{_KEY}: {value!r}` is not one MIDI note (an integer 0-{_MIDI_TOP}); "
        f"regenerate it with tools/mine_entry_register.py")
    return value
