"""Loader for the Adagio BODY's witness rows (docs/Tier3_Design/toccata.md S6h): one `adagio_body` row per chordal
Adagio of Bach's manualiter toccatas, mined into a `data/mined/<slice>/` file by `tools/research/mine_toccata_adagios.py`.

A row is the measured facts of one Adagio from its first bar to its home close, each its own: its length, the keys it
dwells in, its suspensions (a bar, by place), the top line's notes a bar over its chordal bars and in the two bars
before the close, who moves alone over its body, the inner parts' value, the top's gaps above the next note down and
its arch. The sectional Form draws one row whole (`planner.body_draw`). Beside the rows, the `cells` vocabulary
(`planner.cell_rows`, S6i.3), the `recit_cells` vocabulary read from 903/1's Recitativ (S6l), and the `fast_cells`
vocabulary read from the fast sections' counterpoint (S6n).

Absolutely defensive (CLAUDE.md): every level is validated by exact key-set equality and every value by type and range,
so a malformed artefact throws naming the file, the row and the key.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from axis_draw.axis_artefact import CorpusStampFields, parse_corpus_stamp
from common.artefact_gates import count, exact_keys, unique_yaml
from common.constants_sweep import APPROACH_BARS as _APPROACH_BARS
from planner.cell_rows import CellRow, cell_row
from planner.opening_witness_fields import parse_bars, parse_counts, parse_metre, parse_share, parse_value

_SCHEMA: str = "witnesses"
_TOP_KEYS: frozenset[str] = frozenset({"corpus_stamp", "schema", "slice", "tool", "adagio_body", "cells",
                                       "recit_cells", "fast_cells"})
_ROW_KEYS: frozenset[str] = frozenset({"work", "metre", "key", "bars", "body_bars", "key_areas", "suspensions_per_bar",
                                       "suspension_places", "top_onsets", "approach_onsets", "movers", "inner_value",
                                       "runner_gap", "runner_apex_at", "runner_start_height"})
_PLACES: frozenset[str] = frozenset({"top", "inner", "bass"})
_GAP_KEYS: frozenset[str] = frozenset({"min", "median", "max", "n"})
# The diatonic keys of a MINOR home, the only areas the miner writes (every row's Adagio is in a minor key): the
# relative (III), the subdominant (iv), the dominant minor (v), the submediant (bVI) and the relative's dominant (VII).
MINOR_AREAS: frozenset[str] = frozenset({"i", "III", "iv", "v", "bVI", "VII"})


@dataclass(frozen=True)
class BodyRow:
    work: str
    metre: tuple[int, int]
    body_bars: int                              # the Adagio to its home close, less T1's opening bars
    key_areas: tuple[tuple[str, int], ...]      # (minor-home label, whole bars), in order, summing to body_bars
    suspensions: dict[str, int]                 # count by place: top, inner, bass
    bars: int                                   # the Adagio to its home close: the suspensions' denominator
    top_onsets: int                             # the top line's notes a bar, median over the chordal bars
    approach_onsets: tuple[int, int]            # ... in the two bars before the home close
    movers: dict[str, int]                      # who moves alone over the body: notes by place (top, inner, bass)
    inner_value: Fraction
    runner_gap_min: int
    runner_gap_median: int                      # the top above the next note down: its usual place over the support
    runner_apex_at: float
    runner_start_height: float

    def rate(self, *places: str) -> float:
        """Suspensions a bar in *places*."""
        return sum(self.suspensions[p] for p in places) / self.bars


@dataclass(frozen=True)
class BodyWitnesses:
    corpus: CorpusStampFields
    slice_name: str
    adagio_body: tuple[BodyRow, ...]
    cells: tuple[CellRow, ...]                  # the half-bar cell vocabulary (S6i.3)
    recit_cells: tuple[CellRow, ...]            # 903/1's Recitativ half bars: the RECIT kind's vocabulary (S6l)
    fast_cells: tuple[CellRow, ...]             # the fast sections' counterpoint half bars: the COUNTER kind's (S6n)


def _areas(raw: object, *, body: int, source: str) -> tuple[tuple[str, int], ...]:
    assert isinstance(raw, list) and raw, f"{source}: key_areas must be a non-empty list of [label, bars]"
    out: list[tuple[str, int]] = []
    for i, area in enumerate(raw):
        assert isinstance(area, list) and len(area) == 2 and area[0] in MINOR_AREAS, (
            f"{source}[{i}]: a key area is [label, bars], label one of {sorted(MINOR_AREAS)}, got {area!r}")
        bars: int = count(raw=area[1], source=f"{source}[{i}].bars")
        assert bars > 0, f"{source}[{i}]: an area lasts, got {bars} bars"
        out.append((str(area[0]), bars))
    assert sum(b for _l, b in out) == body, (
        f"{source}: the key areas' bars {[b for _l, b in out]} must sum to the body's {body}: one key a body bar")
    return tuple(out)


def body_row(raw: object, *, source: str) -> BodyRow:
    row = exact_keys(raw=raw, keys=_ROW_KEYS, source=source)
    places = exact_keys(raw=row["suspension_places"], keys=_PLACES, source=f"{source}.suspension_places")
    gap = exact_keys(raw=row["runner_gap"], keys=_GAP_KEYS, source=f"{source}.runner_gap")
    approach = parse_counts(row["approach_onsets"], source=f"{source}.approach_onsets")
    assert len(approach) == _APPROACH_BARS and all(n >= 1 for n in approach), (
        f"{source}: approach_onsets gives the top's notes in the {_APPROACH_BARS} bars before the close, got {approach}")
    bars: int = parse_bars(row["bars"], source=f"{source}.bars")
    body: int = count(raw=row["body_bars"], source=f"{source}.body_bars")
    assert 0 < body < bars, f"{source}: body_bars {body} must be positive and under the Adagio's {bars} bars"
    top: int = count(raw=row["top_onsets"], source=f"{source}.top_onsets")
    assert top >= 1, f"{source}: a chordal bar sounds its top, got {top} notes"
    movers = exact_keys(raw=row["movers"], keys=_PLACES, source=f"{source}.movers")
    return BodyRow(
        work=str(row["work"]), metre=parse_metre(row["metre"], source=f"{source}.metre"), body_bars=body,
        key_areas=_areas(row["key_areas"], body=body, source=f"{source}.key_areas"),
        suspensions={p: count(raw=places[p], source=f"{source}.suspension_places.{p}") for p in sorted(_PLACES)},
        bars=bars, top_onsets=top, approach_onsets=(approach[0], approach[1]),
        movers={p: count(raw=movers[p], source=f"{source}.movers.{p}") for p in sorted(_PLACES)},
        inner_value=parse_value(row["inner_value"], source=f"{source}.inner_value"),
        runner_gap_min=count(raw=gap["min"], source=f"{source}.runner_gap.min"),
        runner_gap_median=count(raw=gap["median"], source=f"{source}.runner_gap.median"),
        runner_apex_at=parse_share(row["runner_apex_at"], source=f"{source}.runner_apex_at"),
        runner_start_height=parse_share(row["runner_start_height"], source=f"{source}.runner_start_height"))


def load_body_witnesses(path: Path) -> BodyWitnesses:
    """The witness rows of *path*, validated; refused naming the file, the row and the key."""
    source: str = str(path)
    raw = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=source), keys=_TOP_KEYS,
                     source=source)
    assert raw["schema"] == _SCHEMA, f"{source}: schema {raw['schema']!r} is not {_SCHEMA!r}"
    rows, cells, recit, fast = raw["adagio_body"], raw["cells"], raw["recit_cells"], raw["fast_cells"]
    assert all(isinstance(x, list) and x for x in (rows, cells, recit, fast)), (
        f"{source}: adagio_body, cells, recit_cells and fast_cells must be non-empty lists of rows")
    return BodyWitnesses(
        corpus=parse_corpus_stamp(raw=raw["corpus_stamp"], source=f"{source}: corpus_stamp"),
        slice_name=str(raw["slice"]),
        adagio_body=tuple(body_row(r, source=f"{source}: adagio_body[{i}]") for i, r in enumerate(rows)),
        cells=tuple(cell_row(c, source=f"{source}: cells[{i}]") for i, c in enumerate(cells)),
        recit_cells=tuple(cell_row(c, source=f"{source}: recit_cells[{i}]") for i, c in enumerate(recit)),
        fast_cells=tuple(cell_row(c, source=f"{source}: fast_cells[{i}]") for i, c in enumerate(fast)))
