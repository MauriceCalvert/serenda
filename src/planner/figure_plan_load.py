"""Load the FIGURE PLAN table (`data/mined/<slice>/figure_plan.yaml`, `tools/research/mine_keyboard_texture.py`).

How the right hand restates its figure, bar by bar, per metre (scarlatti_genre.md S2.7): the bar-pair tiers, the
restatement chain, the shifts, how a non-restating bar's figure recurs and keeps its rhythm, the bar cells with
their counts, and the left hand's bar cells and how often a bar keeps the bar before's rhythm. Absolutely defensive: external data, every level checked by exact key set, every count consistent.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from common.constants_form import FIGURE_RESTATED_TIERS as RESTATED, FIGURE_TIERS as _TIERS
from axis_draw.axis_artefact import parse_corpus_stamp
from common.artefact_gates import count, exact_keys, unique_yaml
from common.constants import MINED_DIR

FIGURE_PLAN_FILE: str = "figure_plan.yaml"


@dataclass(frozen=True)
class Share:
    """`hits` of `n`."""
    n: int
    hits: int

    @property
    def p(self) -> float:
        return self.hits / self.n


@dataclass(frozen=True)
class MetreFigures:
    """One metre's measured figure facts."""
    after_restated: Share                       # restated, given the bar before restated
    after_other: Share                          # restated, given it did not
    recur: Share                                # a non-restating bar's figure sounded earlier
    rhythm_kept: Share                          # a non-restating bar kept the bar before's rhythm
    shifts: Mapping[int, int]                   # restatement shift (diatonic steps) -> count
    cells: tuple[tuple[tuple[Fraction, ...], int], ...]   # (cell, count), commonest first
    lower_kept: Share                              # a left-hand bar kept the bar before's rhythm
    lower_cells: tuple[tuple[tuple[Fraction, ...], int], ...]   # the left hand's (cell, count), commonest first


def _share(*, raw: object, keys: tuple[str, str], source: str) -> Share:
    fields: dict = exact_keys(raw=raw, keys=frozenset(keys), source=source)
    n: int = count(raw=fields[keys[0]], source=f"{source}.{keys[0]}")
    hits: int = count(raw=fields[keys[1]], source=f"{source}.{keys[1]}")
    assert n >= 1 and hits <= n, f"{source}: needs 1 <= n and {keys[1]} <= n, got {n} and {hits}"
    return Share(n=n, hits=hits)


def _cell(*, raw: object, bar: Fraction, source: str) -> tuple[tuple[Fraction, ...], int]:
    fields: dict = exact_keys(raw=raw, keys=frozenset({"cell", "n"}), source=source)
    durs: object = fields["cell"]
    assert isinstance(durs, list) and durs and all(isinstance(d, str) for d in durs), (
        f"{source}.cell: expected a non-empty list of fraction strings, got {durs!r}")
    cell: tuple[Fraction, ...] = tuple(Fraction(d) for d in durs)
    assert all(d > 0 for d in cell) and sum(cell, Fraction(0)) == bar, (
        f"{source}.cell: {list(durs)} is not a positive bar of {bar}; re-run tools/research/mine_keyboard_texture.py")
    return cell, count(raw=fields["n"], source=f"{source}.n")


def _cells(*, raw: object, bar: Fraction, source: str) -> tuple[tuple[tuple[Fraction, ...], int], ...]:
    assert isinstance(raw, list) and raw, f"{source}: expected a non-empty list"
    return tuple(_cell(raw=c, bar=bar, source=f"{source}[{i}]") for i, c in enumerate(raw))


def _metre(*, raw: object, metre: str, source: str) -> MetreFigures:
    fields: dict = exact_keys(raw=raw, keys=frozenset(
        {"movements", "tiers", "chain", "shifts", "recur", "rhythm_kept", "cells", "lower_part"}), source=source)
    count(raw=fields["movements"], source=f"{source}.movements")
    tiers: dict = exact_keys(raw=fields["tiers"], keys=frozenset(_TIERS), source=f"{source}.tiers")
    restated: int = sum(count(raw=tiers[t], source=f"{source}.tiers.{t}") for t in RESTATED)
    others: int = sum(count(raw=tiers[t], source=f"{source}.tiers.{t}") for t in _TIERS if t not in RESTATED)
    chain: dict = exact_keys(raw=fields["chain"], keys=frozenset({"after_restated", "after_other"}),
                             source=f"{source}.chain")
    shifts_raw: object = fields["shifts"]
    assert isinstance(shifts_raw, dict) and shifts_raw and all(isinstance(k, int) for k in shifts_raw), (
        f"{source}.shifts: expected a non-empty mapping of integer steps to counts, got {shifts_raw!r}")
    shifts: dict[int, int] = {k: count(raw=v, source=f"{source}.shifts.{k}") for k, v in shifts_raw.items()}
    assert sum(shifts.values()) == restated, (
        f"{source}: {sum(shifts.values())} shifts for {restated} restated pairs; re-run tools/research/mine_keyboard_texture.py")
    recur: Share = _share(raw=fields["recur"], keys=("n", "earlier"), source=f"{source}.recur")
    kept: Share = _share(raw=fields["rhythm_kept"], keys=("n", "kept"), source=f"{source}.rhythm_kept")
    assert recur.n == others == kept.n, (
        f"{source}: recur n {recur.n}, rhythm_kept n {kept.n} and the non-restating pairs {others} must agree")
    num, den = (int(x) for x in metre.split("/"))
    bar: Fraction = Fraction(num, den)
    hand: dict = exact_keys(raw=fields["lower_part"], keys=frozenset({"kept", "cells"}), source=f"{source}.lower_part")
    return MetreFigures(
        after_restated=_share(raw=chain["after_restated"], keys=("n", "restated"), source=f"{source}.chain.after_restated"),
        after_other=_share(raw=chain["after_other"], keys=("n", "restated"), source=f"{source}.chain.after_other"),
        recur=recur, rhythm_kept=kept, shifts=shifts,
        cells=_cells(raw=fields["cells"], bar=bar, source=f"{source}.cells"),
        lower_kept=_share(raw=hand["kept"], keys=("n", "kept"), source=f"{source}.lower_part.kept"),
        lower_cells=_cells(raw=hand["cells"], bar=bar, source=f"{source}.lower_part.cells"))


def parse_figure_plan(*, raw: object, metre: tuple[int, int], source: str) -> MetreFigures:
    """The table's entry for *metre*, validated; refuses anything off-schema with a message naming the field."""
    fields: dict = exact_keys(raw=raw, keys=frozenset({"corpus_stamp", "metres"}), source=source)
    parse_corpus_stamp(raw=fields["corpus_stamp"], source=f"{source}.corpus_stamp")
    metres: object = fields["metres"]
    key: str = f"{metre[0]}/{metre[1]}"
    assert isinstance(metres, dict) and key in metres, (
        f"{source}: no figure table for metre {key} (it holds {sorted(metres) if isinstance(metres, dict) else metres!r}"
        f"); compose in a measured metre or re-mine")
    return _metre(raw=metres[key], metre=key, source=f"{source}.metres.{key}")


def load_figure_plan(*, slice_name: str, metre: tuple[int, int]) -> MetreFigures:
    """Load and validate data/mined/<slice_name>/figure_plan.yaml for *metre*."""
    assert slice_name and not any(c in slice_name for c in "/\\") and slice_name not in (".", ".."), (
        f"figure_plan must name one slice folder under data/mined, got {slice_name!r}; fix the genre file")
    path = MINED_DIR / slice_name / FIGURE_PLAN_FILE
    assert path.exists(), (
        f"no figure plan at {path}; mine it: .venv\\Scripts\\python.exe tools\\research\\mine_keyboard_texture.py "
        f"--db <main checkout>\\corpus\\scarlatti.db")
    return parse_figure_plan(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path)),
                             metre=metre, source=str(path))
