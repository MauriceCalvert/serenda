"""Authored route, pacing and gesture policy for a thematic itinerary."""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from random import Random

import yaml

from common.constants import _ROOT
from common.domain import ResolvedBrief
from planner.key_journey_resolver import resolve_journey
from theory.metre import bar_length, beat_length


@dataclass(frozen=True)
class Station:
    kind: str
    area: str
    beats: tuple[int, int]
    lead: str
    bass: str
    speed: Fraction
    display: str


@dataclass(frozen=True)
class Rules:
    stations: tuple[Station, ...]
    metres: tuple[tuple[int, int], ...]
    motif: dict
    register: dict
    display: dict
    exhibition: dict | None


@dataclass(frozen=True)
class Stop:
    station: Station
    key: str
    start: int
    bars: int


def _overlay(base: dict, overrides: dict) -> dict:
    return {**base, **{key: _overlay(base[key], value) if isinstance(value, dict)
                       and isinstance(base.get(key), dict) else value
                       for key, value in overrides.items()}}


@lru_cache(maxsize=None)
def rules(name: str) -> Rules:
    assert name and all(c.isalnum() or c in "_-" for c in name), f"Invalid itinerary name {name!r}"
    path = _ROOT / "data" / "grammars" / name / "itinerary.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if parent := raw.pop("extends", None):
        assert parent.isidentifier(), "Use a grammar name for the base itinerary."
        base = path.parents[1] / parent / path.name
        raw = _overlay(yaml.safe_load(base.read_text(encoding="utf-8")), raw)
    stops = tuple(Station(kind=s["kind"], area=s["area"], beats=tuple(s["beats"]), lead=s["lead"],
                          bass=s["bass"], speed=Fraction(s.get("speed", 1)),
                          display=s.get("display", s["kind"])) for s in raw["stations"])
    assert stops and all(0 < s.beats[0] <= s.beats[1] and s.speed > 0 for s in stops), path
    assert all(s.kind != "applied" or i + 1 < len(stops) and stops[i + 1].area == s.area
               for i, s in enumerate(stops)), f"{path}: an applied stop must precede its resolution"
    return Rules(stops, tuple(tuple(m) for m in raw["metres"]), raw["motif"], raw["register"],
                 raw.get("display", {}), raw.get("exhibition"))


def labels(policy: Rules) -> list[str]:
    return [s.area for s in policy.stations if s.kind != "applied"]


def itinerary(brief: ResolvedBrief) -> tuple[Stop, ...]:
    policy = rules(brief.plan_models)
    assert brief.metre in policy.metres, f"Choose one of the itinerary metres {policy.metres}"
    assert brief.mode == "major", "This itinerary requires a major home key"
    areas = resolve_journey(brief.home_key, [s.area for s in policy.stations])
    assert brief.subject_key_path == resolve_journey(brief.home_key, labels(policy)), (
        "The thematic itinerary owns its key route")
    beats = int(bar_length(brief.metre) / beat_length(brief.metre))
    rng = Random(brief.seed)
    stops: list[Stop] = []
    bar = 1
    for station, area in zip(policy.stations, areas, strict=True):
        low, high = station.beats
        least = -(-low // beats)
        bars = rng.randint(least, max(least, high // beats))
        stops.append(Stop(station, area, bar, bars))
        bar += bars
    return tuple(stops)
