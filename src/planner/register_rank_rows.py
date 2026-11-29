"""The ROWS of the register hull artefact (`schema: rows`; nvoice_parts.md S2.4 ex. 1, S10.6 items 70-71): the row
list and one movement's entry, split off `register_frame_load` (M008), which owns the file, its gates and its tables.

The artefact names its ROWS in `rows:`, its own ordered list of distinct names (`[upper, lower]`; the 3-row
`preludes_3v`, `[upper, middle, lower]`): the names a formation's parts read their homes by (`home: {kind:
artefact_row, row: <name>}`), never a rank a seat is inferred from. The order is data, and one rule reads it: the
FIRST row carries the frame's apex span and its quantile-drawn fields (apex_h, opening), applied by the draw to the
part whose home row it is (`RegisterArtefact.apex_row`). Until the parts core's K7 the rows were ranks named top ->
bass (`schema: ranks`, prelude_voices.md S10 S1.0 C9); K7 re-keyed them by name (top -> upper, mid -> middle,
bass -> lower), every value unchanged.

A movement entry carries one parameter set per ROW and a gap entry per ADJACENT row pair: one schema at every N.
The S2 inner-row fields -- an entry's `metre`, runner-state bars, homes and `phi`, a row's `bar_median_home` and
`reach`, the gaps' `outer` entry -- and with them the runner-state and gap names a row could not spell, were split
out of this schema at the parts core's K8 (nvoice_parts.md S9.1 S43) into the STAGED
`data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`, values unchanged, which only the kept S0 census tools
read (`tools/research/register_frame_ranks_load.py`); a field the schema no longer carries is refused as an unknown key. One
returned at KB3.8a.1 (S10.6 item 224), renamed for what it now is: from three rows each parameter set states its
`member_band`, the row's bar-median p05/p95 re-expressed about its `home` (the band a secondary's member seats are
drawn in); a 2-row artefact never states it. An
entry names its movement by exactly one of `id` (the pre-#0484 canonical id the hand re-keyed 2-row artefacts keep
as provenance, RQ14) or `movement` (a catalogue triple, never an id, #0484).

The one sanctioned imputation is `opening`/`gather` == null -> 0.0, the AR(1) open-at-home / gather-at-home
stationary null (design S6.6). Nothing else is imputed; every other value is typed and checked. A parameter set
names what it imputed (`VoiceParams.imputed`), so a reader that must count only what the miner STATED -- the
finals census's per-row gather, since the S0 reader that kept the nulls retired into this loader (S2.2) -- reads
the imputation as one and never as a measured 0.0.
"""
from collections.abc import Mapping
from dataclasses import dataclass

from common.artefact_gates import ascending, count, exact_keys, number, optional
from common.domain_register import REGISTER_SHAPE_CLASSES

SCHEMA_ROWS: str = "rows"
QUANTILE_COUNT: int = 3              # a gap entry is [p10, p50, p90]
_ROW_COUNTS: tuple[int, ...] = (2, 3)   # the row counts an artefact is mined at; a count nothing mines is refused
_TRIPLE: int = 3                     # a catalogue triple is [catalog, number, ordinal]
_PARAM_KEYS = frozenset({"home", "home_sd", "shape", "apex_h", "apex_frac", "opening", "gather", "half_delta"})
# A row's MEMBER BAND, stated from three rows only (KB3.8a.1, nvoice_parts.md S10.6 item 224): the bar-median p05/p95
# about the row's home, the band a secondary's member seats are drawn in (prelude_voices.md S4.5).
_BAND_KEY: str = "member_band"
_BAND_ROWS_FROM: int = 3
_BAND_LENGTH: int = 2                # [lo, hi]
_ENTRY_KEYS = frozenset({"work", "bars", "rows", "gap_q"})
_IDENTITY_KEYS = ("id", "movement")
_IMPUTED_KEYS = ("opening", "gather")   # the parameters whose null is imputed to 0.0 (module docstring)


@dataclass(frozen=True)
class VoiceParams:
    """One row's register parameters in one movement."""
    home: float
    home_sd: float
    shape: str
    apex_h: float
    apex_frac: float
    opening: float     # null in the artefact -> 0.0 (open at home)
    gather: float      # null -> 0.0 (gather at home)
    half_delta: float | None                   # None where the miner's half-split measured nothing
    imputed: frozenset[str]                    # which of `opening`/`gather` were null and imputed to 0.0
    member_band: tuple[float, float] | None = None   # (lo, hi) about `home`, from three rows; None at two


@dataclass(frozen=True)
class RegisterMovement:
    movement_id: int | None                    # the pre-#0484 id (hand re-keyed 2-row entries), else None
    movement: tuple[str, str, int] | None      # the catalogue triple, else None
    work: str
    bars: int
    params: Mapping[str, VoiceParams]          # row -> its parameters, in row order
    gap_q: Mapping[str, tuple[float, ...]]     # adjacent row pair -> [p10, p50, p90]


def row_list(*, raw: object, source: str) -> tuple[str, ...]:
    """The artefact's rows: its own ordered list of 2 or 3 distinct names, each a lowercase word. The first carries
    the apex span and the quantile-drawn fields (module docstring)."""
    assert isinstance(raw, list) and all(isinstance(r, str) and r.isascii() and r.isidentifier() and r == r.lower()
                                         for r in raw), (
        f"{source}: rows must be a list of row names (lowercase words, e.g. [upper, lower]), got {raw!r}")
    rows: tuple[str, ...] = tuple(raw)
    assert len(rows) in _ROW_COUNTS and len(set(rows)) == len(rows), (
        f"{source}: rows {list(rows)} must be {' or '.join(map(str, _ROW_COUNTS))} distinct names; the first row "
        f"carries the apex span")
    return rows


def gap_names(rows: tuple[str, ...]) -> tuple[str, ...]:
    """One gap entry per adjacent row pair, in row order: 'upper_middle', 'middle_lower', ... (at N=2 the one
    pair)."""
    return tuple(f"{a}_{b}" for a, b in zip(rows, rows[1:]))


def _home_null(*, raw: object, source: str) -> float:
    """The one imputation: null -> 0.0, AT home (the AR(1) stationary null); a value, a signed zero included, as is."""
    return 0.0 if raw is None else number(raw=raw, source=source)


def params(*, raw: object, source: str, banded: bool) -> VoiceParams:
    """One row's parameter set; *banded* (an artefact of `_BAND_ROWS_FROM` rows or more) requires its member band,
    which a 2-row artefact never states."""
    d = exact_keys(raw=raw, keys=_PARAM_KEYS | ({_BAND_KEY} if banded else set()), source=source)
    assert d["shape"] in REGISTER_SHAPE_CLASSES, f"{source}: shape {d['shape']!r} not in {REGISTER_SHAPE_CLASSES}"
    frac = number(raw=d["apex_frac"], source=f"{source} apex_frac")
    assert 0.0 <= frac <= 1.0, f"{source}: apex_frac {frac} is a position in the movement, 0..1"
    band = ascending(raw=d[_BAND_KEY], length=_BAND_LENGTH, source=f"{source} {_BAND_KEY}") if banded else None
    assert band is None or band[0] <= 0.0 <= band[1], (
        f"{source}: member_band {band} must bracket the row's home (lo <= 0 <= hi). The band is the p05/p95 of the "
        f"row's bar medians, taken about its bar-median home and re-expressed about its M1 `home`, so the bracket is "
        f"a measured property, not one guaranteed by construction: a re-mine breaking it needs a ruling on the band's "
        f"definition (nvoice_parts.md S10.6 item 224), never a loosened assert")
    return VoiceParams(
        home=number(raw=d["home"], source=f"{source} home"), home_sd=number(raw=d["home_sd"], source=f"{source} home_sd"),
        shape=str(d["shape"]), apex_h=number(raw=d["apex_h"], source=f"{source} apex_h"), apex_frac=frac,
        opening=_home_null(raw=d["opening"], source=f"{source} opening"),
        gather=_home_null(raw=d["gather"], source=f"{source} gather"),
        half_delta=optional(raw=d["half_delta"], source=f"{source} half_delta"),
        imputed=frozenset(k for k in _IMPUTED_KEYS if d[k] is None),
        member_band=None if band is None else (band[0], band[1]))


def _identity(*, d: Mapping[str, object], source: str) -> tuple[int | None, tuple[str, str, int] | None]:
    named = [k for k in _IDENTITY_KEYS if k in d]
    assert len(named) == 1, f"{source}: an entry names its movement by exactly one of {_IDENTITY_KEYS}, got {named}"
    if named[0] == "id":
        return count(raw=d["id"], source=f"{source} id"), None
    t = d["movement"]
    assert isinstance(t, list) and len(t) == _TRIPLE and isinstance(t[0], str) and isinstance(t[1], str) and (
        isinstance(t[2], int)), f"{source}: movement must be a [catalog, number, ordinal] triple, got {t!r}"
    assert d["work"] == f"{t[0]} {t[1]}", f"{source}: work {d['work']!r} does not name movement {t}'s work"
    return None, (t[0], t[1], t[2])


def movement(*, raw: object, rows: tuple[str, ...], source: str) -> RegisterMovement:
    """One movement entry: its identity, work, bars, a parameter set per row and its adjacent gaps' quantiles."""
    ident = frozenset(k for k in _IDENTITY_KEYS if isinstance(raw, dict) and k in raw)
    d = exact_keys(raw=raw, keys=_ENTRY_KEYS | ident, source=source)
    assert isinstance(d["work"], str) and d["work"], f"{source}: work must name the movement's work, got {d['work']!r}"
    movement_id, triple = _identity(d=d, source=source)
    sets = exact_keys(raw=d["rows"], keys=frozenset(rows), source=f"{source} rows")
    gaps = exact_keys(raw=d["gap_q"], keys=frozenset(gap_names(rows)), source=f"{source} gap_q")
    return RegisterMovement(
        movement_id=movement_id, movement=triple, work=str(d["work"]), bars=count(raw=d["bars"], source=f"{source} bars"),
        params={r: params(raw=sets[r], source=f"{source} {r}", banded=len(rows) >= _BAND_ROWS_FROM) for r in rows},
        gap_q={g: ascending(raw=v, length=QUANTILE_COUNT, source=f"{source} gap_q.{g}") for g, v in gaps.items()})
