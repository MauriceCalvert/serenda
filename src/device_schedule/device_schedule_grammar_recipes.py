"""Load + validate base_recipes.yaml -> a frozen ``Recipes`` (S2/S9, house parse idiom, A003).

The shared figure/device/rule vocabulary, loaded ONCE by the executor (not per type). Defensive:
external YAML is assumed faulty (fail loud with a message that makes the fix obvious). The figures
are parsed first so the device parser can reject an ``expands``/``bass_figure`` naming an unknown
figure (S12 must-reject fixtures: unknown primitive, unknown policy, unknown checker, bad scope).
"""
from __future__ import annotations

from pathlib import Path

import yaml

from device_schedule.device_schedule_device_rules import CHECKERS
from device_schedule.device_schedule_recipe_device_parse import parse_device
from device_schedule.device_schedule_recipe_types import Recipes, RuleRecipe, Scope, FigureRecipe
from device_schedule.device_schedule_figure_isa import PRIMITIVES

_BASE_RECIPES_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule" / "base_recipes.yaml"
)


def load_recipes(path: "str | Path | None" = None) -> Recipes:
    """Load the shared recipes (the committed base_recipes.yaml by default)."""
    p: Path = _BASE_RECIPES_PATH if path is None else Path(path)
    assert p.is_file(), f"device-schedule base_recipes not found: {p}"
    return parse_recipes(yaml.safe_load(p.read_text(encoding="utf-8")), source=str(p))


def parse_recipes(data: object, *, source: str) -> Recipes:
    """Pure parse+validate of a loaded YAML dict (testable without the filesystem)."""
    assert isinstance(data, dict) and {"figures", "devices", "rules"} <= set(data), (
        f"{source}: base_recipes needs figures+devices+rules, have "
        f"{sorted(data) if isinstance(data, dict) else type(data).__name__}")
    figures: dict[str, FigureRecipe] = {
        name: _figure(name, raw, source=source)
        for name, raw in _span(data["figures"], where=f"{source}: figures").items()}
    known_figures: frozenset[str] = frozenset(figures)
    devices = {
        name: parse_device(name, raw, known_figures=known_figures, source=source)
        for name, raw in _span(data["devices"], where=f"{source}: devices").items()}
    rules: dict[str, RuleRecipe] = {
        name: _rule(name, raw, source=source)
        for name, raw in _span(data["rules"], where=f"{source}: rules").items()}
    return Recipes(figures=figures, devices=devices, rules=rules)


def _span(raw: object, *, where: str) -> dict:
    assert isinstance(raw, dict) and raw, f"{where} must be a non-empty map"
    return raw


def _figure(name: str, raw: object, *, source: str) -> FigureRecipe:
    assert isinstance(raw, dict) and "realize" in raw, (
        f"{source}: figure {name!r} needs a 'realize' primitive")
    realize: object = raw["realize"]
    assert realize in PRIMITIVES, (
        f"{source}: figure {name!r} realize {realize!r} is unknown; known: {sorted(PRIMITIVES)}")
    return FigureRecipe(name=name, realize=str(realize))


def _rule(name: str, raw: object, *, source: str) -> RuleRecipe:
    assert isinstance(raw, dict) and "enforce" in raw, (
        f"{source}: rule {name!r} needs an 'enforce' checker")
    enforce: object = raw["enforce"]
    assert enforce in CHECKERS, (
        f"{source}: rule {name!r} enforce {enforce!r} is unknown; known: {sorted(CHECKERS)}")
    return RuleRecipe(name=name, enforce=str(enforce), scope=_scope(name, raw.get("scope", "global"), source=source))


def _scope(name: str, raw: object, *, source: str) -> Scope:
    if raw == "global":
        return Scope(kind="global")
    assert isinstance(raw, dict) and len(raw) == 1, (
        f"{source}: rule {name!r} scope must be 'global' or a 1-key map {{phase|device: X}}, got {raw!r}")
    kind, at = next(iter(raw.items()))
    assert kind in ("phase", "device"), (
        f"{source}: rule {name!r} scope kind {kind!r} must be 'phase' or 'device'")
    return Scope(kind=str(kind), at=str(at))
