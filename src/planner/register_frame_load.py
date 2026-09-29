"""Loader for the S0 register hull artefact (data/mined/<slice>/register_frame.yaml,
grammar register_authority_specs.md S9.1), in the ROW schema (`schema: rows`, nvoice_parts.md S10.6 items 70-71):
one loader at every N, its entries (`register_rank_rows`) a parameter set per ROW, the rows named by the file's own
ordered `rows:` list. The FIRST row carries the frame's apex span and its quantile-drawn fields (apex_h, opening),
enforced here: the dispersion states `apex_h` and `opening` for that row alone. A file still carrying the pre-K7
`ranks:` is refused by name.

Absolutely defensive (CLAUDE.md): every level is validated by exact key-set equality, so an
unknown or missing key throws naming the file and the key rather than drawing a silent default.
The one sanctioned imputation is `opening`/`gather` == null -> 0.0 (`register_rank_rows`). Population below
HULL_MIN_POPULATION throws UNLESS a `floor_exception` ruling is stamped (the 15 two-part inventions, operator
ruling 2026-08-27). No work may hold more than HULL_MAX_WORK_SHARE of the entries: the hull blend's quote gate
(axis_draw.axis_quote) relies on that bound to stay unreachable, and this is the one artefact that reaches the
gate. The planner_axes loader that also asserted it was refused and deleted 2026-09-15 (planner_authority_rejected.md
S9).

What differs with the row count is the inner rows' own data, required iff `len(rows) >= 3` (RQ14): the seam
bounds are CORPUS-WIDE by event kind at two rows (reach is physical) and PER ROW from three, where a kind no
movement exercised is stamped empty (n 0, null quantiles); the `floors` table, keyed by the bar set each floor was
read on, exists only from three. `dispersion` holds `home_<row>` for every row and `apex_h`/`opening` for the
first row. The 3-row artefact, `data/mined/preludes_3v/register_frame.yaml` (promoted from the S0 staging at S2.2,
R7 ruled (b)), is mined by `tools/mine_register_frame_ranks.py --voices 3` and read only here: its S0 reader
retired into this one, and the S0 census tools read it here too.
"""
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from common.artefact_gates import assert_population_floor, count, exact_keys, number, optional, unique_yaml
from common.constants import HULL_MAX_WORK_SHARE, MINED_DIR
from common.domain_register import REGISTER_EVENT_KINDS
from planner.register_rank_rows import SCHEMA_ROWS, RegisterMovement, movement, row_list
from planner.register_rows_inner import inner

_MINED_DIR: Path = MINED_DIR
# The file every slice folder holds its register frame under, at every row count: stated here, where it is read,
# and imported by the tools that write it (tools/mine_register_frame_ranks.py) or pin it (the S0 censuses).
REGISTER_FRAME_FILE: str = "register_frame.yaml"
_TOP_KEYS = frozenset({"corpus_stamp", "schema", "slice", "population", "rows", "apex_h_log_slope",
                       "movements", "seam_bounds", "dispersion"})
_TOP_KEYS_INNER = frozenset({"floors"})
_BOUND_KEYS = frozenset({"p50", "p95", "p99", "n", "trusted"})
# The bar sets a floor reading is stamped on: each floor on the bars its own definition names, and both on the
# lone-runner bars in which every row sounds (frame_ranks_report.yaml `floor_bar_sets`).
FLOOR_BAR_SETS: tuple[str, ...] = ("each_floor_own_bars", "all_sounding_bars")
_FLOOR_KEYS = frozenset({"companion_companion", "companion_runner"})
_DISPERSION_APEX_ROW = ("apex_h", "opening")      # dispersion prefixes stated for the first (apex) row only


@dataclass(frozen=True)
class SeamBound:
    p50: float | None      # None only on an empty kind (n 0), which a per-row table may stamp
    p95: float | None
    p99: float | None
    n: int
    trusted: bool


@dataclass(frozen=True)
class RankFloors:
    """The per-row floors of a 3-row artefact (the name predates the row schema; K8 deletes them)."""
    companion_companion: Mapping[str, float]              # lone outer runner row -> A2 floor (p10)
    companion_runner: Mapping[str, Mapping[str, float]]   # runner row -> adjacent companion -> R7(b) floor


@dataclass(frozen=True)
class RegisterArtefact:
    corpus: CorpusStampFields
    slice_name: str
    population: int
    rows: tuple[str, ...]
    apex_h_log_slope: float
    floor_exception: str | None
    movements: tuple[RegisterMovement, ...]
    seam_bounds: dict[str, SeamBound]                       # two rows: corpus-wide by kind; else empty
    row_seam_bounds: Mapping[str, Mapping[str, SeamBound]]  # three or more: row -> kind; else empty
    floors: Mapping[str, RankFloors]                        # three or more: bar set -> floors; else empty
    dispersion: dict[str, float]

    @property
    def apex_row(self) -> str:
        """The row carrying the frame's apex span and its quantile-drawn fields (apex_h, opening): the FIRST row,
        the schema rule this loader enforces through the dispersion (module docstring)."""
        return self.rows[0]


def _bound(*, raw: object, source: str) -> SeamBound:
    d = exact_keys(raw=raw, keys=_BOUND_KEYS, source=source)
    n = count(raw=d["n"], source=f"{source} n")
    q = [optional(raw=d[k], source=f"{source} {k}") for k in ("p50", "p95", "p99")]
    assert (n == 0 and all(v is None for v in q)) or (n > 0 and all(v is not None for v in q)), (
        f"{source}: an empty kind (n 0) has null quantiles and a measured one all three; got n={n} {q}")
    assert isinstance(d["trusted"], bool) and (n > 0 or not d["trusted"]), f"{source}: trusted must be a bool, false if n=0"
    return SeamBound(p50=q[0], p95=q[1], p99=q[2], n=n, trusted=d["trusted"])


def _bounds(*, raw: object, source: str, measured: bool) -> dict[str, SeamBound]:
    """One bound per event kind; *measured* (the corpus-wide 2-row table) refuses an empty kind, which only a
    per-row table may stamp (an event no movement exercised in that row)."""
    kinds = exact_keys(raw=raw, keys=frozenset(REGISTER_EVENT_KINDS), source=source)
    out = {k: _bound(raw=v, source=f"{source}.{k}") for k, v in kinds.items()}
    assert not measured or all(b.n > 0 for b in out.values()), (
        f"{source}: every corpus-wide seam kind is measured (n > 0); the empty kinds are {[k for k, b in out.items() if b.n == 0]}")
    return out


def _floors(*, raw: object, rows: tuple[str, ...], source: str) -> RankFloors:
    d = exact_keys(raw=raw, keys=_FLOOR_KEYS, source=source)
    pairs = exact_keys(raw=d["companion_companion"], keys=frozenset((rows[0], rows[-1])),
                       source=f"{source}.companion_companion")
    runner = exact_keys(raw=d["companion_runner"], keys=frozenset(rows), source=f"{source}.companion_runner")
    adjacent = {r: frozenset(rows[j] for j in (i - 1, i + 1) if 0 <= j < len(rows)) for i, r in enumerate(rows)}
    return RankFloors(
        companion_companion={r: number(raw=v, source=f"{source}.companion_companion.{r}") for r, v in pairs.items()},
        companion_runner={r: {c: number(raw=v, source=f"{source}.companion_runner.{r}.{c}") for c, v in exact_keys(
            raw=runner[r], keys=adjacent[r], source=f"{source}.companion_runner.{r}").items()} for r in rows})


def _gates(*, movements: tuple[RegisterMovement, ...], population: int, src: str) -> None:
    assert movements and len(movements) == population, f"{src}: population {population} != {len(movements)} entries"
    names = [m.movement_id if m.movement is None else m.movement for m in movements]
    assert len(set(names)) == len(names), f"{src}: a movement appears twice: {sorted(str(n) for n in names)}"
    top_work, top_count = Counter(m.work for m in movements).most_common(1)[0]
    assert top_count <= HULL_MAX_WORK_SHARE * population, (
        f"{src}: work {top_work!r} holds {top_count} of {population} movements, above "
        f"HULL_MAX_WORK_SHARE ({HULL_MAX_WORK_SHARE}); the hull blend draws from at least two "
        f"works (axis_draw.axis_quote), and a slice this dominated by one work can exhaust "
        f"that draw -- mine a slice spread over more works")


def load_register_frame(*, slice_name: str) -> RegisterArtefact:
    """Load and validate data/mined/<slice_name>/REGISTER_FRAME_FILE."""
    path = _MINED_DIR / slice_name / REGISTER_FRAME_FILE
    assert path.exists(), (
        f"no register hull artefact at {path}. A 2-row artefact (preludes, inventions) is a hand re-key of the "
        f"2026-08-03 mine (RQ14; by row name at the parts core's K7) -- restore it from git; re-running "
        f"tools\\mine_register_frame.py changes its values (#0484), and that is the ruled, ear-gated re-mine "
        f"(algorithmic_fingerprints.md S5.1 item 9), never a refresh. The 3-row artefact (preludes_3v) is mined: "
        f".venv\\Scripts\\python.exe tools\\mine_register_frame_ranks.py --db <main checkout>\\corpus\\canonical.db "
        f"--voices 3")
    return parse_register_frame(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                                source=str(path))


def parse_register_frame(*, raw: object, source: str) -> RegisterArtefact:
    """Validate a parsed row-schema artefact; throws naming the key on any defect."""
    assert not (isinstance(raw, dict) and "ranks" in raw), (
        f"{source}: carries `ranks:`, the pre-K7 rank schema; the register frame is keyed by ROW name since the "
        f"parts core's K7 (`rows:` and every table keyed top -> upper, mid -> middle, bass -> lower, values "
        f"unchanged; nvoice_parts.md S10.6 item 70)")
    rows = row_list(raw=raw.get("rows") if isinstance(raw, dict) else None, source=f"{source} rows")
    many = inner(rows)
    d = exact_keys(raw=raw, keys=_TOP_KEYS | (_TOP_KEYS_INNER if many else frozenset()), source=source,
                   optional=frozenset({"floor_exception"}))
    assert d["schema"] == SCHEMA_ROWS, f"{source}: schema {d['schema']!r} is not {SCHEMA_ROWS!r}"
    assert isinstance(d["slice"], str) and d["slice"], f"{source}: slice must be named, got {d['slice']!r}"
    floor_exception = d.get("floor_exception")
    population = count(raw=d["population"], source=f"{source} population")
    assert_population_floor(population=population, floor_exception=floor_exception, source=source)
    assert isinstance(d["movements"], list), f"{source}: movements must be a list"
    movements = tuple(movement(raw=m, rows=rows, source=f"{source} movement {i}") for i, m in enumerate(d["movements"]))
    _gates(movements=movements, population=population, src=source)
    names = tuple(f"home_{r}" for r in rows) + tuple(f"{p}_{rows[0]}" for p in _DISPERSION_APEX_ROW)
    by_row = exact_keys(raw=d["seam_bounds"], keys=frozenset(rows), source=f"{source} seam_bounds") if many else {}
    return RegisterArtefact(
        corpus=parse_corpus_stamp(raw=d["corpus_stamp"], source=f"{source} corpus_stamp"),
        slice_name=d["slice"], population=population, rows=rows,
        apex_h_log_slope=number(raw=d["apex_h_log_slope"], source=f"{source} apex_h_log_slope"),
        floor_exception=None if floor_exception is None else str(floor_exception), movements=movements,
        seam_bounds={} if many else _bounds(raw=d["seam_bounds"], source=f"{source} seam_bounds", measured=True),
        row_seam_bounds={r: _bounds(raw=v, source=f"{source} seam_bounds.{r}", measured=False)
                         for r, v in by_row.items()},
        floors={s: _floors(raw=v, rows=rows, source=f"{source} floors.{s}") for s, v in exact_keys(
            raw=d["floors"], keys=frozenset(FLOOR_BAR_SETS), source=f"{source} floors").items()} if many else {},
        dispersion={k: number(raw=v, source=f"{source} dispersion.{k}") for k, v in exact_keys(
            raw=d["dispersion"], keys=frozenset(names), source=f"{source} dispersion").items()})
