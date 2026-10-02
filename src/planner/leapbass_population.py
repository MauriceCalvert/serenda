"""The praeludium drawn bass's POPULATION and HULL (design C.1, `output/nvoice_parts/bass/design_c.md`; the draw is
`planner.leapbass_rhythm`, whose docstring states the whole draw): every model with SLOWER units of the metre, each
with those units only; the hull of `HULL_BLEND_K` of them spanning two works; a unit's rhythm and a model's own
restatement rate. Split from the draw for M008."""
from __future__ import annotations

import random
from pathlib import Path

from common.artefact_gates import assert_population_floor
from common.constants_planner_axes import HULL_BLEND_K, HULL_MIN_POPULATION
from common.domain_leapbass import model_work
from planner.leapbass_table import LEAPBASS_RHYTHM_PATH, Unit, bar_slots, leapbass_table

_HULL_ATTEMPTS: int = 64            # redraws of the k models until they span two works
# A unit is a RUNNING bar -- never drawn -- when its onsets reach the bar's 16ths over this: half.
_RUNNING_DIVISOR: int = 2

Population = tuple[tuple[str, tuple[Unit, ...]], ...]


def _slower(unit: Unit, slots: int) -> bool:
    """Whether a bar's bass strikes SLOWER than half the bar's 16ths."""
    return len(unit) * _RUNNING_DIVISOR < slots


def rhythm(unit: Unit) -> tuple[int, ...]:
    """A unit's RHYTHM: its onset slots."""
    return tuple(o.slot for o in unit)


def restate_rate(units: tuple[Unit, ...]) -> float:
    """The model's own restatement rate: the share of its consecutive stored units (artefact order: the mine keeps
    only running-figure bars, so a pair may straddle a skipped bar) whose rhythm repeats the one before. A model of
    one unit has no pair and can only restate: 1.0."""
    if len(units) < 2:
        return 1.0
    return sum(rhythm(a) == rhythm(b) for a, b in zip(units, units[1:])) / (len(units) - 1)


def population(*, metre: tuple[int, int], path: Path = LEAPBASS_RHYTHM_PATH) -> Population | None:
    """Every model with SLOWER units of *metre*, each with those units only, by model name; None when the metre is
    under the hull floor and no operator ruling admits it (S6.2 Q1: the piece keeps BWV 850's bass)."""
    key = f"{metre[0]}/{metre[1]}"
    table = leapbass_table(path=path)
    slots = bar_slots(metre)
    slower = ((name, tuple(u for u in units.get(key, ()) if _slower(u, slots))) for name, units in table.models)
    pop = tuple((name, units) for name, units in slower if units)
    ruling = table.floor_exceptions.get(key)
    if len(pop) < HULL_MIN_POPULATION and ruling is None:
        return None
    assert_population_floor(population=len(pop), floor_exception=ruling, source=f"{path} metre {key}")
    assert len({model_work(n) for n, _u in pop}) >= 2, f"{path} metre {key}: a hull needs two works, has {pop}"
    return pop


def hull(*, rng: random.Random, pop: Population) -> Population:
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
