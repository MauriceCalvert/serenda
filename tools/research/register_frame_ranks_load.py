"""register_frame_ranks_load -- the tools-side reader of the STAGED rank fields of the 3-row register frame.

`data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml` holds what the parts core's K8 took out of the
engine's row schema (nvoice_parts.md S9.1 S43-S44, S10.6 items 77-78): per movement its metre, the runner-state
bars and homes and each inner row's phi; per row its bar-median home and reach; the outer gap; and the rank floors,
keyed by the bar set each was read on. The promoted 3-row artefact `data/mined/preludes_3v/register_frame.yaml` was
SPLIT mechanically at K8, every value unchanged, and `tools/research/mine_register_frame_ranks.py --voices 3` writes both
files from one run since (keyed by catalogue triple, a re-mine of one corpus build reproduces them: KB3.8a.1's did).
Two fields also return, re-expressed, to the promoted file at KB3.8a.1 (S10.6 item 224): each row's reach as its
`member_band` and the ruled (`all_sounding_bars`) floors as `companion_floors`. Production never reads THIS file:
the kept S0 census tools (`census_nvoice_seats`, `nvoice_finals_census`) read these fields here, and the rows, the
gather, the imputed flag and the corpus stamp through production's `planner.register_frame_load`.

The two files are JOINED one to one: the staged file carries the promoted file's corpus stamp, slice and rows, and
its movements are the promoted file's catalogue triples in the promoted file's order. `load_frame_ranks` refuses any
other pairing, so a census never reads the rank fields of one mine beside the rows of another.

Absolutely defensive: every level by exact key-set equality and every value by type -- the gates production's
loader held for these fields until K8. A runner STATE is named by the lone runner's row, `none` or `multi`, and the
gap entry `outer` sits beside the adjacent pairs, so no row may spell any of the three (the reserved-name gate that
left the row schema with them). Nothing is imputed: a state home or phi measured on too few bars stays None.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from common.artefact_gates import ascending, count, exact_keys, number, optional, unique_yaml
from planner.register_frame_load import RegisterArtefact
from planner.register_rank_rows import QUANTILE_COUNT, row_list

from nvoice_movement_key import key_from_triple
from nvoice_provenance import staged_dir

RANKS_TOPIC: str = "frame_ranks_3v"          # the staged topic the miner's 3-row run writes into
RANKS_FILE: str = "register_frame_ranks.yaml"
SCHEMA_FRAME_RANKS: str = "frame_ranks"
STATE_NONE: str = "none"                     # a runner state: no row runs the figure
STATE_MULTI: str = "multi"                   # a runner state: several do
OUTER_GAP: str = "outer"                     # the first-to-last gap, beside the row schema's adjacent pairs
# The bar sets a floor reading is stamped on: each floor on the bars its own definition names, and both on the
# lone-runner bars in which every row sounds (frame_ranks_report.yaml `floor_bar_sets`).
FLOOR_BAR_SETS: tuple[str, ...] = ("each_floor_own_bars", "all_sounding_bars")
_ROWS_FROM: int = 3                          # the rank fields are an inner row's: they exist from three rows
_REACH_COUNT: int = 2                        # a reach is [low, high]
_RESERVED = frozenset({STATE_NONE, STATE_MULTI, OUTER_GAP})
_TOP_KEYS = frozenset({"corpus_stamp", "schema", "slice", "rows", "movements", "floors"})
_ENTRY_KEYS = frozenset({"movement", "metre", "rows", "gap_q", "state_bars", "state_homes", "phi"})
_ROW_KEYS = frozenset({"bar_median_home", "reach"})
_FLOOR_KEYS = frozenset({"companion_companion", "companion_runner"})


@dataclass(frozen=True)
class RankRow:
    bar_median_home: float           # median of the row's duration-weighted bar medians
    reach: tuple[float, float]       # bar-median p05/p95 about it


@dataclass(frozen=True)
class RankFloors:
    companion_companion: Mapping[str, float]              # lone outer runner row -> A2 floor (p10)
    companion_runner: Mapping[str, Mapping[str, float]]   # runner row -> adjacent companion -> R7(b) floor


@dataclass(frozen=True)
class RankMovement:
    movement: tuple[str, str, int]                          # the catalogue triple, the join key
    metre: str
    rows: Mapping[str, RankRow]
    outer_gap_q: tuple[float, ...]                          # first-to-last gap [p10, p50, p90]
    state_bars: Mapping[str, int]                           # runner state -> bars
    state_homes: Mapping[str, Mapping[str, float | None]]   # row -> runner state -> home
    phi: Mapping[str, Mapping[str, float | None]]           # inner row -> runner state -> phi


@dataclass(frozen=True)
class FrameRanks:
    corpus: CorpusStampFields
    slice_name: str
    rows: tuple[str, ...]
    movements: tuple[RankMovement, ...]         # in the promoted file's order
    floors: Mapping[str, RankFloors]           # bar set (FLOOR_BAR_SETS) -> that reading's floors


def state_names(rows: tuple[str, ...]) -> tuple[str, ...]:
    """The runner states a home is keyed by: each lone runner row, no runner, or several runners."""
    return rows + (STATE_NONE, STATE_MULTI)


def ranks_artefact() -> Path:
    """Where the miner writes the staged rank fields and `load_frame_ranks` reads them."""
    return staged_dir(RANKS_TOPIC) / RANKS_FILE


def _states(*, raw: object, rows: tuple[str, ...], source: str) -> dict[str, float | None]:
    d = exact_keys(raw=raw, keys=frozenset(state_names(rows)), source=source)
    return {s: optional(raw=v, source=f"{source}.{s}") for s, v in d.items()}


def _row(*, raw: object, source: str) -> RankRow:
    d = exact_keys(raw=raw, keys=_ROW_KEYS, source=source)
    reach = ascending(raw=d["reach"], length=_REACH_COUNT, source=f"{source} reach")
    return RankRow(bar_median_home=number(raw=d["bar_median_home"], source=f"{source} bar_median_home"),
                   reach=(reach[0], reach[1]))


def _movement(*, raw: object, rows: tuple[str, ...], source: str) -> RankMovement:
    d = exact_keys(raw=raw, keys=_ENTRY_KEYS, source=source)
    key = key_from_triple(d["movement"], source=f"{source} movement")
    assert isinstance(d["metre"], str) and d["metre"].count("/") == 1, f"{source}: metre {d['metre']!r} is not n/d"
    gaps = exact_keys(raw=d["gap_q"], keys=frozenset({OUTER_GAP}), source=f"{source} gap_q")
    return RankMovement(
        movement=(key.catalog, key.number, key.ordinal), metre=d["metre"],
        rows={r: _row(raw=v, source=f"{source} rows.{r}") for r, v in exact_keys(
            raw=d["rows"], keys=frozenset(rows), source=f"{source} rows").items()},
        outer_gap_q=ascending(raw=gaps[OUTER_GAP], length=QUANTILE_COUNT, source=f"{source} gap_q.{OUTER_GAP}"),
        state_bars={s: count(raw=v, source=f"{source} state_bars.{s}") for s, v in exact_keys(
            raw=d["state_bars"], keys=frozenset(state_names(rows)), source=f"{source} state_bars").items()},
        state_homes={r: _states(raw=v, rows=rows, source=f"{source} state_homes.{r}") for r, v in exact_keys(
            raw=d["state_homes"], keys=frozenset(rows), source=f"{source} state_homes").items()},
        phi={r: _states(raw=v, rows=rows, source=f"{source} phi.{r}") for r, v in exact_keys(
            raw=d["phi"], keys=frozenset(rows[1:-1]), source=f"{source} phi").items()})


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


def parse_frame_ranks(*, raw: object, source: str) -> FrameRanks:
    """Validate a parsed staged rank-fields file; throws naming the key on any defect."""
    d = exact_keys(raw=raw, keys=_TOP_KEYS, source=source)
    assert d["schema"] == SCHEMA_FRAME_RANKS, f"{source}: schema {d['schema']!r} is not {SCHEMA_FRAME_RANKS!r}"
    assert isinstance(d["slice"], str) and d["slice"], f"{source}: slice must name the promoted file's, got {d['slice']!r}"
    rows = row_list(raw=d["rows"], source=f"{source} rows")
    assert len(rows) >= _ROWS_FROM and not _RESERVED & set(rows), (
        f"{source}: rows {list(rows)} must be {_ROWS_FROM} or more (the rank fields are an inner row's), none of "
        f"{sorted(_RESERVED)} (a runner state or the outer gap spells those)")
    assert isinstance(d["movements"], list) and d["movements"], f"{source}: movements must be a non-empty list"
    return FrameRanks(
        corpus=parse_corpus_stamp(raw=d["corpus_stamp"], source=f"{source} corpus_stamp"), slice_name=d["slice"],
        rows=rows, movements=tuple(_movement(raw=m, rows=rows, source=f"{source} movement {i}")
                                   for i, m in enumerate(d["movements"])),
        floors={s: _floors(raw=v, rows=rows, source=f"{source} floors.{s}") for s, v in exact_keys(
            raw=d["floors"], keys=frozenset(FLOOR_BAR_SETS), source=f"{source} floors").items()})


def require_joined(*, ranks: FrameRanks, frame: RegisterArtefact, source: str) -> None:
    """Refuse rank fields that are not the promoted *frame*'s own: another corpus stamp, slice, row list, or
    movement list (by catalogue triple, in the promoted file's order)."""
    assert (ranks.corpus, ranks.slice_name, ranks.rows) == (frame.corpus, frame.slice_name, frame.rows), (
        f"{source}: stamped {ranks.corpus}, slice {ranks.slice_name!r}, rows {list(ranks.rows)}; the promoted "
        f"frame is {frame.corpus}, slice {frame.slice_name!r}, rows {list(frame.rows)} -- the two files are one "
        f"mine: regenerate both (tools\\research\\mine_register_frame_ranks.py --voices 3)")
    triples = [m.movement for m in frame.movements]
    assert [m.movement for m in ranks.movements] == triples, (
        f"{source}: movements {[m.movement for m in ranks.movements]} are not the promoted frame's {triples}, one "
        f"to one in its order -- the two files are one mine: regenerate both")


def load_frame_ranks(*, frame: RegisterArtefact) -> FrameRanks:
    """The staged rank fields of the promoted 3-row *frame* (production's `load_register_frame`), joined to it."""
    path = ranks_artefact()
    assert path.exists(), (
        f"no staged rank fields at {path}: they are mined with the promoted frame, never hand-written -- "
        f".venv\\Scripts\\python.exe tools\\research\\mine_register_frame_ranks.py --db <main checkout>\\corpus\\canonical.db "
        f"--voices 3 writes both files")
    ranks = parse_frame_ranks(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                              source=str(path))
    require_joined(ranks=ranks, frame=frame, source=str(path))
    return ranks
