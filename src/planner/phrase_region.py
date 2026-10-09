"""A body's phrase REGIONS tiled (split out of `planner.phrase_plan` at the M008 gate, docs/Tier3_Design/toccata.md S6s.7):
the `Phrase` record, the phrase-length draw (`_fit_lengths`), each phrase's close draw (`_drawn_close`, conditioned on the
roots stated around it, `planner.phrase_close_fit`), and a key region's phrases (`region_phrases`): its lengths drawn
on the condition that every phrase has a legal close, drawn again on the same stream where a tiling leaves one none.

Determinism (A005): every draw comes from the injected planner `RngSource`.
"""

from dataclasses import dataclass
from typing import Mapping

from common.constants import WALK_ATTEMPTS_MAX
from common.constants_phrase_grammar import (
    PHRASE_CLOSE_BY_FINAL_PREP,
    PHRASE_LENGTHS_DIFFER,
    PHRASE_LENGTH_WEIGHTS,
    PHRASE_MIN_BARS,
)
from planner.fixed_roots import FixedRoot
from planner.harmonic_grammar import OPEN_CLOSE
from planner.phrase_close_fit import close_bars, closed_by_fixed, fitting_closes
from rng import RngSource

# Probability draws are integer tickets out of the weight total, because `RngSource` deliberately
# does not expose `random()`. Mirrors `harmonic_grammar._weighted_pick`; the weights here are raw
# event counts rather than probabilities, so the total is their sum and needs no resolution knob.


@dataclass(frozen=True)
class Phrase:
    """One phrase: where it starts, how long it runs, the key it closes in, and how.

    `close` is the root-degree pair appended at the phrase's end; `close_name` is the menu row it
    was drawn from (or `terminal` for the body's last phrase, which states its caller's contract
    rather than drawing, or `closed_by_final_prep` for a phrase the final prep closes, #0527).
    Carried so the trace can say what the plan decided -- an arrival the listener is meant to hear
    should be visible in the run's own explanation (D003)."""

    start_bar: int
    bars: int
    key: str
    close_name: str
    close: tuple[int, ...]


def _weighted(*, options: tuple[tuple[object, int], ...], rng: RngSource) -> object:
    """One option drawn in proportion to its integer weight. Deterministic given *rng*."""
    total: int = sum(w for _o, w in options)
    assert total > 0, (
        f"a weighted draw was offered no reachable option: {options}. Every phrase must have at "
        f"least one legal length and one legal close, so an empty support means the menu was "
        f"over-filtered upstream, not that the draw should degrade (L021)."
    )
    ticket: int = rng.randrange(total)
    seen: int = 0
    for option, weight in options:
        seen += weight
        if ticket < seen:
            return option
    return options[-1][0]


def _fit_lengths(*, bars: int, rng: RngSource) -> list[int]:
    """Phrase lengths tiling exactly *bars*, drawn from the authored menu.

    Consecutive draws DIFFER (`PHRASE_LENGTHS_DIFFER`): equal phrases over an invariant cell are a
    loop with extra steps, and "no movement in the slice has all its gaps equal" is the one thing
    the corpus says robustly about spacing (constants_phrase_grammar section 2). The constraint
    binds the DRAW; the final phrase absorbs whatever remains, so a region's last two phrases can
    still match by arithmetic. That is a fitting necessity rather than a drawn repeat, and it is
    the honest place to spend the remainder -- the alternative is a runt phrase that is all close.

    A region too short for one full phrase is one phrase of whatever length it has."""
    if bars < PHRASE_MIN_BARS:
        return [bars]
    lengths: list[int] = []
    remaining: int = bars
    while remaining >= PHRASE_MIN_BARS:
        menu: tuple[tuple[object, int], ...] = tuple(
            (n, w) for n, w in PHRASE_LENGTH_WEIGHTS
            if n <= remaining and not (PHRASE_LENGTHS_DIFFER and lengths and n == lengths[-1])
        )
        if not menu:
            break
        drawn = _weighted(options=menu, rng=rng)
        assert isinstance(drawn, int)
        # Never leave a runt: a remainder below the minimum is absorbed here rather than becoming
        # a phrase that is all punctuation.
        take: int = drawn if remaining - drawn >= PHRASE_MIN_BARS or remaining - drawn == 0 \
            else remaining
        lengths.append(take)
        remaining -= take
    if remaining:
        if not lengths:
            return [bars]
        lengths[-1] += remaining
    return lengths


@dataclass(frozen=True)
class Region:
    start: int                  # its first absolute bar
    bars: int
    key: str
    end: int                    # the body's end (exclusive): a phrase ending there is the terminal one


def _tiled(*, region: Region, closes: tuple[tuple[tuple[str, tuple[int, ...]], int], ...],
           stated: Mapping[int, FixedRoot], fixed: Mapping[int, FixedRoot], max_root_run: int,
           rng: RngSource) -> tuple[list[Phrase], dict[int, FixedRoot]] | None:
    """One draw of the region's lengths and their closes, and the roots stated after it; None where a phrase of it
    has no legal close."""
    local: dict[int, FixedRoot] = dict(stated)
    out: list[Phrase] = []
    bar: int = region.start
    for length in _fit_lengths(bars=region.bars, rng=rng):
        drawn = _drawn_close(closes=closes, start=bar, bars=length, key=region.key, stated=local, fixed=fixed,
                             max_root_run=max_root_run, rng=rng, conditioned=bar + length < region.end)
        if drawn is None:
            return None
        out.append(Phrase(start_bar=bar, bars=length, key=region.key, close_name=drawn[0], close=drawn[1]))
        local.update(close_bars(degrees=drawn[1], start=bar, bars=length, key=region.key, fixed=fixed))
        bar += length
    return out, local


def region_phrases(*, region: Region, closes: tuple[tuple[tuple[str, tuple[int, ...]], int], ...],
                    stated: Mapping[int, FixedRoot], fixed: Mapping[int, FixedRoot], max_root_run: int,
                    rng: RngSource) -> tuple[list[Phrase], dict[int, FixedRoot]]:
    """The region's phrases, its lengths drawn on the condition that every phrase has a legal close: where a tiling
    leaves one none -- a phrase ending INSIDE a fixed run, the opening's V/V -> V (toccata.md S6s.7, C/1000) -- the
    lengths are drawn again on the same stream, so a region whose first tiling closes is planned exactly as before."""
    draws = (_tiled(region=region, closes=closes, stated=stated, fixed=fixed, max_root_run=max_root_run, rng=rng)
             for _attempt in range(WALK_ATTEMPTS_MAX))
    tiled = next((d for d in draws if d is not None), None)
    assert tiled is not None, (
        f"the {region.bars}-bar {region.key} region at bar {region.start}: {WALK_ATTEMPTS_MAX} length draws each left "
        f"a phrase no legal close (the roots fixed around it admit none) -- the fixed roots, not the draw, must change")
    return tiled


def _drawn_close(
    *, closes: tuple[tuple[tuple[str, tuple[int, ...]], int], ...], start: int, bars: int, key: str,
    stated: Mapping[int, FixedRoot], fixed: Mapping[int, FixedRoot], max_root_run: int,
    rng: RngSource, conditioned: bool,
) -> tuple[str, tuple[int, ...]] | None:
    """One phrase's (close name, close degrees): none where the fixed roots after it close it, else a
    draw from the rows that fit the roots stated around it (every row for the terminal phrase, whose
    drawn close its caller's contract replaces); None where no row fits (`region_phrases` draws the
    region's lengths again)."""
    if conditioned and closed_by_fixed(start=start, bars=bars, key=key, fixed=fixed):
        return PHRASE_CLOSE_BY_FINAL_PREP, OPEN_CLOSE
    menu = closes if not conditioned else fitting_closes(
        closes=closes, start=start, bars=bars, key=key, stated=stated, fixed=fixed,
        max_root_run=max_root_run)
    if not menu:
        return None
    drawn = _weighted(options=menu, rng=rng)
    assert isinstance(drawn, tuple)
    return drawn
