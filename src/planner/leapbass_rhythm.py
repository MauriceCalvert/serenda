"""The praeludium's drawn BASS (design_c3.md S6.2, S6.4; redesigned as design C, `output/nvoice_parts/bass/design_c.md`):
the hull draw and the run draw from the mined artefact, and the stamp that carries the result on every leaping-bass
span.

Bob refused the first draw (D_7, G_4, 2026-10-01: a bar-by-bar PATCHWORK of three models' rhythms; contours re-fitted
into see-saws). His ruling 2026-10-02: one Bach model per run is acceptable against the quote gate, its units drawn out
of Bach's order. So, per piece:
  * the POPULATION is every model with SLOWER units of the metre -- a unit striking under half the bar's 16ths, the
    genre's figure:bass ratio held in EVERY bar (design C.1: a model-level mean let BWV 916.1's sixteenth-note pedal
    oscillations through, which the band folded into G_4 b5's nine-note A3-B3 trill; a running bass's broken octaves
    were the refused build's G_4 b13) -- each model with its slower units only, in model-name order;
  * the HULL on `axis_rng(seed, SEED_AXIS_LEAPBASS_HULL_SALT)`: `HULL_BLEND_K` distinct models sampled weighted by
    their unit counts, redrawn until they span at least two works (the quote gate's witness rule), then
    `simplex_weights(k=HULL_BLEND_K, max_weight=HULL_MAX_WEIGHT)` on the same stream;
  * per RUN of contiguous leaping-bass bars (`bass_runs`: a relief bar splits the span list, never the bass's gesture),
    in bar order on ONE sequential stream `axis_rng(seed, SEED_AXIS_LEAPBASS_BAR_SALT)`: ONE model of the hull by its
    weights times its COVERAGE of the run (the share of the run's bars its units fill without reusing one: a
    smaller model would loop its few bars verbatim, so it is drawn the less); its first bar a unit uniformly among
    the model's units;
  * per LATER bar of a run, a coin on `axis_rng(seed, SEED_AXIS_LEAPBASS_UNIT_SALT)` (one coin per piece bar in bar
    order, drawn before any run reads them): under the MODEL'S OWN restatement rate (`restate_rate`) the bar keeps the
    previous bar's RHYTHM -- a unit uniformly among the model's units with the same onset slots, so a restated rhythm
    carries a fresh Bach contour -- else a unit uniformly among its units with other slots (a model of one rhythm can
    only restate). Both picks on the bar stream. The rate is measured over the model's slower units in stored order:
    the bass the draw actually takes from.
A later run never shifts an earlier one, the bar count never re-rolls the hull, and a bar outside every run is never
read (`LeapBassGrammar.bar_unit` refuses it).

The artefact is `data/mined/_corpus/leapbass_bar_rhythm.yaml` (`tools/mine_leapbass_bar_rhythm.py`, loaded by
`planner.leapbass_table`): per Bach model movement, its bass bars under a running figure as units of each metre.

THE FLOOR (S6.2, Q1): a metre whose population is under `HULL_MIN_POPULATION` is NOT drawn from unless the artefact
stamps a `floor_exceptions` ruling for it -- an operator ruling, never the session's. 6/8 holds 6 slower models (9 in
all), so until he rules a 6/8 praeludium (G_3, G_8) draws nothing (`draw_leapbass` returns None) and keeps BWV 850's
bass. 2/4 (47), 3/4 (18) and 4/4 (45) clear the floor. 9/8 holds 5 slower models from 5 works (865, 942, 811, 873,
876) and is ADMITTED by his ruling of 2026-11-25 ("yes, allow the 9/8 exception", after praeludium_003's bass struck
three dotted eighths in every bar), stamped in the artefact; a re-mine keeps it only when passed back as
`--floor-exception 9/8=<the stamped ruling>`.

A piece with no leaping-bass span draws nothing and touches no file. The realizer reads the stamped `LeapBassGrammar`
off the span and imports nothing from here (A009).
"""
from __future__ import annotations

import random
from dataclasses import replace
from pathlib import Path

from axis_draw.axis_hull import simplex_weights
from axis_draw.axis_streams import axis_rng
from common.constants_figuration import FIGURE_FAMILY_LEAPBASS
from common.constants_planner_axes import (
    HULL_BLEND_K, HULL_MAX_WEIGHT, SEED_AXIS_LEAPBASS_BAR_SALT, SEED_AXIS_LEAPBASS_HULL_SALT,
    SEED_AXIS_LEAPBASS_UNIT_SALT,
)
from common.domain import FigurationSpec
from common.domain_leapbass import BassRun, LeapBassGrammar
from planner.leapbass_population import Population, hull, population, restate_rate, rhythm
from planner.leapbass_table import LEAPBASS_RHYTHM_PATH, Unit, bar_slots


def _run_model(*, rng: random.Random, chosen: Population, weights: tuple[float, ...], length: int) -> int:
    """The run's model (an index into the hull), by its hull weight times its COVERAGE of the run -- the share of the
    run's *length* bars its slower units can fill without reusing one (module docstring): a model as long as the run
    keeps its whole weight, a two-unit model under a ten-bar run a fifth of it."""
    return rng.choices(range(len(chosen)), weights=[w * min(len(units), length) / length
                                                    for w, (_n, units) in zip(weights, chosen)])[0]


def _next_unit(*, rng: random.Random, units: tuple[Unit, ...], previous: Unit, restate: bool) -> Unit:
    """A later bar's unit: one with the previous bar's rhythm where *restate*, else one with another rhythm; a model
    of one rhythm only restates."""
    same = [u for u in units if rhythm(u) == rhythm(previous)]
    other = [u for u in units if rhythm(u) != rhythm(previous)]
    assert same, f"the previous bar's unit {previous} is not one of its model's units: the run switched model"
    assert restate or other, (
        f"a model of one rhythm {rhythm(previous)} drew a change: its restate rate is 1.0 (`restate_rate`), so its coin "
        f"always restates -- the rate and the units disagree")
    return rng.choice(same if restate else other)


def draw_leapbass(*, seed: int, metre: tuple[int, int], total_bars: int, runs: tuple[tuple[int, int], ...],
                  path: Path = LEAPBASS_RHYTHM_PATH) -> LeapBassGrammar | None:
    """The piece's drawn bass over bars 1..*total_bars*: each of *runs* (`bass_runs`, (first bar, length)) one model,
    its rhythm restated at the model's own rate (module docstring); every other bar unread. None where the floor
    refuses the metre."""
    assert total_bars >= 1, f"a leaping-bass draw covers at least one bar, got total_bars={total_bars}"
    pop = population(metre=metre, path=path)
    if pop is None:
        return None
    rng = axis_rng(seed=seed, salt=SEED_AXIS_LEAPBASS_HULL_SALT)
    chosen = hull(rng=rng, pop=pop)
    weights = simplex_weights(rng=rng, k=HULL_BLEND_K, max_weight=HULL_MAX_WEIGHT)
    coin_rng = axis_rng(seed=seed, salt=SEED_AXIS_LEAPBASS_UNIT_SALT)
    coins: tuple[float, ...] = tuple(coin_rng.random() for _bar in range(total_bars))
    brng = axis_rng(seed=seed, salt=SEED_AXIS_LEAPBASS_BAR_SALT)
    bars: list[Unit] = [() for _bar in range(total_bars)]
    drawn: list[BassRun] = []
    for start, length in runs:
        assert 1 <= start and length >= 1 and start + length - 1 <= total_bars, (
            f"the leaping-bass run at bars {start}-{start + length - 1} lies outside the piece's {total_bars} bars")
        k = _run_model(rng=brng, chosen=chosen, weights=weights, length=length)
        name, units = chosen[k]
        rate = restate_rate(units)
        bars[start - 1] = brng.choice(units)
        for bar in range(start + 1, start + length):
            bars[bar - 1] = _next_unit(rng=brng, units=units, previous=bars[bar - 2], restate=coins[bar - 1] < rate)
        drawn.append(BassRun(start=start, bars=length, model=name))
    return LeapBassGrammar(models=tuple(n for n, _u in chosen), weights=weights, bars=tuple(bars),
                           bar_slots=bar_slots(metre), runs=tuple(drawn))


def bass_runs(spans: list[FigurationSpec], *, total_bars: int) -> tuple[tuple[int, int], ...]:
    """The piece's maximal runs of CONTIGUOUS leaping-bass bars, (first bar, length) in bar order: a relief bar splits
    the span list but not the bass's gesture (D_7 b1-11 is one run of six spans)."""
    held = sorted({bar for sp in spans if sp.figure_family == FIGURE_FAMILY_LEAPBASS
                   for bar in range(sp.start_bar, sp.start_bar + sp.bars) if 1 <= bar <= total_bars})
    runs: list[list[int]] = []
    for bar in held:
        if runs and bar == runs[-1][0] + runs[-1][1]:
            runs[-1][1] += 1
            continue
        runs.append([bar, 1])
    return tuple((first, length) for first, length in runs)


def stamp_leapbass_grammar(*, spans: list[FigurationSpec], seed: int, metre: tuple[int, int], total_bars: int,
                           path: Path = LEAPBASS_RHYTHM_PATH) -> list[FigurationSpec]:
    """The piece's drawn bass stamped on every leaping-bass span (A005: drawn once in the planner, read by the
    executor). Spans unchanged where no span is a leaping bass (nothing is read) or the floor refuses the metre."""
    if not any(sp.figure_family == FIGURE_FAMILY_LEAPBASS for sp in spans):
        return spans
    grammar = draw_leapbass(seed=seed, metre=metre, total_bars=total_bars,
                            runs=bass_runs(spans, total_bars=total_bars), path=path)
    if grammar is None:
        return spans
    return [replace(sp, leapbass_grammar=grammar) if sp.figure_family == FIGURE_FAMILY_LEAPBASS else sp
            for sp in spans]
