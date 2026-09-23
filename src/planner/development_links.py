"""The TRADE LINK draw: how much free material runs between two statements of the ground.

The corpus population is S0's measured entry spacing (`data/mined/<slice>/entry_spacing.yaml`).
A trade cell is `[entry: entry_bars][link: L]`, so the quantity wanted is the free material
between two consecutive statements -- `L = gap - subject`, over the ruled population, keeping the
strictly positive values (a `pile` gap yields zero or less: that IS the pile).

**In SUBJECT LENGTHS, not bars** (the W1 layout settle, fact 6). The link depends on the
subject's length: the inventions' positive series is 0.5 / 4.5 / 13.7 bars at p10 / p50 / p90 but
0.25 / 3.25 / 9.0 subject lengths, and BWV 777's 12- and 14-bar links are 3 and 3.5 lengths of its
4-bar subject -- drawn in bars for a 1-bar subject they were 12 and 14 lengths. So a value is
`(gap - subject) / subject`, and a piece RENDERS it at its own subject, `int(v * entry_bars + 1/2)`.
A rendered value under the renderable floor is outside the population at that subject and is
left out, never pushed onto the floor: the old `max(floor, ...)` turned the below-floor third of
the draws into exactly the floor period. A work with no renderable value is not a blend member.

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
    """The k works this piece blends, their weights, and each one's link population RENDERED at
    this piece's subject: whole bars, every one at or above the renderable floor."""
    members: tuple[str, ...]
    weights: tuple[float, ...]
    populations: tuple[tuple[int, ...], ...]

    def __post_init__(self) -> None:
        assert len(self.members) == len(self.weights) == len(self.populations), (
            f"{len(self.members)} members, {len(self.weights)} weights, "
            f"{len(self.populations)} populations")
        assert self.members, "a link draw with no members"
        assert all(self.populations), (
            f"a link draw member with an empty population: {self.members} -- a work with no "
            f"renderable value is not a member (`draw_links`)")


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
    """Per work, the POSITIVE `gap - subject` values of the ruled population, in SUBJECT LENGTHS:
    `(gap - subject) / subject`, each over that work's own subject (fact 6).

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
            free / subject for free in (Fraction(str(g)) - subject for g in series) if free > 0)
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


def draw_links(
    *, slice_name: str, rng: random.Random, entry_bars: int, floor: int, k: int = HULL_BLEND_K,
) -> LinkDraw:
    """The k works this piece blends, their simplex weights, and their populations RENDERED at a
    subject of *entry_bars* bars: `int(v * entry_bars + 1/2)`, keeping the values at or above
    *floor*. A value under the floor is outside the population at this subject -- left out, never
    raised to the floor -- and a work left with none is not a member, so which works CAN blend
    depends on the subject (BWV 785's one link, 18/31 of its subject, renders at neither a 1- nor
    a 2-bar subject).

    `rng` is the piece's ONE link stream (A005: `random.Random(seed + SEED_FORM_LINK_SALT)`), and
    every cell's `next_link` CONTINUES it -- the member draw and the link draws must not be two
    streams off one seed, or the blend a piece gets and the lengths it then draws would be two
    correlated views of the same numbers. `floor` is MIN_EPISODE_BARS -- the renderer's
    feasibility bound, passed in rather than read here, so this module knows only the corpus."""
    assert entry_bars >= 1 and floor >= 1, f"a {entry_bars}-bar subject and a {floor}-bar floor"
    rendered: dict[str, tuple[int, ...]] = {}
    for work, values in load_link_populations(slice_name=slice_name).items():
        kept: tuple[int, ...] = tuple(
            bars for bars in (int(v * entry_bars + Fraction(1, 2)) for v in values)
            if bars >= floor)
        if kept:
            rendered[work] = kept
    works: list[str] = sorted(rendered)
    assert k <= len(works), (
        f"the {slice_name!r} slice has {len(works)} works with a link renderable at a "
        f"{entry_bars}-bar subject and a {floor}-bar floor, and the hull blend needs {k}: mine a "
        f"wider slice, or lower HULL_BLEND_K (R4e forbids below 3) -- never a clamped link")
    members: tuple[str, ...] = tuple(sorted(rng.sample(works, k)))
    return LinkDraw(
        members=members,
        weights=tuple(simplex_weights(rng=rng, k=k, max_weight=HULL_MAX_WEIGHT)),
        populations=tuple(rendered[w] for w in members))


def next_link(*, draw: LinkDraw, rng: random.Random, floor: int) -> int:
    """One link span in whole bars: a member chosen by its weight, then a uniform member of that
    work's own rendered population.

    Nothing is held to *floor* here: `draw_links` kept only the values at or above it, so a value
    under it is a draw built some other way, and it is REFUSED, never clamped (L021)."""
    assert floor >= 1, f"a link floor of {floor} bars"
    pick: float = rng.random() * sum(draw.weights)
    running: float = 0.0
    index: int = len(draw.members) - 1
    for i, weight in enumerate(draw.weights):
        running += weight
        if pick <= running:
            index = i
            break
    chosen: int = rng.choice(draw.populations[index])
    assert chosen >= floor, (
        f"{draw.members[index]}'s rendered link population carries {chosen} bar(s), under the "
        f"{floor}-bar floor: build the draw with `draw_links`, which keeps only the values a "
        f"piece can render -- never a link raised to the floor (L021)")
    return chosen
