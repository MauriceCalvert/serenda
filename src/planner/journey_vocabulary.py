"""Loader for the mined prelude harmonic-journey vocabulary.

Reads the `prelude_journey.yaml` it is handed -- live, `data/mined/<schedule_type>/prelude_journey.yaml`
through `device_schedule_spine`, i.e. `motion_preludes/` for prelude and praeludium (emitted by
tools/mine_prelude_journey.py) -- into a validated `JourneyVocabulary` the itinerary/bar-budget planner draws from. Defensive:
external YAML is assumed faulty -- every field is checked and anything untrusted throws with a
message that names the fix (house idiom, cf. the cadence-policy loader).

The vocabulary is the mined ALPHABET, not a script: the bar-proportion of each functional
station-type, the bars-weighted key-area dwell per home-relative degree, and the common short
itinerary backbones. The planner COMPOSES a journey from it, it does not replay a mined shape
(design: docs/Tier3_Design/harmonic_journey_spine.md S6).

KNOWN miner-artefact bug (outstanding, fix at the emitter + re-mine): sharp tokens are emitted
unquoted (`#vii:`), so YAML reads them as comments and drops them on load. Harmless here -- every
`#`-token's dwell share is < 0.003 -- but it silently loses `station_degrees` sharp forms; this
loader does not consume `station_degrees`, so the itinerary alphabet is unaffected.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

# The functional station-types the mine budgets a bar-proportion for. `tonicisation` is ~0 and
# lives in the key-area stream, not as a budgeted station (S6), so it is not required here.
_STATIONS: frozenset[str] = frozenset({"tonic", "predominant", "dominant", "other"})


@dataclass(frozen=True)
class StationBudget:
    """A station-type's share of harmonic time (bar-proportion), with its measured spread."""
    median: float
    p10: float
    p90: float


@dataclass(frozen=True)
class Backbone:
    """A common short itinerary shape: a home-relative roman goal sequence and its corpus count."""
    count: int
    tokens: tuple[str, ...]


@dataclass(frozen=True)
class JourneyVocabulary:
    station_budget: dict[str, StationBudget]   # station-type -> bar-proportion
    key_area_dwell: dict[str, float]           # home-relative roman -> bars-weighted share
    backbones: tuple[Backbone, ...]            # common short itinerary shapes, by count
    typical_bars_per_area: int
    typical_key_areas: int
    # The share of key-area arrivals Bach approaches by the incoming key's APPLIED dominant
    # (`analysis.harmony.journey_approach`, harmonic_journey_spine.md S9): the rest pivot obliquely.
    applied_arrival_share: float


def load_journey_vocabulary(path: Path) -> JourneyVocabulary:
    """Parse and validate the mined vocabulary. Throws on any structural fault."""
    assert path.exists(), (
        f"journey vocabulary not found: {path} -- run tools/mine_prelude_journey.py --slice preludes"
    )
    with path.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"{path}: top level must be a mapping"

    budget: dict[str, StationBudget] = _load_station_budget(data=data, path=path)
    dwell: dict[str, float] = _load_key_area_dwell(data=data, path=path)
    backbones: tuple[Backbone, ...] = _load_backbones(data=data, path=path)
    bars_per_area, areas = _load_size(data=data, path=path)

    return JourneyVocabulary(
        applied_arrival_share=_load_applied_share(data=data, path=path),
        station_budget=budget,
        key_area_dwell=dwell,
        backbones=backbones,
        typical_bars_per_area=bars_per_area,
        typical_key_areas=areas,
    )


def _fraction(row: dict, key: str, path: Path, where: str) -> float:
    v: object = row.get(key)
    assert isinstance(v, (int, float)) and 0.0 <= float(v) <= 1.0, (
        f"{path}: {where}.{key} = {v!r}, not a fraction in [0,1]"
    )
    return float(v)


def _load_station_budget(*, data: dict, path: Path) -> dict[str, StationBudget]:
    sp: object = data.get("station_proportions")
    assert isinstance(sp, dict), f"{path}: station_proportions must be a mapping"
    budget: dict[str, StationBudget] = {}
    for station in _STATIONS:
        row: object = sp.get(station)
        assert isinstance(row, dict), (
            f"{path}: station_proportions.{station} missing (need {sorted(_STATIONS)})"
        )
        budget[station] = StationBudget(
            median=_fraction(row, "median_low", path, f"station_proportions.{station}"),
            p10=_fraction(row, "p10", path, f"station_proportions.{station}"),
            p90=_fraction(row, "p90", path, f"station_proportions.{station}"),
        )
    return budget


def _load_key_area_dwell(*, data: dict, path: Path) -> dict[str, float]:
    raw: object = data.get("key_area_dwell_bars")
    assert isinstance(raw, dict) and raw, f"{path}: key_area_dwell_bars missing or empty"
    dwell: dict[str, float] = {}
    for token, row in raw.items():
        assert isinstance(row, dict), f"{path}: key_area_dwell_bars.{token} must be a mapping"
        dwell[str(token)] = _fraction(row, "share", path, f"key_area_dwell_bars.{token}")
    total: float = sum(dwell.values())
    assert 0.9 <= total <= 1.01, (
        f"{path}: key_area_dwell_bars shares sum to {total:.3f}, not ~1 -- the vocabulary is "
        f"incomplete (sharp tokens dropped by the emitter's #-quoting bug can cause this)"
    )
    return dwell


def _load_backbones(*, data: dict, path: Path) -> tuple[Backbone, ...]:
    raw: object = data.get("itinerary_backbones")
    assert isinstance(raw, list) and raw, f"{path}: itinerary_backbones missing or empty"
    out: list[Backbone] = []
    for entry in raw:
        assert isinstance(entry, dict) and "count" in entry and "shape" in entry, (
            f"{path}: each itinerary_backbone needs count + shape; got {entry!r}"
        )
        tokens: tuple[str, ...] = tuple(t.strip() for t in str(entry["shape"]).split("->"))
        assert all(tokens), f"{path}: empty token in backbone {entry['shape']!r}"
        assert int(entry["count"]) >= 1, f"{path}: backbone count must be >= 1; got {entry['count']!r}"
        out.append(Backbone(count=int(entry["count"]), tokens=tokens))
    return tuple(out)


def _load_applied_share(*, data: dict, path: Path) -> float:
    """`arrival_approach.applied.share`, checked against its own counts."""
    block: object = data.get("arrival_approach")
    assert isinstance(block, dict), (
        f"{path}: arrival_approach missing -- re-mine with tools/mine_prelude_journey.py (harmonic_journey_spine.md S9)")
    arrivals: object = block.get("arrivals")
    applied: object = block.get("applied")
    assert isinstance(arrivals, int) and arrivals >= 1 and isinstance(applied, dict), (
        f"{path}: arrival_approach needs a positive int `arrivals` and an `applied` mapping; got {block!r}")
    n: object = applied.get("n")
    share: float = _fraction(applied, "share", path, "arrival_approach.applied")
    assert isinstance(n, int) and 0 <= n <= arrivals and abs(share - n / arrivals) < 1e-4, (
        f"{path}: arrival_approach.applied {applied!r} disagrees with its {arrivals} arrivals")
    return share


def _load_size(*, data: dict, path: Path) -> tuple[int, int]:
    size: object = data.get("size")
    assert isinstance(size, dict), f"{path}: size block missing"
    bars_per_area: object = size.get("bars_per_area_median_low")
    areas: object = size.get("key_areas_per_prelude_median_low")
    assert isinstance(bars_per_area, int) and bars_per_area >= 1, (
        f"{path}: size.bars_per_area_median_low must be a positive int; got {bars_per_area!r}"
    )
    assert isinstance(areas, int) and areas >= 1, (
        f"{path}: size.key_areas_per_prelude_median_low must be a positive int; got {areas!r}"
    )
    return bars_per_area, areas
