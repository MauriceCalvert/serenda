"""Every consort binds a formation, row i = part i (docs/Tier3_Design/nvoice_parts.md S2.1, S2.4 (8)).

The consort files are data the engine loads; `mix.consort_loader` reads their `formation:` and each row's `part:`
in the one consort parse and builds the planner-facing `FormationBinding`. Must-reject first (E007): a consort
naming no formation, one whose rows bind the parts out of order or leave one unbound, and one whose rows name no
part. Then the shipped consorts and the default binding.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from common.constants import CONSORTS_DIR
from common.formation_binding import load_default_binding
from mix import consort_loader
from mix.consort import consort_voice_count, load_consort_binding

_ROWS = [{"index": 0, "part": "upper", "instrument": "harpsichord", "actuator": "right_hand",
          "profile": "harpsichord", "mix": "harpsichord"},
         {"index": 1, "part": "lower", "instrument": "harpsichord", "actuator": "left_hand",
          "profile": "harpsichord", "mix": "harpsichord"}]


def _consort(tmp: Path, data: dict, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp / "cx.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    monkeypatch.setattr(consort_loader, "_CONSORTS_DIR", tmp)


@pytest.mark.parametrize("data", [
    {"voices": _ROWS},                                                             # no formation named
    {"formation": "keyboard_2", "voices": [{**_ROWS[0], "part": "lower"}, {**_ROWS[1], "part": "upper"}]},
    {"formation": "keyboard_2", "voices": [{k: v for k, v in r.items() if k != "part"} for r in _ROWS]},
])
def check_a_consort_whose_binding_is_wrong_is_refused(tmp_path: Path, data: dict,
                                                       monkeypatch: pytest.MonkeyPatch) -> None:
    _consort(tmp_path, data, monkeypatch)
    with pytest.raises(AssertionError):
        load_consort_binding("cx", voice_count=len(data["voices"]))


def check_a_consort_that_leaves_a_part_unbound_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _consort(tmp_path, {"formation": "keyboard_2", "voices": [_ROWS[0]]}, monkeypatch)
    with pytest.raises(AssertionError, match="row i = part i"):
        load_consort_binding("cx", voice_count=1)


def check_the_fixture_binding_itself_loads(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _consort(tmp_path, {"formation": "keyboard_2", "voices": _ROWS}, monkeypatch)
    binding = load_consort_binding("cx", voice_count=2)
    assert binding.formation.name == "keyboard_2" and [r.actuators for r in binding.rows] == [
        ("right_hand",), ("left_hand",)]


@pytest.mark.parametrize("consort", sorted(p.stem for p in CONSORTS_DIR.glob("*.yaml")))
def check_every_shipped_consort_binds_its_formation_in_part_order(consort: str) -> None:
    binding = load_consort_binding(consort, voice_count=consort_voice_count(consort))
    assert [r.part for r in binding.rows] == [p.name for p in binding.formation.parts]


def check_the_default_binding_is_the_two_hand_keyboard() -> None:
    binding = load_default_binding(voice_count=2)
    assert binding.formation.name == "keyboard_2" and set(binding.instruments) == {"harpsichord"}
    assert [r.actuators for r in binding.rows] == [("right_hand",), ("left_hand",)]


def check_the_default_binding_refuses_another_voice_count() -> None:
    with pytest.raises(AssertionError, match="name a consort with 3 parts"):
        load_default_binding(voice_count=3)
