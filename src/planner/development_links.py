"""The TRADE LINK draw: how much free material runs between two statements of the ground.

The corpus population is S0's measured entry spacing (`data/mined/<slice>/entry_spacing.yaml`).
A trade cell is `[entry: entry_bars][link: L]`, so the quantity wanted is the free material
between two consecutive statements -- `L = gap - subject`, over the ruled population, keeping the
strictly positive values (a `pile` gap yields zero or less: that IS the pile).

**Not `links_in_ground`** (session S2's correction, 2026-09-19). That key is every gap classed
`link` as an ONSET-TO-ONSET distance, so drawing it would make every episode one whole subject too
long -- a 2x error on the duetti. And the `link` CLASS is the one-subject-wide window
`0 < L < subject`: five of the inventions' six values fall below MIN_EPISODE_BARS, and normalised
by the subject the pooled sixteen are roughly uniform -- a window, not a mode. The positive series
subsumes that class as its low tail and is populated for every slice (n = 30 / 15 / 15).

The blend is the register frame's hull discipline (R5) on one axis: k works, simplex weights
capped so no single movement's fingerprint can dominate.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from axis_draw.axis_hull import simplex_weights
from common.constants import HULL_BLEND_K, HULL_MAX_WEIGHT
from common.constants_root import _ROOT

_MINED: Path = _ROOT / "data" / "mined"
_TABLE: str = "entry_spacing.yaml"
_EXPOSITION: str = "exposition"


@dataclass(frozen=True)
class LinkDraw:
    """The k works this piece blends, their weights, and each one's link population in bars."""
    members: tuple[str, ...]
    weights: tuple[float, ...]
    populations: tuple[tuple[Fraction, ...], ...]

    def __post_init__(self) -> None:
        assert len(self.members) == len(self.weights) == len(self.populations), (
            f"{len(self.members)} members, {len(self.weights)} weights, "
            f"{len(self.populations)} populations")
        assert self.members, "a link draw with no members"


def _document(*, slice_name: str, path: Path | None) -> dict:
    where: Path = path if path is not None else _MINED / slice_name / _TABLE
    assert where.is_file(), (
        f"missing {where}: the genre's device_grammar names the {slice_name!r} slice, whose entry "
        f"spacing the development's trade links are drawn from -- run "
        f"`tools/mine_entry_spacing.py --db <canonical.db> --slice {slice_name}`")
    doc: object = yaml.safe_load(where.read_text(encoding="utf-8"))
    assert isinstance(doc, dict) and isinstance(doc.get("per_work"), dict) and doc["per_work"], (
        f"{where} must carry a non-empty `per_work:` mapping")
    ruling: object = (doc.get("population") or {}).get("population_ruling")
    assert isinstance(ruling, str) and ruling in ("exact", "all"), (
        f"{where}: `population.population_ruling` must be `exact` or `all`, got {ruling!r}")
    return doc


def _subject_bars(*, work: str, data: dict, where: str) -> Fraction:
    metre: object = data.get("metre")
    assert isinstance(metre, list) and len(metre) == 2, (
        f"{where}: {work} carries metre {metre!r}, not a [numerator, denominator] pair")
    whole_notes = Fraction(str(data["subject_whole_notes"]))
    assert whole_notes > 0, f"{where}: {work} has subject_whole_notes {whole_notes}"
    return whole_notes / Fraction(int(metre[0]), int(metre[1]))


def load_link_populations(
    *, slice_name: str, path: Path | None = None,
) -> dict[str, tuple[Fraction, ...]]:
    """Per work, the POSITIVE `gap - subject` values of the ruled population, in bars.

    A work whose population is empty cannot be a blend member and is left out by name."""
    doc: dict = _document(slice_name=slice_name, path=path)
    where: str = str(path if path is not None else _MINED / slice_name / _TABLE)
    ruling: str = doc["population"]["population_ruling"]
    out: dict[str, tuple[Fraction, ...]] = {}
    for work, data in sorted(doc["per_work"].items()):
        subject: Fraction = _subject_bars(work=work, data=data, where=where)
        series: object = (data.get(ruling) or {}).get("gaps_bars")
        assert isinstance(series, list), (
            f"{where}: {work} carries no `{ruling}.gaps_bars` list")
        links: tuple[Fraction, ...] = tuple(
            gap for gap in (Fraction(str(g)) - subject for g in series) if gap > 0)
        if links:
            out[work] = links
    assert out, f"{where}: no work carries any free material between two statements"
    return out


def pile_sizes_interior(*, slice_name: str, path: Path | None = None) -> dict[int, int]:
    """The INTERIOR pile sizes of the slice: size -> count, over the runs whose station is not the
    exposition.

    NOT `pooled.<ruled>.pile_sizes` (session S2's correction): that series is 63 % exposition by
    construction -- a chain of entries one subject-length apart is what an imitative exposition IS,
    and 27 of the 29 measured works carry one -- so drawing from it draws the exposition rather
    than the development's own pile."""
    doc: dict = _document(slice_name=slice_name, path=path)
    where: str = str(path if path is not None else _MINED / slice_name / _TABLE)
    sizes: dict[int, int] = {}
    for work, data in sorted(doc["per_work"].items()):
        for run in (data.get("piles") or []):
            assert isinstance(run, list) and len(run) == 4, (
                f"{where}: {work} carries a pile run {run!r}, not [size, lo, hi, station]")
            if run[3] == _EXPOSITION:
                continue
            sizes[int(run[0])] = sizes.get(int(run[0]), 0) + 1
    assert sizes, (
        f"{where}: no work carries an interior pile, so no pile size can be drawn for this slice")
    return sizes


def draw_links(*, slice_name: str, rng: random.Random, k: int = HULL_BLEND_K) -> LinkDraw:
    """The k works this piece blends and their simplex weights.

    `rng` is the piece's ONE link stream (A005: `random.Random(seed + SEED_FORM_LINK_SALT)`), and
    every cell's `next_link` CONTINUES it -- the member draw and the link draws must not be two
    streams off one seed, or the blend a piece gets and the lengths it then draws would be two
    correlated views of the same numbers."""
    populations: dict[str, tuple[Fraction, ...]] = load_link_populations(slice_name=slice_name)
    works: list[str] = sorted(populations)
    assert k <= len(works), (
        f"the {slice_name!r} slice has {len(works)} works with a link population and the hull "
        f"blend needs {k}: mine a wider slice, or lower HULL_BLEND_K (R4e forbids below 3)")
    members: tuple[str, ...] = tuple(sorted(rng.sample(works, k)))
    return LinkDraw(
        members=members,
        weights=tuple(simplex_weights(rng=rng, k=k, max_weight=HULL_MAX_WEIGHT)),
        populations=tuple(populations[w] for w in members))


def next_link(*, draw: LinkDraw, rng: random.Random, floor: int) -> int:
    """One link span in whole bars: a member chosen by its weight, then a uniform member of that
    work's own population, rounded (half up), then held to *floor*.

    `floor` is MIN_EPISODE_BARS -- the renderer's feasibility bound, passed in rather than read
    here, so this module knows only the corpus."""
    assert floor >= 1, f"a link floor of {floor} bars"
    pick: float = rng.random() * sum(draw.weights)
    running: float = 0.0
    index: int = len(draw.members) - 1
    for i, weight in enumerate(draw.weights):
        running += weight
        if pick <= running:
            index = i
            break
    chosen: Fraction = rng.choice(list(draw.populations[index]))
    return max(floor, int(chosen + Fraction(1, 2)))
