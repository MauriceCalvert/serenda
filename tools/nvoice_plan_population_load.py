"""nvoice_plan_population_load -- WHICH PLANS the S0 N=2 census builds, read as DATA.

`data/mined/nvoice/plan_census_2v/plan_population.yaml`, descriptor `nvoice_plan_population` v1: one row per
genre, an inclusive seed range and a home key (`null` = the seed-drawn key). It is an authored input beside the
census's outputs, like `finals_census/prior_sec_3_4.yaml`; it is not a corpus population, so it is not in
`data/selection/`.

EXTERNAL DATA, SO EVERY READ THROWS, through `nvoice_preregistration`'s readers (never a third copy): a missing
or unknown key, an empty `plans`, a seed range whose first is past its last, a seed that is a bool or a float,
a (genre, seed) stated twice, a genre with no `data/genres/<genre>.yaml`, a genre that is a path rather than a
name, a forced key that is empty or not a key, and a schema or version this reader does not implement.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Mapping

import nvoice_preregistration as pre
from brief.brief_slice import slice_name
from driver_scoring import GENRES_DIR
from theory.harmony_scale import parse_key

POPULATION_FILE = "plan_population.yaml"
SCHEMA = "nvoice_plan_population"
VERSION = 1
TOP_KEYS = (pre.SCHEMA_KEY, pre.VERSION_KEY, "plans")
PLAN_KEYS = ("genre", "seeds", "home_key")
SEED_KEYS = ("first", "last")

PlanKey = tuple[str, int, str | None]


def load_plan_population(directory: Path) -> tuple[PlanKey, ...]:
    """Every (genre, seed, home_key) the census builds, in the file's order (row by row, seeds ascending)."""
    body = pre.read(directory, schema=SCHEMA, version=VERSION, keys=TOP_KEYS, file_name=POPULATION_FILE)
    where = str(directory / POPULATION_FILE)
    plans = pre.rows(body, "plans", keys=PLAN_KEYS, where=where)
    assert plans, f"{where}: `plans` is empty; a census of no plans measures nothing"
    out = tuple(key for i, row in enumerate(plans) for key in _plan_keys(row, where=f"{where}: plans[{i}]"))
    twice = sorted(f"{g} {s}" for (g, s), n in Counter((g, s) for g, s, _k in out).items() if n > 1)
    assert not twice, f"{where}: (genre, seed) stated more than once: {twice}. A plan is built once; drop the repeat"
    return out


def _plan_keys(row: Mapping[str, object], *, where: str) -> list[PlanKey]:
    genre = pre.text(row, "genre", where=where)
    slice_name(merged={"genre": genre}, key="genre")   # refuses a path: `/`, a backslash, `.`, `..`
    assert (GENRES_DIR / f"{genre}.yaml").is_file(), (
        f"{where}: genre {genre!r} has no genre file {GENRES_DIR / (genre + '.yaml')}; name a genre that exists")
    seeds = pre.exact(row["seeds"], SEED_KEYS, where=f"{where}: seeds")
    first = pre.integer(seeds, "first", where=f"{where}: seeds")
    last = pre.integer(seeds, "last", where=f"{where}: seeds")
    assert first <= last, f"{where}: seeds first {first} is past last {last}; the range is inclusive first..last"
    home_key = _home_key(row, where=where)
    return [(genre, seed, home_key) for seed in range(first, last + 1)]


def _home_key(row: Mapping[str, object], *, where: str) -> str | None:
    """`null` is the seed-drawn key. A forced key must parse as a key (`auto` is spelled null here)."""
    if row["home_key"] is None:
        return None
    key = pre.text(row, "home_key", where=where)
    parse_key(key)
    return key
