"""The device-schedule prelude's GEOMETRY: the walked device chain, where each device's
bars land, and the key journey that follows from them.

Split out of device_schedule_model (M008). Every seam of the model re-derives the same
skeleton -- `body_bars` sizes the BODY from it (the terminal ``D.close``'s bars are the close
engine's, appended past the body: close_append), plan_spine reads the key journey off it,
build_spans expands each block, render_body asks which bars are solo, and the trace re-walks
it to explain the run. That re-derivation has to be DETERMINISTIC and
identical at every seam (A005), which is exactly why it is one module and not five copies:
the walk is seeded from the brief, the tiling is proportional to each device's
``span_bars``, and the journey steps a fifth at each ``D.modulate`` and nowhere else (the
round-trip's key signature).

Where ``span_bars`` COMES FROM is ``span_bars_of``, and every seam reads it through there. A
slice that has been span-mined (``analysis.device.extract_span_bars``) carries its own measured
device lengths in its grammar and they win; every other device falls back to the shared authored
``base_recipes.yaml``. The walk's length target, the emergent total and the tiling weights must
all read the SAME number, or the piece's bar count and its blocks disagree (L017).

There is no model-authored framing outside the walk: the 2026-07-15 head-descent intro bar
was excised by operator ruling 2026-08-04 (its premise died with the tiled-fifths body, and
a fixed opening bar made every seed open identically), so every bar that is not a cadence
belongs to a device of the chain. The one prefix is a GENRE's, not the model's: a contract that
opens on a held tonic pedal (the pedal-prelude line, prelude_break_plan.md B1b) prepends
``D.pedal.tonic`` -- the seed's own drawn figure over the tonic -- to the walked chain, so that
line opens on its foundation and every other genre's chain is the walk's.
"""
from __future__ import annotations

import random
from pathlib import Path
from typing import Callable

from common.domain import CadenceSpec, FormalPlan, ResolvedBrief
from composition_model.device_schedule_gather import (
    deploy_pre_cadence_gather,
    widen_gather_backward,
)
from device_schedule.device_schedule_contract import with_opening_pedal
from device_schedule.device_schedule_grammar_load import ScheduleGrammar, load_schedule_grammar
from device_schedule.device_schedule_grammar_recipes import load_recipes
from device_schedule.device_schedule_recipe_types import Recipes
from device_schedule.device_schedule_walk import walk_schedule
from planner.key_planner import dominant

# The mined per-slice grammars (data-generation: analysis/extract_type_grammars.py), and
# the per-slice cell vocabularies beside them (analysis/extract_cell_vocab.py). Public
# because two modules in this package address the directory -- the schedule loader here
# and the cell draw in device_schedule_cells (L002: one home, not a copy per reader).
GRAMMARS_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule"

_SCHEDULE_RNG_SALT: int = 0x5C4ED   # the walk stream (A005: seed-derived, replicated by plan_spine)

# The shared device recipes, loaded once (S2: not per type). A module cache -- the file is read a
# single time across every compose in the process.
_RECIPES_CACHE: "Recipes | None" = None


def recipes() -> Recipes:
    global _RECIPES_CACHE
    if _RECIPES_CACHE is None:
        _RECIPES_CACHE = load_recipes()
    return _RECIPES_CACHE


def grammar_for(*, schedule_type: str) -> ScheduleGrammar:
    assert schedule_type, (
        "device_schedule model needs `schedule_type` on the brief (the prelude type: "
        f"one of {sorted(p.stem for p in GRAMMARS_DIR.glob('*.yaml'))}); set it in the genre YAML"
    )
    return load_schedule_grammar(GRAMMARS_DIR / f"{schedule_type}.yaml")


def mine_inputs() -> dict:
    """The keyword arguments a SPAN MINE needs from the composer, as one map to splat into
    `analysis.device.extract_type_grammars.build_grammar`.

    The mine measures each device's length on a slice, and to solve the ground device's residual
    it must price the devices it declines to mine (the authored `base_recipes.yaml` spans).
    Nothing under src/analysis may import this package, so the ENTRY POINTS hand these down --
    and there are two of them (`tools/analysis/analysis_engine.py` phase 10 and
    `tools/analysis/extract_type_grammars_cli.py`).
    Two call sites each spelling out what the mine needs is how the first version half-landed:
    the CLI got them and the engine's phase 10 did not, which broke every full analysis run. One
    map, splatted at both, so a new composer-side argument reaches both or neither."""
    return {"base_spans": {n: d.span_bars for n, d in recipes().devices.items()}}


def span_bars_of(*, brief: ResolvedBrief) -> Callable[[str], int]:
    """The device -> bars reader for this brief's slice: the slice grammar's own MINED span
    where it has one, else the shared authored base recipe. THE single source of a device's
    length -- the walk's length target, the emergent total and the tiling weights all read it,
    so a slice's mined lengths cannot reach one seam and not another."""
    grammar = grammar_for(schedule_type=brief.schedule_type)
    return lambda dev: grammar.bars_of(dev, base=recipes().span_bars(dev))


def plan_devices(*, brief: ResolvedBrief) -> list[str]:
    """Walk the schedule -> the device plan (incl the terminal D.close). Deterministic from
    the seed (A005), so plan_spine, body_bars and build_spans get the same plan.
    When ``brief.schedule_bars`` is set the walk is LENGTH-TARGETED (draws mined devices to
    fill that many bars), so the SEED varies content and the REQUEST fixes length (any seed ->
    ~schedule_bars); otherwise length is EMERGENT from R."""
    grammar = grammar_for(schedule_type=brief.schedule_type)
    rng = random.Random(brief.seed + _SCHEDULE_RNG_SALT)
    target: int | None = brief.schedule_bars
    devices: list[str] = walk_schedule(
        grammar, rng=rng, r=brief.schedule_r,
        lam=brief.schedule_lambda, mold_piece=brief.schedule_mold,
        target_bars=target, bars_of=span_bars_of(brief=brief),
        forbid_start=recipes().non_tonic_pedal_openers(among=grammar.start),
    )
    # #0207 arc: place the pre-cadence dominant-pedal gather (prelude-scoped, deterministic).
    # At the WALK level so every seam re-derives the same chain (device_schedule_gather). Then the
    # contract's opening (B1b: the interlocked engine opens on a held tonic pedal), prepended to the
    # chain the walk and the gather decided exactly as this seed's `prelude` does -- a no-op under
    # every other contract (device_schedule_contract.with_opening_pedal).
    return with_opening_pedal(
        contract=brief.contract, devices=deploy_pre_cadence_gather(devices=devices, brief=brief))


def body_devices(*, brief: ResolvedBrief) -> list[str]:
    """The walked chain's BODY devices: every device but the terminal ``D.close``, whose bars are
    the close engine's (appended past the body, close_append) and so never body bars. The declared
    body length (`DeviceScheduleModel.body_bars`) and the tiling (`tiled_blocks`) both read this,
    so the walk's mined spans and the bars they are tiled over agree (L017). A walk that is the
    close alone still tiles one body device (the defensive floor the tiling has always had)."""
    body = [d for d in plan_devices(brief=brief) if d != "D.close"]
    return body or ["D.sequence.down"]


def tiled_blocks(
    *, brief: ResolvedBrief, total_bars: int, cadence_bars: set[int],
    required_boundaries: frozenset[int] = frozenset(),
) -> list[tuple[int, int, str]]:
    """(start_bar, bars, device) blocks over the bars that are not cadence bars.
    Same call in plan_spine and build_spans so the key journey and the spans stay in lock-step
    (A005). ``required_boundaries`` (spine only) forces a block seam at each given bar so the
    planned journey's phase boundaries are always realisable as key changes -- callers must derive
    them identically (deterministically from the seed) to keep the two tilings in lock-step."""
    body = body_devices(brief=brief)
    free = [b for b in range(1, total_bars + 1) if b not in cadence_bars]
    blocks = tile(free_bars=free, devices=body, bars_of=span_bars_of(brief=brief),
                  required_boundaries=required_boundaries)
    # #0207 arc: widen the pre-cadence gather so its arpeggio can state the full 4 -> #4 -> 5 apex.
    # Applied HERE, in the shared block derivation, so every seam that re-derives the tiling (spine,
    # build_spans, solo_bars, the trace) sees the same widened blocks (a no-op off the gather).
    return widen_gather_backward(blocks=blocks, brief=brief)


def tile(*, free_bars: list[int], devices: list[str],
         bars_of: Callable[[str], int],
         required_boundaries: frozenset[int] = frozenset()) -> list[tuple[int, int, str]]:
    """Tile the contiguous free bars across the devices, proportional to each device's
    span_bars (>=1 bar each; the single source of the span, not a hardcoded table -- S1.2).
    ``bars_of`` is that source, injected rather than reached for, so the tiling cannot read a
    different length from the walk that produced the devices (``span_bars_of``).
    Returns (start_bar, bars, device) blocks in order.

    ``required_boundaries`` splits a device's bar-chunk into same-device sub-blocks wherever one
    of those bars begins, so a planned phase boundary is always a block seam (spine wiring S4).
    Empty (the default) leaves the tiling byte-identical."""
    n = len(free_bars)
    devices = devices[:n]                                   # defensive: never more blocks than bars
    weights = [bars_of(d) for d in devices]
    total_w = sum(weights)
    counts = [max(1, round(n * w / total_w)) for w in weights]
    while sum(counts) > n:
        counts[counts.index(max(counts))] -= 1
    while sum(counts) < n:
        counts[counts.index(min(counts))] += 1
    out: list[tuple[int, int, str]] = []
    i = 0
    for dev, c in zip(devices, counts):
        chunk = free_bars[i:i + c]
        sub: int = 0                                        # split the chunk at required boundaries
        for j in range(1, len(chunk)):
            if chunk[j] in required_boundaries:
                out.append((chunk[sub], j - sub, dev))
                sub = j
        out.append((chunk[sub], len(chunk) - sub, dev))
        i += c
    return out


def piece_total_bars(*, plan: FormalPlan) -> int:
    """The piece's last bar (figuration spans + cadence bars) -- the shared total the tiling,
    the solo re-derive and the trace all size to."""
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    return max([f.start_bar + f.bars - 1 for f in plan.figurations] + sorted(cadence_bars) or [0])


def solo_bars(*, brief: ResolvedBrief, plan: FormalPlan) -> set[int]:
    """The bars belonging to D.solo blocks (re-derived deterministically), so render_body
    can leave ONE line sounding there. WHICH voice survives is not this function's question --
    it is drawn per piece and resolved from the span's role by
    ``device_schedule_solo.solo_figure_voice`` (#0359); this names the bars only."""
    cadence_bars = {b for c in plan.cadences for b in range(c.bar - c.bars + 1, c.bar + 1)}
    blocks = tiled_blocks(
        brief=brief, total_bars=piece_total_bars(plan=plan), cadence_bars=cadence_bars)
    return {b for start, bars, dev in blocks if dev == "D.solo" for b in range(start, start + bars)}


def key_journey(
    *, blocks: list[tuple[int, int, str]], home: str, cadences: list[CadenceSpec],
) -> list[tuple[int, str]]:
    """Derive the key journey from the device plan: the key steps a fifth at each D.modulate
    (a real modulation), and returns home for the final cadence. Keys change ONLY at modulate
    devices, so a key change in the notes is uniquely a modulate (the round-trip's signature)."""
    out: list[tuple[int, str]] = [(1, home)]
    cur = home
    for start, _bars, dev in blocks:
        if dev == "D.modulate":
            cur = dominant(cur)
            out.append((start, cur))
    if cur != home and cadences:
        close_start = min(c.bar - c.bars + 1 for c in cadences)
        out.append((close_start, home))
    return _dedup_journey(out)


def _dedup_journey(entries: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Keep strictly-ascending start bars (last wins on a tie) and drop consecutive-equal keys."""
    by_bar: dict[int, str] = {}
    for bar, key in entries:
        by_bar[bar] = key
    out: list[tuple[int, str]] = []
    for bar in sorted(by_bar):
        if not out or out[-1][1] != by_bar[bar]:
            out.append((bar, by_bar[bar]))
    return out
