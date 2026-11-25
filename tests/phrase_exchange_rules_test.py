"""The phrase-exchange slice loader and planner (`composition_model.phrase_exchange_rules`, `_draw`;
docs/Tier3_Design/intrada/_readme.md S4-S6).

Every slice under data/grammars/ holding a `phrases.yaml` and a `departures.yaml` is a phrase-exchange slice and
must load and plan clean; the fixtures are copies of such a slice with one rule broken, each of which the loader
must refuse (M010: no genre is named here, the slices are found by their files).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Callable

import pytest
import yaml

from composition_model.phrase_exchange_draw import plan_piece
from composition_model.phrase_exchange_rules import load_exchange_dir

_GRAMMARS: Path = Path(__file__).resolve().parents[1] / "data" / "grammars"
_SLICES: tuple[Path, ...] = tuple(sorted(p.parent for p in _GRAMMARS.glob("*/departures.yaml")
                                         if (p.parent / "phrases.yaml").exists()))
_HOMES = ("C", "F", "G", "Dm", "Am", "Em")
_SEEDS = range(1000, 1012)
_WINDOWS_PER_BAR = 2


def check_there_is_a_phrase_exchange_slice() -> None:
    assert _SLICES, "no slice under data/grammars holds phrases.yaml and departures.yaml: nothing is tested"


@pytest.mark.parametrize("slice_dir", _SLICES, ids=[p.name for p in _SLICES])
def check_every_seed_plans_with_a_counted_departure_set(slice_dir: Path) -> None:
    rules = load_exchange_dir(slice_dir)
    for home in _HOMES:
        for seed in _SEEDS:
            plan = plan_piece(rules=rules, seed=seed, home=home, window_bars=_WINDOWS_PER_BAR)
            drawn = {s: sum(d.strength == s for d in plan.departures) for s in ("strong", "subtle")}
            assert any(all(drawn[s] == c.get(s, 0) for s in drawn) for c in rules.counts), (home, seed, drawn)
            assert plan == plan_piece(rules=rules, seed=seed, home=home, window_bars=_WINDOWS_PER_BAR)


@pytest.mark.parametrize("slice_dir", _SLICES, ids=[p.name for p in _SLICES])
def check_departures_vary_by_seed(slice_dir: Path) -> None:
    rules = load_exchange_dir(slice_dir)
    sets = {tuple(d.name for d in plan_piece(rules=rules, seed=s, home="F", window_bars=_WINDOWS_PER_BAR).departures)
            for s in _SEEDS}
    assert len(sets) > 1, "every seed drew the same departures"


def _doctored(tmp_path: Path, stem: str, edit: Callable[[dict], None]) -> Path:
    target = tmp_path / "slice"
    shutil.copytree(_SLICES[0], target)
    path = target / f"{stem}.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    edit(doc)
    path.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    return target


def _first_cell(doc: dict) -> dict:
    return next(iter(doc["cells"].values()))


def _first_kind(doc: dict) -> dict:
    return next(iter(doc["kinds"].values()))


_BREAKS: dict[str, tuple[str, Callable[[dict], None], str]] = {
    "cell_overfills_window": ("rhythm", lambda d: _first_cell(d)["weights"].append(1), "fill one window"),
    "one_witness_for_sources": (
        "rhythm", lambda d: _first_cell(d).update(source={"basis": "sources", "witnesses": ["one"]}), "witness"),
    "unknown_basis": ("rhythm", lambda d: _first_cell(d).update(source={"basis": "hunch", "witnesses": ["a", "b"]}),
                      "basis"),
    "late_tie": ("rhythm", lambda d: d["cells"].update(bad={"weights": [4, 4], "steps": [0, None],
                                                             "source": {"basis": "ruling", "witnesses": ["x"]}}),
                 "only the first note may tie"),
    "unknown_cell_in_row": ("phrases", lambda d: _first_kind(d)["rows"][0].__setitem__(1, ["no_such_cell"]),
                            "unknown cell"),
    "foundation_carries_without_carry": (
        "phrases", lambda d: _first_kind(d)["rows"][0].__setitem__(0, "foundation"), "carries exactly when"),
    "odd_rows": ("phrases", lambda d: _first_kind(d)["rows"].pop(), "whole bars"),
    "piece_ends_off_tonic": (
        "form", lambda d: [p["strains"][-1]["phrases"].pop() for m in d["plans"].values() for p in m],
        "holds the tonic"),
    "one_subtle_departure": ("departures", lambda d: d["counts"].append({"subtle": 1}), "one strong"),
    "unknown_strength": ("departures", lambda d: next(iter(d["departures"].values())).update(strength="loud"),
                         "strength"),
}


@pytest.mark.parametrize("name", sorted(_BREAKS))
def check_a_broken_slice_is_refused(tmp_path: Path, name: str) -> None:
    stem, edit, words = _BREAKS[name]
    with pytest.raises(AssertionError, match=words):
        load_exchange_dir(_doctored(tmp_path, stem, edit))
