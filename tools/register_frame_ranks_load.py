# lawcheck: M008 analysis tool -- the S0 rank register frame's one reader: a flat set of exact-key field validators, one per artefact level
"""register_frame_ranks_load -- read `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml` back.

Design: docs/Tier3_Design/prelude_voices.md revision 4, sec 4.3 (RegisterFrame gains `inner`: phi per
runner state, reach, adjacent gap quantiles) and Q4 (the 13 figural 3-voice preludes stand under a
stamped `floor_exception`, as `data/mined/inventions/register_frame.yaml` does for invention's 15).

Absolutely defensive, as `planner.register_frame_load` is: every level is checked by exact key-set
equality and every value by type, so a missing or unknown key throws naming the file and the key. The
S0 census (`tools/census_nvoice_seats.py`) reads the frame ONLY through this module. Nothing is imputed
here: a null `opening`/`gather`/`phi` stays None, and the reader that draws decides what it means.

`floors` is keyed by the BAR SET each floor was read on (`FLOOR_BAR_SETS`), because a floor without its
bar set is not a measurement: the A2 floor is read on bars where every rank sounds and the R7(b) floor was
first read on every bar where the adjacent companion sounds, and the two readings differ (the S0 verifier
finding). Both readings are stamped; which one a design row is entitled to is stated in the artefact's own
header and in `frame_ranks_report.yaml`, and the R7 ruling is not pre-empted here.

Movements are catalogue triples (`nvoice_corpus.key_from_triple`), never ids (#0484).
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

import yaml

from common.constants import HULL_MAX_WORK_SHARE, HULL_MIN_POPULATION
from common.domain_register import REGISTER_SHAPE_CLASSES

import nvoice_corpus as nc
from nvoice_rank import RANK_ORDERS

SCHEMA_RANKS = "ranks"
# A007: the rank vocabulary has ONE home, `nvoice_rank`; three S0 modules used to spell it apart.
STATE_NONE = "none"
STATE_MULTI = "multi"
OUTER_GAP = "outer"
SEAM_EVENTS = ("continuation", "entry", "sequence_walk", "exchange", "gather")
QUANTILE_COUNT = 3        # a gap row is [p10, p50, p90]
REACH_COUNT = 2           # a reach row is [low, high]
# The bar sets a floor reading is stamped on. [0] is the first staged reading, each floor on the bars its own
# definition names; [1] reads BOTH floors on one set, the lone-runner bars in which every rank sounds.
FLOOR_BAR_SETS: tuple[str, str] = ("each_floor_own_bars", "all_sounding_bars")
DISPERSION_PREFIX_PER_RANK = "home"                   # dispersion holds home_<rank> for every rank ...
DISPERSION_PREFIXES_TOP_RANK = ("apex_h", "opening")  # ... and these two for the top rank only
_TOP_KEYS = frozenset({"corpus_stamp", "schema", "slice", "population", "ranks", "apex_h_log_slope",
                       "movements", "seam_bounds", "floors", "dispersion"})
_STAMP_KEYS = frozenset({"schema", "db_label", "derivations"})
_MOVEMENT_KEYS = frozenset({"movement", "work", "bars", "metre", "ranks", "gap_q", "state_bars",
                            "state_homes", "phi"})
_PARAM_KEYS = frozenset({"home", "home_sd", "shape", "apex_h", "apex_frac", "opening", "gather",
                         "half_delta", "bar_median_home", "reach"})
_SEAM_KEYS = frozenset({"p50", "p95", "p99", "n", "trusted"})
_FLOOR_KEYS = frozenset({"companion_companion", "companion_runner"})


@dataclass(frozen=True)
class RankParams:
    home: float                  # M1: body mean of per-bar onset-mean centres
    home_sd: float
    shape: str
    apex_h: float
    apex_frac: float
    opening: float | None
    gather: float | None         # M5 final_rel_home
    half_delta: float | None
    bar_median_home: float       # rank schema: median of duration-weighted bar medians
    reach: tuple[float, float]   # bar-median p05/p95 about bar_median_home


@dataclass(frozen=True)
class RankMovement:
    key: nc.MovementKey
    work: str
    bars: int
    metre: str
    ranks: Mapping[str, RankParams]
    gap_q: Mapping[str, tuple[float, float, float]]
    state_bars: Mapping[str, int]
    state_homes: Mapping[str, Mapping[str, float | None]]   # rank -> runner state -> home
    phi: Mapping[str, Mapping[str, float | None]]           # inner rank -> runner state -> phi


@dataclass(frozen=True)
class SeamRow:
    p50: float | None
    p95: float | None
    p99: float | None
    n: int
    trusted: bool


@dataclass(frozen=True)
class RankFloors:
    companion_companion: Mapping[str, float]          # lone runner rank -> A2 floor (p10)
    companion_runner: Mapping[str, Mapping[str, float]]  # runner rank -> adjacent companion -> R7(b) floor


@dataclass(frozen=True)
class RankFrameArtefact:
    corpus: Mapping[str, object]
    slice_name: str
    population: int
    ranks: tuple[str, ...]
    apex_h_log_slope: float
    floor_exception: str | None
    movements: tuple[RankMovement, ...]
    seam_bounds: Mapping[str, Mapping[str, SeamRow]]
    floors: Mapping[str, RankFloors]     # bar set (FLOOR_BAR_SETS) -> that reading's floors
    dispersion: Mapping[str, float]


def dispersion_names(ranks: tuple[str, ...]) -> tuple[str, ...]:
    """The dispersion keys the miner writes: home_<rank> per rank, then apex_h and opening on the top rank."""
    return tuple(f"{DISPERSION_PREFIX_PER_RANK}_{r}" for r in ranks) + tuple(
        f"{p}_{ranks[0]}" for p in DISPERSION_PREFIXES_TOP_RANK)


def adjacent_gap_names(ranks: tuple[str, ...]) -> tuple[str, ...]:
    """'top_mid', 'mid_bass', ... then 'outer' when there is an inner rank."""
    pairs = tuple(f"{a}_{b}" for a, b in zip(ranks, ranks[1:]))
    return pairs + ((OUTER_GAP,) if len(ranks) > len(RANK_ORDERS[0]) else ())


def state_names(ranks: tuple[str, ...]) -> tuple[str, ...]:
    """Runner states a home is keyed by: each lone runner rank, no runner, or several runners."""
    return ranks + (STATE_NONE, STATE_MULTI)


def _exact(raw: object, keys: frozenset[str], source: str) -> dict:
    assert isinstance(raw, dict), f"{source}: expected a mapping, got {type(raw).__name__}"
    assert set(raw) == set(keys), f"{source}: keys {sorted(raw)} != required {sorted(keys)}"
    return raw


def _number(raw: object, source: str) -> float:
    assert isinstance(raw, (int, float)) and not isinstance(raw, bool), f"{source}: expected a number, got {raw!r}"
    assert math.isfinite(raw), f"{source}: {raw!r} is not finite"
    return float(raw)


def _optional(raw: object, source: str) -> float | None:
    return None if raw is None else _number(raw, source)


def _count(raw: object, source: str) -> int:
    assert isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0, f"{source}: expected a count, got {raw!r}"
    return raw


def _row(raw: object, length: int, source: str) -> tuple[float, ...]:
    assert isinstance(raw, list) and len(raw) == length, f"{source}: expected a list of {length} numbers, got {raw!r}"
    values = tuple(_number(v, f"{source}[{i}]") for i, v in enumerate(raw))
    assert list(values) == sorted(values), f"{source}: quantiles must ascend, got {list(values)}"
    return values


def _params(raw: object, source: str) -> RankParams:
    d = _exact(raw, _PARAM_KEYS, source)
    assert d["shape"] in REGISTER_SHAPE_CLASSES, f"{source}: shape {d['shape']!r} not in {REGISTER_SHAPE_CLASSES}"
    lo, hi = _row(d["reach"], REACH_COUNT, f"{source} reach")
    frac = _number(d["apex_frac"], f"{source} apex_frac")
    assert 0.0 <= frac <= 1.0, f"{source}: apex_frac {frac} is a position in the movement, 0..1"
    return RankParams(home=_number(d["home"], f"{source} home"), home_sd=_number(d["home_sd"], f"{source} home_sd"),
                      shape=str(d["shape"]), apex_h=_number(d["apex_h"], f"{source} apex_h"), apex_frac=frac,
                      opening=_optional(d["opening"], f"{source} opening"), gather=_optional(d["gather"], f"{source} gather"),
                      half_delta=_optional(d["half_delta"], f"{source} half_delta"),
                      bar_median_home=_number(d["bar_median_home"], f"{source} bar_median_home"), reach=(lo, hi))


def _state_map(raw: object, ranks: tuple[str, ...], source: str) -> dict[str, float | None]:
    d = _exact(raw, frozenset(state_names(ranks)), source)
    return {s: _optional(v, f"{source}.{s}") for s, v in d.items()}


def _movement(raw: object, ranks: tuple[str, ...], source: str) -> RankMovement:
    d = _exact(raw, _MOVEMENT_KEYS, source)
    key = nc.key_from_triple(d["movement"], source=f"{source} movement")
    assert isinstance(d["work"], str) and d["work"] == f"{key.catalog} {key.number}", (
        f"{source}: work {d['work']!r} does not name movement {key.label}'s work")
    assert isinstance(d["metre"], str) and d["metre"].count("/") == 1, f"{source}: metre {d['metre']!r} is not n/d"
    rank_rows = _exact(d["ranks"], frozenset(ranks), f"{source} ranks")
    gaps = _exact(d["gap_q"], frozenset(adjacent_gap_names(ranks)), f"{source} gap_q")
    bars = _exact(d["state_bars"], frozenset(state_names(ranks)), f"{source} state_bars")
    homes = _exact(d["state_homes"], frozenset(ranks), f"{source} state_homes")
    phi = _exact(d["phi"], frozenset(ranks[1:-1]), f"{source} phi")
    return RankMovement(
        key=key, work=d["work"], bars=_count(d["bars"], f"{source} bars"), metre=d["metre"],
        ranks={r: _params(rank_rows[r], f"{source} {r}") for r in ranks},
        gap_q={g: _row(v, QUANTILE_COUNT, f"{source} gap_q.{g}") for g, v in gaps.items()},  # type: ignore[misc]
        state_bars={s: _count(v, f"{source} state_bars.{s}") for s, v in bars.items()},
        state_homes={r: _state_map(v, ranks, f"{source} state_homes.{r}") for r, v in homes.items()},
        phi={r: _state_map(v, ranks, f"{source} phi.{r}") for r, v in phi.items()})


def _seams(raw: object, ranks: tuple[str, ...], source: str) -> dict[str, dict[str, SeamRow]]:
    by_rank = _exact(raw, frozenset(ranks), source)
    out: dict[str, dict[str, SeamRow]] = {}
    for rank, events in by_rank.items():
        rows = _exact(events, frozenset(SEAM_EVENTS), f"{source}.{rank}")
        out[rank] = {}
        for event, row in rows.items():
            where = f"{source}.{rank}.{event}"
            d = _exact(row, _SEAM_KEYS, where)
            n = _count(d["n"], f"{where} n")
            quantiles = [_optional(d[k], f"{where} {k}") for k in ("p50", "p95", "p99")]
            assert (n == 0 and all(q is None for q in quantiles)) or (n > 0 and all(q is not None for q in quantiles)), (
                f"{where}: an empty type (n=0) has null quantiles and a measured one has all three; got n={n} {quantiles}")
            assert isinstance(d["trusted"], bool), f"{where}: trusted must be a bool"
            out[rank][event] = SeamRow(quantiles[0], quantiles[1], quantiles[2], n, d["trusted"])
    return out


def _stamp(raw: object, source: str) -> dict[str, object]:
    """The corpus stamp's keys AND value types: `analysis.io.corpus_provenance.to_json`'s record shape."""
    d = _exact(raw, _STAMP_KEYS, source)
    for name in ("schema", "db_label"):
        assert isinstance(d[name], str) and d[name], f"{source}: {name} must be a non-empty string, got {d[name]!r}"
    derivations = d["derivations"]
    assert isinstance(derivations, list), f"{source}: derivations must be a list, got {type(derivations).__name__}"
    for i, row in enumerate(derivations):
        assert isinstance(row, str) and row, f"{source}: derivations[{i}] must be a non-empty string, got {row!r}"
    return d


def _floors(raw: object, ranks: tuple[str, ...], source: str) -> RankFloors:
    d = _exact(raw, _FLOOR_KEYS, source)
    outer = frozenset((ranks[0], ranks[-1])) if len(ranks) > len(RANK_ORDERS[0]) else frozenset()
    pairs = _exact(d["companion_companion"], outer, f"{source}.companion_companion")
    runner = _exact(d["companion_runner"], frozenset(ranks), f"{source}.companion_runner")
    by_runner: dict[str, dict[str, float]] = {}
    for i, rank in enumerate(ranks):
        adjacent = frozenset(ranks[j] for j in (i - 1, i + 1) if 0 <= j < len(ranks))
        row = _exact(runner[rank], adjacent, f"{source}.companion_runner.{rank}")
        by_runner[rank] = {c: _number(v, f"{source}.companion_runner.{rank}.{c}") for c, v in row.items()}
    return RankFloors(companion_companion={r: _number(v, f"{source}.companion_companion.{r}") for r, v in pairs.items()},
                      companion_runner=by_runner)


def parse_rank_frame(raw: object, *, source: str) -> RankFrameArtefact:
    """Validate a parsed rank frame. Throws naming the key on any defect."""
    d = _exact(raw, _TOP_KEYS | ({"floor_exception"} if isinstance(raw, dict) and "floor_exception" in raw else set()),
               source)
    assert d["schema"] == SCHEMA_RANKS, f"{source}: schema {d['schema']!r} is not {SCHEMA_RANKS!r}"
    stamp = _stamp(d["corpus_stamp"], f"{source} corpus_stamp")
    ranks = tuple(d["ranks"]) if isinstance(d["ranks"], list) else ()
    assert ranks in RANK_ORDERS, f"{source}: ranks {d['ranks']!r} must be one of {RANK_ORDERS}"
    population = _count(d["population"], f"{source} population")
    exception = d.get("floor_exception")
    assert exception is None or (isinstance(exception, str) and exception), f"{source}: floor_exception must name a ruling"
    assert population >= HULL_MIN_POPULATION or exception, (
        f"{source}: population {population} < HULL_MIN_POPULATION {HULL_MIN_POPULATION} and no floor_exception ruling stamped")
    assert isinstance(d["movements"], list), f"{source}: movements must be a list"
    movements = tuple(_movement(m, ranks, f"{source} movement {i}") for i, m in enumerate(d["movements"]))
    assert movements and len(movements) == population, f"{source}: population {population} != {len(movements)} movement rows"
    assert len({m.key for m in movements}) == len(movements), f"{source}: a movement appears twice"
    work, count = Counter(m.work for m in movements).most_common(1)[0]
    assert count <= HULL_MAX_WORK_SHARE * population, (
        f"{source}: work {work!r} holds {count} of {population} rows, above HULL_MAX_WORK_SHARE {HULL_MAX_WORK_SHARE}")
    assert isinstance(d["slice"], str) and d["slice"], f"{source}: slice must be named"
    dispersion = _exact(d["dispersion"], frozenset(dispersion_names(ranks)), f"{source} dispersion")
    readings = _exact(d["floors"], frozenset(FLOOR_BAR_SETS), f"{source} floors")
    return RankFrameArtefact(
        corpus=dict(stamp), slice_name=d["slice"], population=population, ranks=ranks,
        apex_h_log_slope=_number(d["apex_h_log_slope"], f"{source} apex_h_log_slope"),
        floor_exception=exception, movements=movements, seam_bounds=_seams(d["seam_bounds"], ranks, f"{source} seam_bounds"),
        floors={s: _floors(readings[s], ranks, f"{source} floors.{s}") for s in FLOOR_BAR_SETS},
        dispersion={k: _number(v, f"{source} dispersion.{k}") for k, v in dispersion.items()})


def load_rank_frame(path: Path) -> RankFrameArtefact:
    assert path.is_file(), (
        f"no rank frame at {path}; mine it with .venv\\Scripts\\python.exe tools\\mine_register_frame_ranks.py "
        f"--db <main checkout>\\corpus\\canonical.db --voices 3")
    return parse_rank_frame(yaml.safe_load(path.read_text(encoding="utf-8")), source=str(path))
