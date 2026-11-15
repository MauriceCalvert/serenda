"""The TWO-TUNE draw (docs/Tier3_Design/scarlatti_two_tunes.md S5.1, T3, S14-S15): which figuration spans carry a
two-tune topic, where it starts, how long it runs, and which rule writes it with which choices -- every number the
measured table's (`planner.two_tune_load`), none authored. A figuration span is the music of a phrase as the surface
writes it (the phrase plan's phrases are cut differently: T3's first compose put topics across span seams, S12), so
the draw places topics inside spans, never on a span's last bar (that bar lands on the close).

**At least his rates, never fewer** (the operator, 2026-10-11: *"two tunes are signature scarlatti, as are repeats.
which must achieve at least his rates, never less"*). The draw is a plan, not a chance: on its own seeded stream (A005)
it draws topic after topic until the piece's targets are met (`planner.two_tune_shape`: the targets, each topic's shape
-- restated shapes alone until the restated target is met), placing each among the bars where it fits whole; where
none fits whole it is trimmed to the longest length that fits somewhere and still meets its spacing's minimum. Where
none fits the piece's spans cannot carry his rates: an assertion, a planner fault, never a shortfall.

**Returns carry their sources' topics** (the operator, 2026-10-11; S15): the draw runs after the returns restate their
sources' figures (`planner.phrase_material.restate_figures`) and places a NEW topic only in a span without a return's
bar; a topic on bars a return copies is placed only where every such return takes it WHOLE -- inside one of the
return's spans, before its landing bar, no topic beside it -- and is written there too, counted toward the targets.

A topic never touches another, so each is heard as its own. The topic's bars move in even 16ths (two tunes in pairs),
are FREE bars that neither arpeggiate nor grip in the right hand (S2.1 (5): notes struck alone), and a bar after one
that RESTATED the bar before states instead (its rhythm changed).
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

from common.domain_figure_plan import FIGURE_FREE, FIGURE_RESTATE, FIGURE_STATE, FigurePlan
from common.domain_two_tune import TwoTuneBar

from planner.two_tune_load import TwoTuneTable
from planner.two_tune_shape import Shape, Targets, draw_shape, shifts, targets

_SALT: int = 971
_SIXTEENTH: Fraction = Fraction(1, 16)
Span = tuple[int, int]                               # (first bar, landing bar), 0-based


def _clear(tunes: list[TwoTuneBar | None], lo: int, hi: int, span: Span) -> bool:
    """Whether bars *lo*..*hi* lie inside *span* before its landing bar, free, with no topic beside them."""
    first, landing = span
    return (first <= lo and hi < landing and all(t is None for t in tunes[lo:hi + 1])
            and (lo == 0 or tunes[lo - 1] is None) and tunes[hi + 1] is None)


def _offsets(*, start: int, length: int, copies: dict[int, list[int]]) -> list[int] | None:
    """The offsets at which the returns copy bars *start*.. of *length* bars, or None where a return copies only part."""
    bars = range(start, start + length)
    found: set[int] = {t - k for k in bars for t in copies.get(k, ())}
    return sorted(found) if all(k + d in copies.get(k, ()) for d in found for k in bars) else None


def _fits(*, tunes: list[TwoTuneBar | None], span_at: list[Span | None], free: list[bool],
          copies: dict[int, list[int]], start: int, length: int) -> list[int] | None:
    """The copy offsets of a topic on bars *start*.. of *length* bars, or None where it does not fit (module
    docstring): a span without a return's bar, clear, and every return's copy whole and clear in one of its spans."""
    span: Span | None = span_at[start]
    if span is None or not free[start] or not _clear(tunes, start, start + length - 1, span):
        return None
    offsets: list[int] | None = _offsets(start=start, length=length, copies=copies)
    if offsets is None:
        return None
    clear: bool = all(span_at[start + d] is not None and _clear(tunes, start + d, start + d + length - 1,
                                                                span_at[start + d]) for d in offsets)
    return offsets if clear else None


def _topic(*, rng: random.Random, table: TwoTuneTable, shape: Shape, length: int) -> list[TwoTuneBar]:
    moves: list[int] = shifts(rng=rng, table=table, count=length - 1) if shape.restated else []
    up, fixed, cell, move, degree = shape.row
    return [TwoTuneBar(rule=shape.rule, start=k == 0, upper_first=up, cell=cell, move=move, fixed_upper=fixed,
                       degree=degree, restate=moves[k - 1] if moves and k else None) for k in range(length)]


def _marked(*, plan: FigurePlan, tunes: list[TwoTuneBar | None], per_bar: int) -> FigurePlan:
    """*plan* with *tunes* written in: the topic bars in even 16ths, FREE, no arpeggio and no right-hand grip; a
    restating bar whose rhythm no longer matches the bar before states instead."""
    roles, cells, moves = list(plan.roles), list(plan.cells), list(plan.shifts)
    arps: list[bool] = list(plan.arpeggios) or [False] * len(roles)
    for b, t in enumerate(tunes):
        if t is not None:
            roles[b], cells[b], moves[b], arps[b] = FIGURE_FREE, (_SIXTEENTH,) * per_bar, 0, False
    for b in range(1, len(roles)):
        if roles[b] == FIGURE_RESTATE and cells[b] != cells[b - 1]:
            roles[b], moves[b] = FIGURE_STATE, 0
    grips = plan.grips
    if grips is not None:
        upper = tuple(() if t is not None else g for t, g in zip(tunes, grips.upper))
        kinds = tuple("" if t is not None else c for t, c in zip(tunes, grips.upper_class))
        grips = replace(grips, upper=upper, upper_class=kinds)
    return replace(plan, roles=tuple(roles), cells=tuple(cells), shifts=tuple(moves), arpeggios=tuple(arps),
                   grips=grips, two_tunes=tuple(tunes))


def _maps(*, spans: tuple[tuple[int, int], ...], pairs: tuple[tuple[int, int], ...],
          bars: int) -> tuple[list[Span | None], list[bool], dict[int, list[int]]]:
    """Per bar its span (None between spans) and whether a NEW topic may go there (its span holds no return's bar); per
    source bar the return bars that copy it -- a return of a return copies its first source."""
    span_at: list[Span | None] = [None] * bars
    free: list[bool] = [False] * bars
    returns: frozenset[int] = frozenset(t for t, _s in pairs)
    for first, n in spans:
        span_at[first:first + n] = [(first, first + n - 1)] * n
        free[first:first + n] = [not returns & set(range(first, first + n))] * n
    source_of: dict[int, int] = dict(pairs)
    copies: dict[int, list[int]] = {}
    for t, s in pairs:
        chain: set[int] = {t}
        while s in source_of:                        # G/2: 100-102 <- 59-61 <- 55-57 carries 55-57's topic
            assert s not in chain, (f"returns {sorted(chain | {s})} copy one another in a cycle (pairs {pairs}): no "
                                    f"return reaches a first source -- a planner fault")
            chain.add(s)
            s = source_of[s]
        copies.setdefault(s, []).append(t)
    return span_at, free, copies


def draw_two_tunes(*, plan: FigurePlan, spans: tuple[tuple[int, int], ...], pairs: tuple[tuple[int, int], ...],
                   table: TwoTuneTable, metre: tuple[int, int], seed: int) -> FigurePlan:
    """*plan* with its two-tune topics (module docstring): at least his rates over the piece's bars, each topic inside a
    figuration span of *spans* -- (first bar, bars), 0-based -- never on its last bar; *pairs* the (return bar, source
    bar) of every return, which carries its source's topics whole -- a return of a return its first source's."""
    rng: random.Random = random.Random(seed + _SALT)
    per_bar: Fraction = Fraction(*metre) / _SIXTEENTH
    assert per_bar.denominator == 1 and per_bar.numerator % 2 == 0, (  # lawcheck: L028 a note count's parity (pairs), one unit
        f"a {metre} bar holds {per_bar} 16ths: two tunes move in pairs of 16ths")
    tunes: list[TwoTuneBar | None] = list(plan.two_tunes) or [None] * len(plan.roles)
    span_at, free, copies = _maps(spans=spans, pairs=pairs, bars=len(tunes))
    returns: frozenset[int] = frozenset(t for t, _s in pairs)
    goal: Targets = targets(table=table, bars=len(plan.roles))
    topics, bars, restated = 0, 0, 0
    while topics < goal.topics or bars < goal.bars or restated < goal.restated:
        shape: Shape = draw_shape(rng=rng, table=table, per_bar=per_bar.numerator, restate=restated < goal.restated)
        fit: list[tuple[int, list[int]]] = []
        length: int = shape.length + 1
        while not fit and length > shape.need:
            length -= 1
            fit = [(b, o) for b in range(len(tunes))
                   if (o := _fits(tunes=tunes, span_at=span_at, free=free, copies=copies, start=b,
                                  length=length)) is not None]
        assert fit, (
            f"the figuration spans cannot carry his two-tune rates (at least {goal.topics} topics, {goal.bars} bars, "
            f"{goal.restated} restated over {len(plan.roles)} bars): placed {topics} topics in {bars} bars "
            f"({restated} restated) and no room of {shape.need} bars is left for the next, its returns' copies whole "
            f"(spans {spans}, returns {sorted(returns)}) -- a planner fault")
        start, offsets = rng.choice(fit)
        topic: list[TwoTuneBar] = _topic(rng=rng, table=table, shape=shape, length=length)
        for d in (0, *offsets):
            tunes[start + d:start + d + length] = topic
        topics, bars = topics + 1 + len(offsets), bars + length * (1 + len(offsets))
        restated += 1 + len(offsets) if shape.restated and length > 1 else 0
    return _marked(plan=plan, tunes=tunes, per_bar=per_bar.numerator)
