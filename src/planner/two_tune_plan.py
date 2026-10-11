"""The TWO-TUNE draw (docs/Tier3_Design/scarlatti_two_tunes.md S5.1, T3, S14): which figuration spans carry a two-tune
topic, where it starts, how long it runs, and which rule writes it with which choices -- every number the measured
table's (`planner.two_tune_load`), none authored. A figuration span is the music of a phrase as the surface writes it
(the phrase plan's phrases are cut differently: T3's first compose put topics across span seams, S12), so the draw
places topics inside spans, never on a span's last bar (that bar lands on the close).

**At least his rates, never fewer** (the operator, 2026-10-11: *"two tunes are signature scarlatti, as are repeats.
which must achieve at least his rates, never less"*). The draw is a plan, not a chance: on its own seeded stream (A005)
it draws topic after topic until the piece's targets are met (`planner.two_tune_shape`: the targets, each topic's shape
-- restated shapes alone until the restated target is met), placing each among the free bars where it fits whole (a
topic never touches another, so each is heard as its own); where none fits whole it is trimmed to the widest room left
that still meets its spacing's minimum. Where no such room is left the piece's free spans cannot carry his rates: an
assertion, a planner fault, never a shortfall.

A span holding a return phrase's bar carries none: the draw runs after the returns restate their sources' figures.
The topic's bars move in even 16ths (two tunes in pairs), are FREE bars that neither arpeggiate nor grip in the right
hand (S2.1 (5): notes struck alone), and a bar after one that RESTATED the bar before states instead (its rhythm
changed).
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


def _rooms(*, tunes: list[TwoTuneBar | None], spans: tuple[tuple[int, int], ...],
           returns: frozenset[int]) -> list[tuple[int, int]]:
    """(start bar, room in bars) for every free bar a topic may start on: inside a span without a return's bar,
    before its landing bar, not on or beside another topic."""
    out: list[tuple[int, int]] = []
    for first, span_bars in spans:
        landing: int = first + span_bars - 1
        if returns & set(range(first, first + span_bars)):
            continue
        for b in range(first, landing):
            if tunes[b] is not None or (b > 0 and tunes[b - 1] is not None):
                continue
            end: int = b
            while end < landing and tunes[end] is None:
                end += 1
            out.append((b, end - b - (1 if end < landing else 0)))   # one bar clear before the next topic
    return [(b, room) for b, room in out if room > 0]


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


def draw_two_tunes(*, plan: FigurePlan, spans: tuple[tuple[int, int], ...], returns: frozenset[int],
                   table: TwoTuneTable, metre: tuple[int, int], seed: int) -> FigurePlan:
    """*plan* with its two-tune topics (module docstring): at least his rates over the piece's bars, each topic inside a
    figuration span of *spans* -- (first bar, bars), 0-based -- never on its last bar; a span holding a bar of *returns*
    (a return phrase's bars, which restate their source's figures) carries none."""
    rng: random.Random = random.Random(seed + _SALT)
    per_bar: Fraction = Fraction(*metre) / _SIXTEENTH
    assert per_bar.denominator == 1 and per_bar.numerator % 2 == 0, (  # lawcheck: L028 a note count's parity (pairs), one unit
        f"a {metre} bar holds {per_bar} 16ths: two tunes move in pairs of 16ths")
    tunes: list[TwoTuneBar | None] = list(plan.two_tunes) or [None] * len(plan.roles)
    goal: Targets = targets(table=table, bars=len(plan.roles))
    topics, bars, restated = 0, 0, 0
    while topics < goal.topics or bars < goal.bars or restated < goal.restated:
        shape: Shape = draw_shape(rng=rng, table=table, per_bar=per_bar.numerator, restate=restated < goal.restated)
        rooms: list[tuple[int, int]] = _rooms(tunes=tunes, spans=spans, returns=returns)
        whole: list[int] = [b for b, room in rooms if room >= shape.length]
        widest: int = max((room for _b, room in rooms), default=0)
        assert whole or widest >= shape.need, (
            f"the free figuration spans cannot carry his two-tune rates (at least {goal.topics} topics, {goal.bars} "
            f"bars, {goal.restated} restated over {len(plan.roles)} bars): placed {topics} topics in {bars} bars "
            f"({restated} restated) and no room of {shape.need} bars is left for the next (spans {spans}, returns "
            f"{sorted(returns)}) -- a planner fault")
        length: int = shape.length if whole else widest
        start: int = rng.choice(whole or [b for b, room in rooms if room == widest])
        tunes[start:start + length] = _topic(rng=rng, table=table, shape=shape, length=length)
        topics, bars = topics + 1, bars + length
        restated += 1 if shape.restated and length > 1 else 0
    return _marked(plan=plan, tunes=tunes, per_bar=per_bar.numerator)
