"""The grip plan's walk BY PHRASE, P3 (scarlatti_phrase_design.md S2.3; `tools/research/scarlatti_phrase_texture.py`).

Scarlatti decides a hand's chords per phrase, not per bar (W4: chording follows the material, persists through a
phrase, and starts only at accents). Over the experts' NEW phrases a hand chords in 57% (right) / 44% (left); its
first chord falls at the phrase's opening ~60% of the time, mid-phrase ~25%, at the cadence's approach ~14%; from there
about three bars in four chord, to the phrase's end. A RETURN restates its source's chording (92% / 82% when the
source chorded) -- the phrase plan copies it (`planner.phrase_material`), so this walk draws every phrase and the copy
overwrites the returns.

Per phrase and hand, on the hand's stream: whether it CHORDS (the measured share of new phrases); where it STARTS
(opening / middle / approach, at the measured counts); its PERSISTENCE (one value of the measured sample); then the
start bar grips, and every later bar of the phrase whose cell can grip does with that persistence. A bar grips on the
onsets the table's `subsets` draw, the right hand's restatement copy and passage class as the stay/enter walk's
(`planner.grip_plan`), which this replaces when the plan names phrases. Every draw is made whether or not it is used,
so one phrase's decision never shifts another's stream.
"""
from __future__ import annotations

import random
from fractions import Fraction

from common.domain_figure_plan import FIGURE_RESTATE
from common.grip_eligibility import cell_signature, eligible_indices
from planner.binary_phrases_load import HandTexture
from planner.grip_plan_load import GripRow, HandGrips, MetreGrips

_CLASSES: tuple[str, ...] = ("third", "sixth", "octave")   # a row's passage-class columns, in order (grip_plan's)
_APPROACH_BARS: int = 2        # the cadence's approach: the phrase's last two bars (analysis.phrase_texture's)


def _weighted(rng: random.Random, options: tuple[tuple[object, int], ...]) -> object:
    return rng.choices([o for o, _n in options], weights=[n for _o, n in options], k=1)[0]


def _start(*, rng: random.Random, where: str, bars: list[int], lo: int, hi: int) -> int | None:
    """The phrase's first chord bar among its grippable *bars* in [lo, hi], for the drawn region; None if the region
    holds none."""
    region: list[int] = ([b for b in bars if b <= lo + 1] if where == "opening" else
                         [b for b in bars if b > hi - _APPROACH_BARS] if where == "approach" else
                         [b for b in bars if lo + 1 < b <= hi - _APPROACH_BARS])
    pick: float = rng.random()
    return region[int(pick * len(region))] if region and where == "middle" else (region[0] if region else None)


def _grippable(*, hand: HandGrips, cells: tuple[tuple[Fraction, ...], ...], lo: int, hi: int,
               table: MetreGrips) -> list[int]:
    """The bars of [lo, hi] whose cell's eligible-onset signature was ever chorded (the chain's definition)."""
    bars: list[int] = []
    for b in range(lo, hi + 1):
        sig: tuple[Fraction, ...] = cell_signature(cells[b], grid=table.grid, shortest=table.shortest)
        assert not sig or sig in hand.subsets, f"bar {b}: signature {sig} has no subsets entry"
        if sig and hand.subsets[sig]:
            bars.append(b)
    return bars


def _grip(*, rng: random.Random, b: int, out: list[tuple[int, ...]], hand: HandGrips,
          cells: tuple[tuple[Fraction, ...], ...], table: MetreGrips, restate: tuple[str, ...] | None) -> tuple[int, ...]:
    """Bar *b*'s gripped onsets: the bar before's restated (right hand, a RESTATE bar, at the measured rate), else a
    subset drawn from the table."""
    if restate is not None and restate[b] == FIGURE_RESTATE and b and out[b - 1] and table.restate.n and rng.random() < table.restate.p:
        return out[b - 1]
    sig: tuple[Fraction, ...] = cell_signature(cells[b], grid=table.grid, shortest=table.shortest)
    legal: tuple[int, ...] = eligible_indices(cells[b], grid=table.grid, shortest=table.shortest)
    return tuple(legal[p] for p in _weighted(rng, hand.subsets[sig]))


def phrase_walk(*, rng: random.Random, row: GripRow, hand: HandGrips, cells: tuple[tuple[Fraction, ...], ...],
                phrases: tuple[tuple[int, int], ...], texture: HandTexture, table: MetreGrips,
                restate: tuple[str, ...] | None) -> tuple[list[tuple[int, ...]], list[str], list[int], int]:
    """One hand's gripped indices and (upper) class per piece bar, its grippable bars, and 0 caps (no passage cap:
    the phrase bounds a passage) -- the shape of `grip_plan._walk`'s return."""
    out: list[tuple[int, ...]] = [()] * len(cells)
    classes: list[str] = [""] * len(cells)
    chain: list[int] = []
    for lo, hi in phrases:
        bars: list[int] = _grippable(hand=hand, cells=cells, lo=lo, hi=hi, table=table)
        chain.extend(bars)
        chords: bool = rng.random() * texture.phrases < texture.chorded
        where: str = str(_weighted(rng, texture.start))
        persist: float = rng.choice(texture.persist)
        start: int | None = _start(rng=rng, where=where, bars=bars, lo=lo, hi=hi)
        state, current = False, ""
        for b in bars:
            grips: bool = chords and start is not None and b >= start and (b == start or rng.random() < persist)
            if not grips:
                state = False
                continue
            out[b] = _grip(rng=rng, b=b, out=out, hand=hand, cells=cells, table=table, restate=restate)
            if restate is not None:
                current = current if state else str(_weighted(rng, tuple(zip(_CLASSES, row.classes))))
                classes[b] = current
            state = True
    return out, classes, chain, 0
