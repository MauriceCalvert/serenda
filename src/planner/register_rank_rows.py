"""The RANK ROWS of the register hull artefact (`schema: ranks`; prelude_voices.md S4.3, S10 S1.0 C9): the rank list
and one movement row, split off `register_frame_load` (M008), which owns the file, its gates and its tables.

A row carries one parameter set per RANK, named in the artefact's `ranks` list ordered top -> bass (`top`, any
inner ranks, `bass`); the frame draw maps rank i to the scoring layout's i-th seated voice. One schema at every N,
and the fields only an inner rank gives meaning to are REQUIRED iff `len(ranks) >= 3` and refused below it (RQ14):
a row's `metre`, runner-state bars, homes and `phi`; a rank's `bar_median_home` and `reach`; the gaps' `outer`
row. A row names its movement by exactly one of `id` (the pre-#0484 canonical id the hand re-keyed 2-rank
artefacts keep as provenance, RQ14) or `movement` (a catalogue triple, never an id, #0484).

The one sanctioned imputation is `opening`/`gather` == null -> 0.0, the AR(1) open-at-home / gather-at-home
stationary null (design S6.6). Nothing else is imputed; every other value is typed and checked. A parameter set
names what it imputed (`VoiceParams.imputed`), so a reader that must count only what the miner STATED -- the
finals census's per-rank gather, since the S0 reader that kept the nulls retired into this loader (S2.2) -- reads
the imputation as one and never as a measured 0.0.
"""
from collections.abc import Mapping
from dataclasses import dataclass

from common.artefact_gates import ascending, count, exact_keys, number, optional
from common.constants_rank import RANK_BASS, RANK_ORDERS, RANK_TOP
from common.domain_register import REGISTER_SHAPE_CLASSES

SCHEMA_RANKS: str = "ranks"
INNER_RANKS_FROM: int = 3            # the rank count from which the inner-rank fields exist
STATE_NONE: str = "none"             # a runner state: no rank runs the figure
STATE_MULTI: str = "multi"           # a runner state: several do
OUTER_GAP: str = "outer"             # the top-to-bass gap row, named apart from the adjacent pairs
QUANTILE_COUNT: int = 3              # a gap row is [p10, p50, p90]
REACH_COUNT: int = 2                 # a reach row is [low, high]
_TRIPLE: int = 3                     # a catalogue triple is [catalog, number, ordinal]
_PARAM_KEYS = frozenset({"home", "home_sd", "shape", "apex_h", "apex_frac", "opening", "gather", "half_delta"})
_PARAM_KEYS_INNER = frozenset({"bar_median_home", "reach"})
_ROW_KEYS = frozenset({"work", "bars", "ranks", "gap_q"})
_ROW_KEYS_INNER = frozenset({"metre", "state_bars", "state_homes", "phi"})
_IDENTITY_KEYS = ("id", "movement")
_IMPUTED_KEYS = ("opening", "gather")   # the parameters whose null is imputed to 0.0 (module docstring)


@dataclass(frozen=True)
class VoiceParams:
    """One rank's register parameters in one movement."""
    home: float
    home_sd: float
    shape: str
    apex_h: float
    apex_frac: float
    opening: float     # null in the artefact -> 0.0 (open at home)
    gather: float      # null -> 0.0 (gather at home)
    half_delta: float | None                   # None where the miner's half-split measured nothing
    imputed: frozenset[str]                    # which of `opening`/`gather` were null and imputed to 0.0
    bar_median_home: float | None = None       # inner-rank schema only (N >= 3)
    reach: tuple[float, float] | None = None   # inner-rank schema only: bar-median p05/p95 about it


@dataclass(frozen=True)
class RegisterMovement:
    movement_id: int | None                    # the pre-#0484 id (hand re-keyed 2-rank rows), else None
    movement: tuple[str, str, int] | None      # the catalogue triple, else None
    work: str
    bars: int
    params: Mapping[str, VoiceParams]          # rank -> its parameters, in rank order
    gap_q: Mapping[str, tuple[float, ...]]     # adjacent pair (and `outer` at N >= 3) -> [p10, p50, p90]
    metre: str | None = None                                         # N >= 3 only
    state_bars: Mapping[str, int] | None = None                      # N >= 3: runner state -> bars
    state_homes: Mapping[str, Mapping[str, float | None]] | None = None  # N >= 3: rank -> state -> home
    phi: Mapping[str, Mapping[str, float | None]] | None = None          # N >= 3: inner rank -> state -> phi


def rank_list(*, raw: object, source: str) -> tuple[str, ...]:
    """The artefact's ranks: distinct names, at least two, ordered top -> bass."""
    assert isinstance(raw, list) and all(isinstance(r, str) and r for r in raw), (
        f"{source}: ranks must be a list of rank names, got {raw!r}")
    ranks: tuple[str, ...] = tuple(raw)
    assert ranks in RANK_ORDERS, (
        f"{source}: ranks {list(ranks)} must be distinct and ordered top -> bass ({RANK_TOP!r} first, {RANK_BASS!r} "
        f"last, the named inner ranks between): one of {[list(o) for o in RANK_ORDERS]} (common.constants_rank)")
    return ranks


def inner(ranks: tuple[str, ...]) -> bool:
    """Whether the artefact has an inner rank, and so the inner-rank fields."""
    return len(ranks) >= INNER_RANKS_FROM


def gap_names(ranks: tuple[str, ...]) -> tuple[str, ...]:
    """'top_mid', 'mid_bass', ... then 'outer' when there is an inner rank (at N=2 the one pair IS the outer gap)."""
    return tuple(f"{a}_{b}" for a, b in zip(ranks, ranks[1:])) + ((OUTER_GAP,) if inner(ranks) else ())


def state_names(ranks: tuple[str, ...]) -> tuple[str, ...]:
    """The runner states a home is keyed by: each lone runner rank, no runner, or several runners."""
    return ranks + (STATE_NONE, STATE_MULTI)


def _home_null(*, raw: object, source: str) -> float:
    """The one imputation: null -> 0.0, AT home (the AR(1) stationary null); a value, a signed zero included, as is."""
    return 0.0 if raw is None else number(raw=raw, source=source)


def params(*, raw: object, ranks: tuple[str, ...], source: str) -> VoiceParams:
    d = exact_keys(raw=raw, keys=_PARAM_KEYS | (_PARAM_KEYS_INNER if inner(ranks) else frozenset()), source=source)
    assert d["shape"] in REGISTER_SHAPE_CLASSES, f"{source}: shape {d['shape']!r} not in {REGISTER_SHAPE_CLASSES}"
    frac = number(raw=d["apex_frac"], source=f"{source} apex_frac")
    assert 0.0 <= frac <= 1.0, f"{source}: apex_frac {frac} is a position in the movement, 0..1"
    return VoiceParams(
        home=number(raw=d["home"], source=f"{source} home"), home_sd=number(raw=d["home_sd"], source=f"{source} home_sd"),
        shape=str(d["shape"]), apex_h=number(raw=d["apex_h"], source=f"{source} apex_h"), apex_frac=frac,
        opening=_home_null(raw=d["opening"], source=f"{source} opening"),
        gather=_home_null(raw=d["gather"], source=f"{source} gather"),
        half_delta=optional(raw=d["half_delta"], source=f"{source} half_delta"),
        imputed=frozenset(k for k in _IMPUTED_KEYS if d[k] is None),
        bar_median_home=number(raw=d["bar_median_home"], source=f"{source} bar_median_home") if inner(ranks) else None,
        reach=tuple(ascending(raw=d["reach"], length=REACH_COUNT, source=f"{source} reach")) if inner(ranks) else None)  # type: ignore[arg-type]


def _identity(*, d: Mapping[str, object], source: str) -> tuple[int | None, tuple[str, str, int] | None]:
    named = [k for k in _IDENTITY_KEYS if k in d]
    assert len(named) == 1, f"{source}: a row names its movement by exactly one of {_IDENTITY_KEYS}, got {named}"
    if named[0] == "id":
        return count(raw=d["id"], source=f"{source} id"), None
    t = d["movement"]
    assert isinstance(t, list) and len(t) == _TRIPLE and isinstance(t[0], str) and isinstance(t[1], str) and (
        isinstance(t[2], int)), f"{source}: movement must be a [catalog, number, ordinal] triple, got {t!r}"
    assert d["work"] == f"{t[0]} {t[1]}", f"{source}: work {d['work']!r} does not name movement {t}'s work"
    return None, (t[0], t[1], t[2])


def _states(*, raw: object, ranks: tuple[str, ...], source: str) -> dict[str, float | None]:
    d = exact_keys(raw=raw, keys=frozenset(state_names(ranks)), source=source)
    return {s: optional(raw=v, source=f"{source}.{s}") for s, v in d.items()}


def movement(*, raw: object, ranks: tuple[str, ...], source: str) -> RegisterMovement:
    """One movement row: its identity, work, bars, a parameter set per rank, its gap quantiles and, at N >= 3,
    its metre, runner-state bars and homes, and each inner rank's phi."""
    keys = _ROW_KEYS | (_ROW_KEYS_INNER if inner(ranks) else frozenset())
    ident = frozenset(k for k in _IDENTITY_KEYS if isinstance(raw, dict) and k in raw)
    d = exact_keys(raw=raw, keys=keys | ident, source=source)
    assert isinstance(d["work"], str) and d["work"], f"{source}: work must name the movement's work, got {d['work']!r}"
    assert not inner(ranks) or (isinstance(d["metre"], str) and d["metre"].count("/") == 1), (
        f"{source}: metre {d.get('metre')!r} is not n/d")
    movement_id, triple = _identity(d=d, source=source)
    rows = exact_keys(raw=d["ranks"], keys=frozenset(ranks), source=f"{source} ranks")
    gaps = exact_keys(raw=d["gap_q"], keys=frozenset(gap_names(ranks)), source=f"{source} gap_q")
    many = inner(ranks)
    return RegisterMovement(
        movement_id=movement_id, movement=triple, work=str(d["work"]), bars=count(raw=d["bars"], source=f"{source} bars"),
        params={r: params(raw=rows[r], ranks=ranks, source=f"{source} {r}") for r in ranks},
        gap_q={g: ascending(raw=v, length=QUANTILE_COUNT, source=f"{source} gap_q.{g}") for g, v in gaps.items()},
        metre=str(d["metre"]) if many else None,
        state_bars={s: count(raw=v, source=f"{source} state_bars.{s}") for s, v in exact_keys(
            raw=d["state_bars"], keys=frozenset(state_names(ranks)), source=f"{source} state_bars").items()}
        if many else None,
        state_homes={r: _states(raw=v, ranks=ranks, source=f"{source} state_homes.{r}") for r, v in exact_keys(
            raw=d["state_homes"], keys=frozenset(ranks), source=f"{source} state_homes").items()} if many else None,
        phi={r: _states(raw=v, ranks=ranks, source=f"{source} phi.{r}") for r, v in exact_keys(
            raw=d["phi"], keys=frozenset(ranks[1:-1]), source=f"{source} phi").items()} if many else None)
