"""The praeludium's drawn BASS (design_c3.md S6.2, S6.4): the hull draw and the bar draw from the mined artefact,
and the stamp that carries the result on every leaping-bass span.

BUILT, NOT ENABLED (stage M1w): nothing calls `stamp_leapbass_grammar` -- `composition_model.device_schedule_stamps`
dropped the call after Bob refused both blind preview reads (D_7, G_4, 2026-10-01: a bar-by-bar patchwork of three
models' rhythms; contours re-fitted into see-saws). Every praeludium keeps BWV 850's every-beat bass; this module
stays, tested, for the bass's redesign (one model per span with its consecutive bars; a population and fit that
cannot turn a running-bass model's octaves into see-saws).

The artefact is `data/mined/_corpus/leapbass_bar_rhythm.yaml` (`tools/mine_leapbass_bar_rhythm.py`, loaded by
`planner.leapbass_table`): per Bach model movement, its bass bars under a running figure as units of each metre. A
metre's POPULATION is every model with units of it, in model-name order. The draw, per piece:
  * the HULL on `axis_rng(seed, SEED_AXIS_LEAPBASS_HULL_SALT)`: `HULL_BLEND_K` distinct models sampled weighted by
    their unit counts (the bars are the population), redrawn until they span at least two works (the quote gate's
    witness rule), then `simplex_weights(k=HULL_BLEND_K, max_weight=HULL_MAX_WEIGHT)` on the same stream;
  * the BARS on ONE sequential stream `axis_rng(seed, SEED_AXIS_LEAPBASS_BAR_SALT)`, in bar order over every bar
    of the piece (breath bars included, S5.5): a model by the weights, then one of its units uniformly. A later
    bar never shifts an earlier one, and the bar count never re-rolls the hull.

THE FLOOR (S6.2, Q1): a metre whose population is under `HULL_MIN_POPULATION` is NOT drawn from unless the
artefact stamps a `floor_exceptions` ruling for it -- an operator ruling, never the session's. 6/8 holds 9 models,
so until he rules a 6/8 praeludium (G_3, G_8) draws nothing (`draw_leapbass` returns None) and keeps BWV 850's
bass, the leaping bass's own contract. 2/4, 3/4 and 4/4 clear the floor.

A piece with no leaping-bass span draws nothing and touches no file. The realizer reads the stamped
`LeapBassGrammar` off the span and imports nothing from here (A009).
"""
from __future__ import annotations

import random
from dataclasses import replace
from pathlib import Path

from axis_draw.axis_hull import simplex_weights
from axis_draw.axis_streams import axis_rng
from common.artefact_gates import assert_population_floor
from common.constants_figuration import FIGURE_FAMILY_LEAPBASS
from common.constants_planner_axes import (
    HULL_BLEND_K, HULL_MAX_WEIGHT, HULL_MIN_POPULATION, SEED_AXIS_LEAPBASS_BAR_SALT, SEED_AXIS_LEAPBASS_HULL_SALT,
)
from common.domain import FigurationSpec
from common.domain_leapbass import LeapBassGrammar, model_work
from planner.leapbass_table import LEAPBASS_RHYTHM_PATH, Unit, bar_slots, leapbass_table

_HULL_ATTEMPTS: int = 64            # redraws of the k models until they span two works

Population = tuple[tuple[str, tuple[Unit, ...]], ...]


def population(*, metre: tuple[int, int], path: Path = LEAPBASS_RHYTHM_PATH) -> Population | None:
    """Every model with units of *metre*, by model name; None when the metre is under the hull floor and no
    operator ruling admits it (S6.2 Q1: the piece keeps BWV 850's bass)."""
    key = f"{metre[0]}/{metre[1]}"
    table = leapbass_table(path=path)
    pop = tuple((name, units[key]) for name, units in table.models if units.get(key))
    ruling = table.floor_exceptions.get(key)
    if len(pop) < HULL_MIN_POPULATION and ruling is None:
        return None
    assert_population_floor(population=len(pop), floor_exception=ruling, source=f"{path} metre {key}")
    assert len({model_work(n) for n, _u in pop}) >= 2, f"{path} metre {key}: a hull needs two works, has {pop}"
    return pop


def _hull(*, rng: random.Random, pop: Population) -> Population:
    """k distinct models weighted by their unit counts, redrawn until they span two works."""
    for _attempt in range(_HULL_ATTEMPTS):
        pool = list(pop)
        chosen = []
        for _k in range(HULL_BLEND_K):
            pick = rng.choices(range(len(pool)), weights=[len(u) for _n, u in pool])[0]
            chosen.append(pool.pop(pick))
        if len({model_work(n) for n, _u in chosen}) >= 2:
            return tuple(chosen)
    assert False, f"no {HULL_BLEND_K} models spanning two works in {_HULL_ATTEMPTS} draws from {[n for n, _u in pop]}"


def draw_leapbass(*, seed: int, metre: tuple[int, int], total_bars: int,
                  path: Path = LEAPBASS_RHYTHM_PATH) -> LeapBassGrammar | None:
    """The piece's drawn bass over bars 1..*total_bars*; None where the metre is refused by the floor."""
    assert total_bars >= 1, f"a leaping-bass draw covers at least one bar, got total_bars={total_bars}"
    pop = population(metre=metre, path=path)
    if pop is None:
        return None
    rng = axis_rng(seed=seed, salt=SEED_AXIS_LEAPBASS_HULL_SALT)
    chosen = _hull(rng=rng, pop=pop)
    weights = simplex_weights(rng=rng, k=HULL_BLEND_K, max_weight=HULL_MAX_WEIGHT)
    brng = axis_rng(seed=seed, salt=SEED_AXIS_LEAPBASS_BAR_SALT)
    bars = tuple(brng.choice(brng.choices(chosen, weights=weights)[0][1]) for _bar in range(total_bars))
    return LeapBassGrammar(models=tuple(n for n, _u in chosen), weights=weights, bars=bars, bar_slots=bar_slots(metre))


def stamp_leapbass_grammar(*, spans: list[FigurationSpec], seed: int, metre: tuple[int, int], total_bars: int,
                           path: Path = LEAPBASS_RHYTHM_PATH) -> list[FigurationSpec]:
    """The piece's drawn bass stamped on every leaping-bass span (A005: drawn once in the planner, read by the
    executor). Spans unchanged where no span is a leaping bass (nothing is read) or the floor refuses the metre."""
    if not any(sp.figure_family == FIGURE_FAMILY_LEAPBASS for sp in spans):
        return spans
    grammar = draw_leapbass(seed=seed, metre=metre, total_bars=total_bars, path=path)
    if grammar is None:
        return spans
    return [replace(sp, leapbass_grammar=grammar) if sp.figure_family == FIGURE_FAMILY_LEAPBASS else sp
            for sp in spans]
