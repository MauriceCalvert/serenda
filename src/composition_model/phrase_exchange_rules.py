"""Load a phrase-exchange slice -- `data/grammars/<slice>/{rhythm,phrases,form,departures}.yaml` -- into one
`ExchangeRules`, every record parsed by `phrase_exchange_parse` and the slice held to the cross-file contract
(`docs/Tier3_Design/intrada/_readme.md` S4): the plans name kinds and goals that exist, the piece ends on the dominant
the piece ends on its own held tonic, and every count alternative plans an audible departure or several subtle ones."""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from common.constants import _ROOT
from common.yaml_cache import read_yaml
from composition_model import phrase_exchange_parse as parse
from composition_model.phrase_exchange_records import CALL_TOKEN, STRENGTHS, ExchangeRules, Goal, Strain

_GRAMMARS: Path = _ROOT / "data" / "grammars"
_MODES = ("major", "minor")
_TONIC = 1
_THIRDS = ("major", "minor")
_OCTAVE = 12


def _file(directory: Path, name: str, keys: set[str], *, optional: frozenset[str] | set[str] = frozenset()) -> dict:
    data = read_yaml(directory / f"{name}.yaml")
    assert isinstance(data, dict) and keys <= set(data) <= keys | optional, f"{directory / name}.yaml: state exactly {sorted(keys)}"
    return data


def _goal(mode: str, name: str, raw: dict) -> Goal:
    where = f"form.yaml goal {mode}/{name}"
    assert isinstance(raw, dict) and set(raw) == {"offset", "mode", "source"}, f"{where}: state offset, mode, source"
    parse.source(where, raw["source"])
    assert type(raw["offset"]) is int and 0 <= raw["offset"] < _OCTAVE and raw["mode"] in _MODES, (
        f"{where}: offset is 0-11 semitones and mode one of {_MODES}")
    return Goal(name=name, offset=raw["offset"], mode=raw["mode"])


def _plan(where: str, raw: dict, *, tokens: set[str], goals: set[str]) -> tuple[Strain, ...]:
    assert isinstance(raw, dict) and set(raw) == {"strains", "source"}, f"{where}: state strains and source"
    parse.source(where, raw["source"])
    assert all(isinstance(s, dict) and {"phrases", "goal"} <= s.keys() <= {"phrases", "goal", "start"}
               and s.get("start", "home") in goals for s in raw["strains"]), (
        f"{where}: strains need phrases, a goal, and optionally a known start key")
    strains = tuple(Strain(phrases=tuple(s["phrases"]), goal=s["goal"], start=s.get("start", "home"))
                    for s in raw["strains"])
    assert strains and all(s.phrases and set(s.phrases) <= tokens and s.goal in goals for s in strains), (
        f"{where}: every strain names phrase kinds from {sorted(tokens)} and a goal from {sorted(goals)}")
    assert strains[0].phrases[0] == CALL_TOKEN and strains[0].start == "home" and strains[-1].goal == "home", (
        f"{where}: the piece opens with its call and its last strain returns home")
    return strains


def _per_mode(form: dict, *, tokens: set[str]) -> tuple[dict, dict, dict]:
    assert all(set(form[k]) == set(_MODES) for k in ("goals", "plans", "key_shift")), (
        f"form.yaml: give goals, plans and key_shift for each home mode {_MODES}")
    goals = {m: {n: _goal(m, n, r) for n, r in form["goals"][m].items()} for m in _MODES}
    plans = {m: tuple(_plan(f"form.yaml plan {m} {i + 1}", p, tokens=tokens, goals=set(goals[m]))
                      for i, p in enumerate(form["plans"][m])) for m in _MODES}
    shift = {m: {int(k): v for k, v in form["key_shift"][m].items()} for m in _MODES}
    assert all(plans[m] and shift[m] and set(shift[m].values()) <= set(_MODES) for m in _MODES), (
        "form.yaml: each mode has at least one plan and one related key (offset: mode)")
    return goals, plans, shift


def load_exchange_rules(slice_name: str) -> ExchangeRules:
    """The slice a genre names with plan_models: one directory name under data/grammars."""
    assert slice_name and not set(slice_name) & {"/", chr(92)} and slice_name not in (".", ".."), (
        f"plan_models {slice_name!r} must be one directory name under data/grammars")
    return load_exchange_dir(_GRAMMARS / slice_name)


def load_exchange_dir(d: Path) -> ExchangeRules:
    slice_name = d.name
    rhythm = _file(d, "rhythm", {"unit", "window_units", "cells"})
    cells = {n: parse.cell(n, r, window_units=rhythm["window_units"]) for n, r in rhythm["cells"].items()}
    phrases = _file(d, "phrases", {"calls", "kinds"}, optional={"expansion"})
    kinds = {n: parse.kind(n, r, cells=set(cells)) for n, r in phrases["kinds"].items()}
    calls = tuple(phrases["calls"])
    assert calls and set(calls) <= set(kinds), "phrases.yaml calls: name phrase kinds"
    expansion = tuple(phrases.get("expansion", ()))
    assert all(k in kinds and not kinds[k].inherits for k in expansion), "expansion needs self-contained phrase kinds"
    form = _file(d, "form", {"goals", "plans", "key_shift", "final_third"})
    goals, plans, shift = _per_mode(form, tokens={CALL_TOKEN, *kinds})
    last = {s[-1].phrases[-1] for m in _MODES for s in plans[m]}
    ends = [p[-2:] for k in last for name in (calls if k == CALL_TOKEN else (k,)) for p in kinds[name].progressions]
    assert all(e == (_TONIC, _TONIC) for e in ends), "every plan's last phrase holds the tonic over its last two windows"
    third = form["final_third"]
    assert isinstance(third, dict) and set(third) == {"value", "source"} and third["value"] in _THIRDS, (
        f"form.yaml final_third: state value ({_THIRDS}) and source")
    parse.source("form.yaml final_third", third["source"])
    dep = _file(d, "departures", {"departures", "counts"})
    departures = {n: parse.departure(n, r) for n, r in dep["departures"].items()}
    counts = tuple(dep["counts"])
    assert counts and all(isinstance(c, dict) and set(c) <= set(STRENGTHS) for c in counts) and all(
        c.get("strong", 0) >= 1 or c.get("subtle", 0) >= 2 for c in counts), (
        "departures.yaml counts: each alternative plans one strong departure or at least two subtle ones")
    return ExchangeRules(slice=slice_name, unit=Fraction(*rhythm["unit"]), window_units=rhythm["window_units"],
                         cells=cells, calls=calls, kinds=kinds, goals=goals, plans=plans, departures=departures,
                         counts=counts, key_shift=shift, final_major=third["value"] == "major", expansion=expansion)
