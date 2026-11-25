"""The ground-line rule slice loader (`composition_model.ground_line_rules`, chaconne/_readme.md S8).

Every slice under data/grammars/ that holds a `ground.yaml` is a ground-line slice and must load clean; the
fixtures are copies of such a slice with one invariant broken, each of which the loader must refuse (M010:
no genre is named here, the slices are found by their files).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Callable

import pytest
import yaml

from composition_model.ground_line_rules import load_ground_line_rules

_GRAMMARS: Path = Path(__file__).resolve().parents[1] / "data" / "grammars"
_SLICES: tuple[Path, ...] = tuple(sorted(p.parent for p in _GRAMMARS.glob("*/ground.yaml")))


def check_there_is_a_ground_line_slice() -> None:
    assert _SLICES, "no slice under data/grammars holds a ground.yaml: the loader is tested on nothing"


@pytest.mark.parametrize("slice_dir", _SLICES, ids=[p.name for p in _SLICES])
def check_a_ground_line_slice_loads(slice_dir: Path) -> None:
    rules = load_ground_line_rules(slice_dir=slice_dir)
    assert len(rules.value("form", "arc")) == rules.value("form", "statement", "count")


def _doctored(tmp_path: Path, stem: str, edit: Callable[[dict], None]) -> Path:
    """A copy of the first ground-line slice with `edit` applied to its `stem`.yaml."""
    target = tmp_path / "slice"
    shutil.copytree(_SLICES[0], target)
    path = target / f"{stem}.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    edit(doc)
    path.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    return target


def _drop_last_arc_row(doc: dict) -> None:
    doc["arc"]["value"].pop()


def _unknown_family(doc: dict) -> None:
    doc["arc"]["value"][2]["family"] = "Z"


def _miss_the_cadence(doc: dict) -> None:
    doc["families"]["T"][0]["value"]["path"][-1] = 7


def _one_mode_family(doc: dict) -> None:
    doc["families"]["H"][0]["value"]["modes"] = ["minor"]


def _unknown_rate(doc: dict) -> None:
    doc["arc"]["value"][4]["rate"] = "hemidemisemiquavers"


def _sizes_off_one(doc: dict) -> None:
    doc["stop_sizes"]["value"][2] = 0.9


def _empty_running_pool(doc: dict) -> None:
    doc["pools"]["sixteenths"]["value"] = []


def _a_band(doc: dict) -> None:
    doc["run"]["max"] = 14


def _sextuplet_rate(doc: dict) -> None:
    doc["rates"]["sixteenths"]["value"] = {"unit": "twelfth", "beat": [0, 2, 4, 6, 8, 10]}


def _unwitnessed(doc: dict) -> None:
    del doc["metre"]["door"], doc["metre"]["ruled"]


_REJECTS: tuple[tuple[str, Callable[[dict], None], str], ...] = (
    ("form", _drop_last_arc_row, "the arc lists statements"),
    ("form", _unknown_family, "names family Z"),
    ("ground", _miss_the_cadence, "misses the cadence degree"),
    ("ground", _one_mode_family, "needs both modes"),
    ("form", _unknown_rate, "is not in texture.yaml rates"),
    ("texture", _sizes_off_one, "sum to 1"),
    ("figure", _empty_running_pool, "needs a contour pool"),
    ("similarity", _a_band, "band key"),
    ("form", _unwitnessed, "admitted only through a door"),
    ("texture", _sextuplet_rate, "which no legal duration holds"),
)


@pytest.mark.parametrize("stem, edit, message", _REJECTS, ids=[e.__name__.lstrip("_") for _, e, _ in _REJECTS])
def check_a_broken_slice_is_refused(tmp_path: Path, stem: str, edit: Callable[[dict], None], message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        load_ground_line_rules(slice_dir=_doctored(tmp_path, stem, edit))
