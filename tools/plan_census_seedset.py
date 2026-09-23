"""plan_census_seedset -- S0 N=2 census item (viii): the S1 seed set, chosen by PLAN property.

Design: docs/Tier3_Design/prelude_voices.md sec 10 S0 item (viii); the S0 build plan's sec 3 (viii) and ruling R9.
It runs LAST: two of its four properties are other items' rows, joined here, never re-derived.

  duple_half_bar  the resolved brief's harmonic rhythm is the half-bar clock (`brief_resolver_genre` narrows it
                  to `bar` on a metre with no half) AND at least one spun bar changes chord at the half -- a bar
                  `register.chord_window.bar_windows` splits, the count the plan tree's CLOCK line states;
  triple          the metre has no half bar (`theory.metre.has_half_bar`: 3/4, 3/8, 9/8);
  solo            item (iii)'s `solo_drawn`: the plan BUILT a D.solo block (`plan_census_solo`);
  migration       item (v)'s `migration.flipped_bars` is non-empty: the drawn migration flips a bar
                  (`plan_census_trade`).

THE RULE IS THE REGISTRATION'S `seed_set` block, read by `seed_set_rule` (exact keys, integer minimums, a fill
this module implements): keep the base set whole, then for each property in the order above, while fewer chosen
seeds carry it than its minimum, add the LOWEST built seed not yet chosen that carries it (`lowest_seed`, the one
fill implemented). A property no remaining seed carries is a STOP, asserted and named: the design's rule cannot be
met on this population, and a smaller rule is not the census's to choose. A base seed the engine refused stays
in the set (the base is the design's) and is listed under `refused_base`; its refusal is item (ii)'s row.

The seed set is the genre the CLI names -- the registration's referent genre, whose seeds the base set lists.
Not decided here: the toccata and prelude_arch gate seeds (Q2) and the invention minor seed (sec 5.5).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import nvoice_preregistration as pre
from nvoice_plan_read import DONE, PlanRead
from planner.half_bar_clock import HALF_BAR
from register.chord_window import bar_windows
from theory.metre import has_half_bar

ARTEFACT = "s1_seed_set.yaml"
LOWEST_SEED = "lowest_seed"
FILLS = (LOWEST_SEED,)             # the registration's `seed_set.fill` tokens this module implements
DUPLE_HALF_BAR, TRIPLE, SOLO, MIGRATION = "duple_half_bar", "triple", "solo", "migration"
PROPERTIES = (DUPLE_HALF_BAR, TRIPLE, SOLO, MIGRATION)   # the fill order, as the registration lists them
MIN_PREFIX = "min_"
RULE_KEYS = ("base", *(MIN_PREFIX + p for p in PROPERTIES), "fill")


@dataclass(frozen=True)
class SeedSetRule:
    base: tuple[int, ...]
    minimum: Mapping[str, int]     # property -> how many chosen seeds must carry it
    fill: str


def seed_set_rule(raw: object, *, where: str) -> SeedSetRule:
    """The registration's `seed_set` block, exactly: a distinct base list, a count per property, the fill."""
    block = pre.exact(raw, RULE_KEYS, where=where)
    minimum = {p: pre.integer(block, MIN_PREFIX + p, where=where) for p in PROPERTIES}
    assert all(n >= 0 for n in minimum.values()), f"{where}: a minimum is a count of seeds, got {minimum}"
    return SeedSetRule(base=pre.integers(block, "base", where=where), minimum=minimum,
                       fill=pre.one_of(block, "fill", allowed=FILLS, where=where))


def measure(read: PlanRead) -> list[dict[str, object]]:
    """The plan's own two properties (and the half-bar count they rest on); [] for a plan that did not build."""
    if read.stage_reached != DONE:
        return []
    brief, plan = read.brief, read.plan
    assert brief is not None and plan is not None, f"plan_census_seedset: {read.genre}/{read.seed} is {DONE} unbuilt"
    spun = [bar for f in plan.figurations if f.spun_cell is not None
            for bar in range(f.start_bar, f.start_bar + f.bars)]
    split = sum(len(bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)) > 1 for bar in spun)
    return [{"genre": read.genre, "seed": read.seed, "key": brief.home_key,
             "metre": f"{brief.metre[0]}/{brief.metre[1]}", "harmonic_rhythm": brief.harmonic_rhythm,
             "split_bars": split, DUPLE_HALF_BAR: brief.harmonic_rhythm == HALF_BAR and split > 0,
             TRIPLE: not has_half_bar(metre=brief.metre)}]


def _by_seed(rows: Sequence[Mapping[str, object]], *, genre: str, what: str) -> dict[int, Mapping[str, object]]:
    out: dict[int, Mapping[str, object]] = {}
    for row in (r for r in rows if r["genre"] == genre):
        seed = pre.integer(row, "seed", where=what)
        assert seed not in out, f"plan_census_seedset: {what} has two rows for {genre} seed {seed}"
        out[seed] = row
    return out


def seed_rows(*, props: Sequence[Mapping[str, object]], solo_rows: Sequence[Mapping[str, object]],
              trade_rows: Sequence[Mapping[str, object]], genre: str) -> list[dict[str, object]]:
    """One row per built seed of `genre`, ascending: its own properties joined with (iii)'s and (v)'s rows."""
    solo, trade = (_by_seed(solo_rows, genre=genre, what="solo.yaml"),
                   _by_seed(trade_rows, genre=genre, what="trade_clock.yaml"))
    out: list[dict[str, object]] = []
    for seed, row in sorted(_by_seed(props, genre=genre, what=ARTEFACT).items()):
        absent = [what for what, rows in (("solo.yaml", solo), ("trade_clock.yaml", trade)) if seed not in rows]
        assert not absent, (
            f"plan_census_seedset: {genre} seed {seed} built but has no {absent} row -- the seed set's genre must be "
            f"a device_schedule one, whose plans both items measure")
        migration = trade[seed]["migration"]
        assert isinstance(migration, dict), f"plan_census_seedset: {genre} seed {seed}'s migration is not a mapping"
        out.append({**{k: v for k, v in row.items() if k != "genre"}, SOLO: bool(solo[seed]["solo_drawn"]),
                    MIGRATION: bool(migration["flipped_bars"])})
    return out


def _fill(*, rows: Sequence[Mapping[str, object]], chosen: Sequence[int], prop: str, need: int,
          genre: str) -> list[int]:
    """The lowest unchosen seeds carrying `prop`, as many as the chosen set is short of `need`."""
    have = sum(1 for r in rows if r["seed"] in chosen and r[prop])
    spare = [int(r["seed"]) for r in rows if r[prop] and r["seed"] not in chosen]
    short = max(0, need - have)
    assert short <= len(spare), (
        f"plan_census_seedset: {genre}: {have} chosen seed(s) and {len(spare)} other(s) are {prop}; the registered "
        f"rule asks {need}. The design's S1 seed-set rule cannot be met on this population -- a stop: widen the "
        f"population or take the rule to the design, never shrink it here")
    return spare[:short]


def seed_set(*, rows: Sequence[Mapping[str, object]], rule: SeedSetRule, genre: str) -> dict[str, object]:
    """The S1 seed set: the rule echoed, every built seed's properties, the chosen set and why each seed was added."""
    built = {r["seed"] for r in rows}
    chosen, added = list(rule.base), {}
    for prop in PROPERTIES:
        added[prop] = _fill(rows=rows, chosen=chosen, prop=prop, need=rule.minimum[prop], genre=genre)
        chosen.extend(added[prop])
    return {"rule": {"base": list(rule.base), **{MIN_PREFIX + p: n for p, n in rule.minimum.items()},
                     "fill": rule.fill},
            "genre": genre, "seeds": [dict(r) for r in rows], "chosen": sorted(chosen), "added_for": added,
            "carried": {p: sum(1 for r in rows if r["seed"] in chosen and r[p]) for p in PROPERTIES},
            "refused_base": [s for s in rule.base if s not in built]}
