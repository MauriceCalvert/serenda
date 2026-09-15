"""Loader for the S0 register hull artefact (data/mined/<slice>/register_frame.yaml,
grammar register_authority_specs.md S9.1).

Absolutely defensive (CLAUDE.md): every level is validated by exact key-set equality, so an
unknown or missing key throws naming the file and the key rather than drawing a silent default.
The one sanctioned imputation is `opening`/`gather` == null -> 0.0, the AR(1) open-at-home /
gather-at-home stationary null (design S6.6) -- a suppressed opening IS the null, not missing
data. Population below HULL_MIN_POPULATION throws UNLESS a `floor_exception` ruling is stamped
(the 15 two-part inventions, operator ruling 2026-08-27). No work may hold more than
HULL_MAX_WORK_SHARE of the rows: the hull blend's quote gate (axis_draw.axis_quote) relies on that
bound to stay unreachable, and this is the one artefact that reaches the gate. The planner_axes
loader that also asserted it was refused and deleted 2026-09-15 (planner_authority_rejected.md S9).
"""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import yaml

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from common.constants import HULL_MAX_WORK_SHARE, HULL_MIN_POPULATION
from common.domain_register import REGISTER_SHAPE_CLASSES

_MINED_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "mined"
_TOP_KEYS = frozenset({"corpus_stamp", "slice", "population", "apex_h_log_slope",
                       "movements", "seam_bounds", "dispersion"})
_MOVEMENT_KEYS = frozenset({"id", "work", "bars", "voices", "gap_q"})
_VOICE_KEYS = frozenset({"upper", "lower"})
_PARAM_KEYS = frozenset({"home", "home_sd", "shape", "apex_h", "apex_frac",
                         "opening", "gather", "half_delta"})
_BOUND_KINDS = frozenset({"continuation", "entry", "sequence_walk", "exchange", "gather"})
_BOUND_KEYS = frozenset({"p50", "p95", "p99", "n", "trusted"})
_DISPERSION_KEYS = frozenset({"home_upper", "home_lower", "apex_h_upper", "opening_upper"})


@dataclass(frozen=True)
class VoiceParams:
    home: float
    home_sd: float
    shape: str
    apex_h: float
    apex_frac: float
    opening: float     # null in the artefact -> 0.0 (open at home)
    gather: float      # null -> 0.0 (gather at home)
    half_delta: float


@dataclass(frozen=True)
class RegisterMovement:
    movement_id: int
    work: str
    bars: int
    upper: VoiceParams
    lower: VoiceParams


@dataclass(frozen=True)
class SeamBound:
    p50: float
    p95: float
    p99: float
    n: int
    trusted: bool


@dataclass(frozen=True)
class RegisterArtefact:
    corpus: CorpusStampFields
    slice_name: str
    population: int
    apex_h_log_slope: float
    floor_exception: str | None
    movements: tuple[RegisterMovement, ...]
    seam_bounds: dict[str, SeamBound]
    dispersion: dict[str, float]


def _exact(*, raw: object, keys: frozenset[str], source: str, optional: frozenset[str] = frozenset()) -> dict:
    assert isinstance(raw, dict), f"{source}: expected a mapping, got {type(raw).__name__}"
    present = set(raw)
    assert keys <= present <= keys | optional, (
        f"{source}: keys {sorted(present)} != required {sorted(keys)}"
        f"{' (optional ' + str(sorted(optional)) + ')' if optional else ''}")
    return raw


def _params(*, raw: object, source: str) -> VoiceParams:
    d = _exact(raw=raw, keys=_PARAM_KEYS, source=source)
    assert d["shape"] in REGISTER_SHAPE_CLASSES, (
        f"{source}: shape {d['shape']!r} not in {REGISTER_SHAPE_CLASSES}")
    opening = 0.0 if d["opening"] is None else float(d["opening"])
    gather = 0.0 if d["gather"] is None else float(d["gather"])
    return VoiceParams(home=float(d["home"]), home_sd=float(d["home_sd"]), shape=str(d["shape"]),
                       apex_h=float(d["apex_h"]), apex_frac=float(d["apex_frac"]),
                       opening=opening, gather=gather, half_delta=float(d["half_delta"]))


def _movement(*, raw: object, source: str) -> RegisterMovement:
    d = _exact(raw=raw, keys=_MOVEMENT_KEYS, source=source)
    voices = _exact(raw=d["voices"], keys=_VOICE_KEYS, source=f"{source} voices")
    return RegisterMovement(
        movement_id=int(d["id"]), work=str(d["work"]), bars=int(d["bars"]),
        upper=_params(raw=voices["upper"], source=f"{source} upper"),
        lower=_params(raw=voices["lower"], source=f"{source} lower"))


def _bound(*, raw: object, source: str) -> SeamBound:
    d = _exact(raw=raw, keys=_BOUND_KEYS, source=source)
    return SeamBound(p50=float(d["p50"]), p95=float(d["p95"]), p99=float(d["p99"]),
                     n=int(d["n"]), trusted=bool(d["trusted"]))


def load_register_frame(*, slice_name: str) -> RegisterArtefact:
    """Load and validate data/mined/<slice_name>/register_frame.yaml. Throws naming the file
    and key on any defect; accepts an under-floor population only under a floor_exception stamp."""
    path = _MINED_DIR / slice_name / "register_frame.yaml"
    assert path.exists(), (
        f"no register hull artefact at {path}; mine it from the main checkout with "
        f"tools\\mine_register_frame.py --db corpus\\canonical.db --slice <genre>, where <genre> is "
        f"the GENRE whose register slice folder is {slice_name!r} (the miner maps genre->folder, "
        f"e.g. --slice prelude writes the 'preludes' artefact) -- NOT --slice {slice_name}, which "
        f"selects no movements")
    src = str(path)
    raw = _exact(raw=yaml.safe_load(path.read_text(encoding="utf-8")),
                 keys=_TOP_KEYS, source=src, optional=frozenset({"floor_exception"}))
    floor_exception = raw.get("floor_exception")
    population = int(raw["population"])
    assert population >= HULL_MIN_POPULATION or floor_exception, (
        f"{src}: population {population} < HULL_MIN_POPULATION {HULL_MIN_POPULATION} and no "
        f"floor_exception ruling stamped")
    movements = tuple(_movement(raw=m, source=f"{src} movement {i}")
                      for i, m in enumerate(raw["movements"]))
    assert len(movements) == population, (
        f"{src}: population {population} != {len(movements)} movement rows")
    assert movements, f"{src}: no movement rows; a hull artefact needs a population"
    top_work, top_count = Counter(m.work for m in movements).most_common(1)[0]
    assert top_count <= HULL_MAX_WORK_SHARE * population, (
        f"{src}: work {top_work!r} holds {top_count} of {population} movements, above "
        f"HULL_MAX_WORK_SHARE ({HULL_MAX_WORK_SHARE}); the hull blend draws from at least two "
        f"works (axis_draw.axis_quote), and a slice this dominated by one work can exhaust "
        f"that draw -- mine a slice spread over more works")
    bounds = {k: _bound(raw=v, source=f"{src} seam_bounds.{k}")
              for k, v in _exact(raw=raw["seam_bounds"], keys=_BOUND_KINDS, source=f"{src} seam_bounds").items()}
    dispersion = {k: float(v) for k, v in
                  _exact(raw=raw["dispersion"], keys=_DISPERSION_KEYS, source=f"{src} dispersion").items()}
    return RegisterArtefact(
        corpus=parse_corpus_stamp(raw=raw["corpus_stamp"], source=f"{src} corpus_stamp"),
        slice_name=str(raw["slice"]), population=population,
        apex_h_log_slope=float(raw["apex_h_log_slope"]),
        floor_exception=None if floor_exception is None else str(floor_exception),
        movements=movements, seam_bounds=bounds, dispersion=dispersion)
