"""plan_census_trade -- census items (iv) halving-affected bars and (v) trade blocks, migration and the realised
owner-change rate (prelude_voices.md sec 10 S0, N=2 census). They are the two Items `halving.yaml` and
`trade_clock.yaml`.

Both read a DeviceScheduleModel plan through `nvoice_plan_blocks.device_blocks`, the device blocks and break
plan re-derived by HEAD's own functions and proved against the plan. Any other plan, and a plan the engine
refused, gives no row: item (ii) records the refusals. The row cores (`halving_row`, `trade_clock_row`) are pure
over blocks and figuration spans, and `trade_inputs` re-runs the three self-checks on what it is handed. A
block list that disagrees with the plan therefore stops the census here too, not only inside `device_blocks`.
The arithmetic is `plan_census_trade_roles`.

(iv) `halving.yaml`, one row per plan: the swap sub-blocks, the piece's press bar, and the bars the halving
changes before and after the migration (R5). A fixed contract never trades, so it gives 0 by construction.

(v) `trade_clock.yaml`, one row per plan:
- the swap sub-blocks and the merged grounds;
- the migration: its bar and run, whether the bar is in a swap ground, and the bars it actually flips;
- the plan's own realised rate under both R6 scopes;
- the P x halving sweep and its `realisable_range` over `whole_piece_chain`;
- `head_row`, which ASSERTS that the HEAD-period/press row equals the plan's roles bar for bar.
On a fixed contract the sweep does not apply: `rates` is [], and `realisable_range` and `head_row` are None.

THE (v) HARD STOP, operational (registration `definitions.trade_clock_stop`: `median_outside_range_on_majority`).
It is evaluated over the device_schedule plans OF THE REFERENT GENRE (the registration's `referent.genre`, the
"prelude plans" its definition names; the CLI hands it over) whose contract TRADES, meaning a swap period is not
None. Another genre's trading plans never join its denominator: Bach's prelude rates are its referent. It FIRES
when the registered Bach per-piece median lies outside the plan's realisable_range on MORE THAN HALF of them. The
q10 and q90 coverage counts are reported beside it. The numbers are the registration's `trade_clock_referent` block, which
`referent_of` reads for the census CLI -- the one reader of the registration, which checks the rule token against
TRADE_CLOCK_STOPS and hands the stop its numbers -- never typed here, and never re-read from a fixed folder.

PRIVATE CROSS-MODULE READ, into src/ this S0 stage may not edit (promotion owed, with the exact site):
`composition_model.device_schedule_break._in_swap_ground`. It is the engine's own test of where a migration can
sound, and restating it here would be the worse defect.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import nvoice_preregistration as pre
import plan_census_trade_roles as tr
import texture_grammar_stats as st
from common.domain import FigurationSpec
from composition_model.device_schedule_break import _in_swap_ground
from composition_model.device_schedule_geometry import recipes
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.device_schedule_seat import merged_grounds
from nvoice_plan_blocks import (LEAD_LABELS, Block, CensusClock, device_blocks, head_clock, planned_roles,
                                verify_blocks)
from nvoice_plan_read import DONE, Item, PlanRead

MEDIAN_OUTSIDE_ON_MAJORITY = "median_outside_range_on_majority"
TRADE_CLOCK_STOPS = (MEDIAN_OUTSIDE_ON_MAJORITY,)  # the tokens registration definitions.trade_clock_stop may name
REFERENT, QUANTILES = "trade_clock_referent", ("q10", "median", "q90")
HALVING_ARTEFACT, TRADE_CLOCK_ARTEFACT = "halving.yaml", "trade_clock.yaml"


@dataclass(frozen=True)
class Trade:
    """One plan's trade inputs, proved against its figuration spans."""
    blocks: tuple[Block, ...]
    swap: tuple[tr.SwapBlock, ...]
    roles: Mapping[int, str]        # bar -> the plan's lead part in the census's word for it, every figuration bar
    spun: frozenset[int]            # the bars inside a span carrying a spun_cell
    contract: str
    total_bars: int
    migration: tr.Migration
    clock: CensusClock              # the clock the plan was built with (HEAD's: `planned_roles` asserts it)


def trade_inputs(*, blocks: Sequence[Block], figurations: Sequence[FigurationSpec], contract: str,
                 total_bars: int, migration: tr.Migration, clock: CensusClock) -> Trade:
    """The inputs of both rows, with self-checks (a), (b) and (c) ASSERTED on them (`verify_blocks`), under
    HEAD's *clock* (`planned_roles` refuses any other)."""
    verify_blocks(blocks=blocks, figurations=figurations, planned=planned_roles(
        blocks=blocks, contract=contract, total_bars=total_bars, migration=migration, clock=clock))
    spans = [(f, range(f.start_bar, f.start_bar + f.bars)) for f in figurations]
    return Trade(blocks=tuple(blocks), swap=tuple(tr.swap_blocks(blocks=blocks, contract=contract,
                                                                 total_bars=total_bars, clock=clock)),
                 roles={bar: LEAD_LABELS[f.lead_part] for f, bars in spans for bar in bars},
                 spun=frozenset(bar for f, bars in spans if f.spun_cell is not None for bar in bars),
                 contract=contract, total_bars=total_bars, migration=migration, clock=clock)


def _trades(t: Trade) -> bool:
    return any(b.swap is not None for b in t.swap)


def halving_row(t: Trade) -> dict[str, object]:
    press = tr.one((b.press for b in t.swap), what="press bar")
    affected = tr.halving_affected(blocks=t.swap, migration=t.migration, clock=t.clock)
    return {"contract": t.contract, "contract_fixed": (not _trades(t)) if t.swap else None,
            "total_bars": t.total_bars, "press_bar": press,
            "sub_blocks": [{"start": b.start, "bars": b.bars, "device": b.device,
                            "contains_press": press is not None and b.start <= press < b.start + b.bars}
                           for b in t.swap],
            "affected": affected, "counts": {scope: len(bars) for scope, bars in affected.items()}}


def trade_clock_row(t: Trade) -> dict[str, object]:
    trades = _trades(t)
    rates = (tr.sweep(blocks=t.swap, plan_roles=t.roles, spun=t.spun, migration=t.migration, clock=t.clock)
             if trades else [])
    first, run = t.migration if t.migration is not None else (None, None)
    return {"contract": t.contract, "contract_fixed": (not trades) if t.swap else None, "trades": trades,
            "sub_blocks": [{"start": b.start, "bars": b.bars, "device": b.device, "swap": b.swap} for b in t.swap],
            "merged_grounds": [{"start": s, "bars": n} for s, n in merged_grounds(blocks=list(t.blocks),
                                                                                 skip=frozenset())],
            "migration": {"bar": first, "run": run,
                          "in_swap_ground": None if first is None else _in_swap_ground(blocks=list(t.blocks),
                                                                                       bar=first),
                          "flipped_bars": tr.flipped_bars(blocks=t.swap, migration=t.migration, clock=t.clock)},
            "realised": tr.scope_rates(roles=t.roles, spun=t.spun, blocks=t.swap),
            "head_row": (tr.head_row(blocks=t.swap, plan_roles=t.roles, migration=t.migration, clock=t.clock)
                         if trades else None),
            "rates": rates, "realisable_range": tr.realisable_range(rates)}


def _read_trade(read: PlanRead) -> Trade | None:
    """The proved inputs of a finished DeviceScheduleModel plan; None for any other plan (no row)."""
    if read.stage_reached != DONE or not isinstance(read.model, DeviceScheduleModel):
        return None
    clock = head_clock(devices=recipes().devices)
    found = device_blocks(read, clock=clock)
    return trade_inputs(blocks=found.blocks, figurations=read.plan.figurations, contract=read.brief.contract,
                        total_bars=read.plan.total_bars, migration=found.break_plan.migration, clock=clock)


def measure_halving(read: PlanRead) -> list[dict[str, object]]:
    t = _read_trade(read)
    return [] if t is None else [{"genre": read.genre, "seed": read.seed, "key": read.brief.home_key,
                                  **halving_row(t)}]


def measure_trade_clock(read: PlanRead) -> list[dict[str, object]]:
    t = _read_trade(read)
    return [] if t is None else [{"genre": read.genre, "seed": read.seed, "key": read.brief.home_key,
                                  **trade_clock_row(t)}]


def _by_genre(rows: Sequence[Mapping[str, object]]) -> dict[str, list[Mapping[str, object]]]:
    out: dict[str, list[Mapping[str, object]]] = {}
    for row in rows:
        out.setdefault(str(row["genre"]), []).append(row)
    return out


def summarise_halving(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    return {"by_genre": {genre: {
        "plans": len(got), "contract_fixed": sum(r["contract_fixed"] is True for r in got),
        "plans_affected": {k: sum(bool(r["counts"][k]) for r in got) for k in tr.HALVING_ROLES},
        "affected_bars": {k: sum(r["counts"][k] for r in got) for k in tr.HALVING_ROLES},
    } for genre, got in _by_genre(rows).items()}}


def summarise_trade_clock(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """Per genre. The (v) stop is not here: it needs the registration's referent, so the CLI evaluates it
    (`trade_clock_stop`) and states it in predictions.yaml."""
    return {"by_genre": {genre: {
        "plans": len(got), "trading": sum(r["trades"] is True for r in got),
        "head_rows_equal_plan": sum(r["head_row"] is not None and r["head_row"]["equals_plan"] for r in got),
        "migrations_drawn": sum(r["migration"]["bar"] is not None for r in got),
        "migrations_in_swap_ground": sum(r["migration"]["in_swap_ground"] is True for r in got),
        "plans_with_flipped_bars": sum(bool(r["migration"]["flipped_bars"]) for r in got),
        "flipped_bars": sum(len(r["migration"]["flipped_bars"]) for r in got),
    } for genre, got in _by_genre(rows).items()}}


def trade_clock_stop(rows: Sequence[Mapping[str, object]], *, referent: Mapping[str, float],
                     genre: str) -> dict[str, object]:
    """The (v) hard stop, `median_outside_range_on_majority`, over `genre`'s plans whose contract trades."""
    trading = [r for r in rows if r["genre"] == genre and r["trades"] is True]
    assert trading, (f"trade_clock_stop: no {genre!r} plan trades, so the (v) stop has no population; run the "
                     f"registered population (its referent genre's plans trade), never a subset")
    outside = [r for r in trading if not _covers(r["realisable_range"], referent["median"])]
    return {"rule": MEDIAN_OUTSIDE_ON_MAJORITY, "genre": genre, "referent": dict(referent),
            "plans_trading": len(trading),
            "median_outside_count": len(outside), "fires": 2 * len(outside) > len(trading),
            "median_outside": [{"genre": r["genre"], "seed": r["seed"], "realisable_range": r["realisable_range"]}
                               for r in outside],
            "q10_covered_count": sum(_covers(r["realisable_range"], referent["q10"]) for r in trading),
            "q90_covered_count": sum(_covers(r["realisable_range"], referent["q90"]) for r in trading)}


def design_comparison(rows: Sequence[Mapping[str, object]], *, genre: str) -> dict[str, object]:
    """The staged numbers the registration's quoted design values are read AGAINST. A design value is a
    CITATION, so a difference is a discrepancy to report beside it, never a verdict. Over `genre`'s trading
    plans: each plan's realised whole-piece-chain rate with their q10/q50/q90, and per period P the median
    whole-piece-chain rate of the press-halved re-roll (the engine's reading of the nominal rate by period)."""
    trading = [r for r in rows if r["genre"] == genre and r["trades"] is True]
    realised = {r["seed"]: r["realised"][tr.WHOLE_PIECE_CHAIN]["rate"] for r in trading}
    by_period = {period: [x[tr.WHOLE_PIECE_CHAIN]["rate"] for r in trading for x in r["rates"]
                          if x["P"] == period and x["halving"] == tr.PRESS and x[tr.WHOLE_PIECE_CHAIN]["rate"] is not None]
                 for period in tr.PERIODS}
    return {"genre": genre, "plans_trading": len(trading),
            "realised_whole_piece_chain": {
                "q10_50_90": st.quantiles([v for v in realised.values() if v is not None], places=st.SHARE_PLACES),
                "by_seed": realised},
            "press_whole_piece_chain_median_by_period": {
                period: None if not got else st.quantiles(got, (0.5,), places=st.SHARE_PLACES)[0]
                for period, got in by_period.items()}}


def _covers(span: object, value: float) -> bool:
    """Whether a realisable_range holds *value*, with the registration's own band rule and slack. A plan
    that realises no rate at all (None) covers nothing."""
    return isinstance(span, dict) and pre.band_verdict(value, span["min"], span["max"]) == pre.IN_BAND


def referent_of(raw: object, *, where: str) -> dict[str, float]:
    """The (v) stop's numbers from the registration's `trade_clock_referent` block, exactly: q10, median and q90
    as numbers, ordered, and the design's text they were read from."""
    block = pre.exact(raw, (*QUANTILES, "as_written"), where=where)
    pre.text(block, "as_written", where=where)
    got = {q: pre.number(block, q, where=where) for q in QUANTILES}
    assert got["q10"] <= got["median"] <= got["q90"], f"{where}: {got} is not ordered q10 <= median <= q90"
    return got


ITEMS: tuple[Item, ...] = (
    Item(artefact=HALVING_ARTEFACT, measure=measure_halving, summarise=summarise_halving),
    Item(artefact=TRADE_CLOCK_ARTEFACT, measure=measure_trade_clock, summarise=summarise_trade_clock),
)
