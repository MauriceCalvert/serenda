"""Every consort binds a formation, row i = part i (docs/Tier3_Design/nvoice_parts.md S2.1, S2.4 (8); K0).

The consort files are data the engine loads; the formation binding reads their `formation:` and each row's
`part:`. Must-reject first (E007): a consort naming no formation, and one whose rows bind the parts out of order.
Then the shipped consorts and the default binding.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from common.constants import CONSORTS_DIR
from common.constants_formation import PART_BAND_OWN
from common.formation_binding import load_consort_formation, load_default_binding

_ROWS = [{"index": 0, "instrument": "harpsichord", "profile": "harpsichord", "mix": "harpsichord", "part": "upper"},
         {"index": 1, "instrument": "harpsichord", "profile": "harpsichord", "mix": "harpsichord", "part": "lower"}]


def _consort(tmp: Path, data: dict) -> Path:
    (tmp / "cx.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return tmp


@pytest.mark.parametrize("data", [
    {"voices": _ROWS},                                                             # no formation named
    {"formation": "keyboard_2", "voices": [{**_ROWS[0], "part": "lower"}, {**_ROWS[1], "part": "upper"}]},
    {"formation": "keyboard_2", "voices": [_ROWS[0]]},                             # a part left unbound
    {"formation": "keyboard_2", "voices": [{k: v for k, v in r.items() if k != "part"} for r in _ROWS]},
])
def check_a_consort_whose_binding_is_wrong_is_refused(tmp_path: Path, data: dict) -> None:
    with pytest.raises(AssertionError):
        load_consort_formation("cx", _consort(tmp_path, data))


def check_the_fixture_binding_itself_loads(tmp_path: Path) -> None:
    assert load_consort_formation("cx", _consort(tmp_path, {"formation": "keyboard_2", "voices": _ROWS})).name == "keyboard_2"


@pytest.mark.parametrize("consort", sorted(p.stem for p in CONSORTS_DIR.glob("*.yaml")))
def check_every_shipped_consort_binds_its_formation_in_part_order(consort: str) -> None:
    formation = load_consort_formation(consort)
    data = yaml.safe_load((CONSORTS_DIR / f"{consort}.yaml").read_text(encoding="utf-8"))
    rows = sorted(data["voices"], key=lambda v: v["index"])
    for row, part in zip(rows, formation.parts):
        assert "actuator" not in row or part.band == PART_BAND_OWN, (
            f"{consort}: an `actuator:` on a `band: body` part lands at K1 with the scoring that reads it "
            f"(nvoice_parts.md S2.3); at K0 only a held hand (band: own) names one")


def check_the_default_binding_is_the_two_hand_keyboard() -> None:
    instrument, formation, rows = load_default_binding()
    assert instrument == "harpsichord" and formation.name == "keyboard_2"
    assert rows == (("upper", "right_hand"), ("lower", "left_hand"))
