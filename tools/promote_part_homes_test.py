"""The part-homes promote tool (stage O, output/nvoice_parts/o/design.md S3): the strict-scope data and the pair keys.

Falsifiers: the shipped scope names two_manual's composer and its three excluded works; a pair key follows the
class's part order whichever way round it is asked. REJECT: a class with no scope entry, a scope file with an extra
key, an exclusion row missing its reason, a scope of another schema.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from promote_part_homes import SCOPE_FILE, load_scope, pair_key  # noqa: E402

_ORDER = ("manual_1", "manual_2", "pedal")


def check_the_shipped_scope_excludes_the_doubtful_and_arranged_trios() -> None:
    composer, excluded = load_scope(SCOPE_FILE, "two_manual")
    assert composer == "J. S. Bach" and set(excluded) == {("BWV", "584"), ("BWV", "585"), ("BWV", "586")}


def check_a_pair_key_follows_the_part_order() -> None:
    assert pair_key("manual_2", "manual_1", _ORDER) == pair_key("manual_1", "manual_2", _ORDER) == "manual_1~manual_2"
    assert pair_key("pedal", "manual_1", _ORDER) == "manual_1~pedal"


def _write(tmp_path: Path, raw: dict) -> Path:
    path = tmp_path / "scope.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return path


def _shipped() -> dict:
    return yaml.safe_load(SCOPE_FILE.read_text(encoding="utf-8"))


def check_a_class_with_no_scope_is_refused() -> None:
    with pytest.raises(AssertionError, match="no strict scope for class 'trio_sonata'"):
        load_scope(SCOPE_FILE, "trio_sonata")


def check_a_scope_with_an_extra_key_is_refused(tmp_path: Path) -> None:
    raw = _shipped()
    raw["classes"]["two_manual"]["floor"] = 16
    with pytest.raises(AssertionError, match="keys"):
        load_scope(_write(tmp_path, raw), "two_manual")


def check_an_exclusion_without_its_reason_is_refused(tmp_path: Path) -> None:
    raw = _shipped()
    del raw["classes"]["two_manual"]["exclude"][0]["why"]
    with pytest.raises(AssertionError, match="keys"):
        load_scope(_write(tmp_path, raw), "two_manual")


def check_a_scope_of_another_schema_is_refused(tmp_path: Path) -> None:
    raw = {**_shipped(), "schema": "nvoice_mined_scope/0"}
    with pytest.raises(AssertionError, match="schema"):
        load_scope(_write(tmp_path, raw), "two_manual")
