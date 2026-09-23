"""SAME-TREE: a real plan's figuration spans and its owner schedule are one statement (prelude_voices.md S10
S1.0 C3). Split from the owner-law unit tests so a break anywhere in compose's plan prefix fails only this file.

What it proves on real plans of both spun-path Forms: every span is led by the owner of every one of its bars,
and the schedule owns exactly the figuration bars. What it cannot prove, because `build_spans` makes one
`plan_owner_schedule` call that both sides read: that the call's ARGUMENTS are right (plan_break's output
blocks, the break plan's migration, the drawn solo register, the piece length). That wiring is proved against an
independent re-derivation by `tools/nvoice_plan_blocks.device_blocks` (its real-plan test, and the census's
self-check (c) over every body bar of every device plan).
"""
import dataclasses
from pathlib import Path

import yaml

from brief.brief_resolver import resolve
from common.constants_taxonomy import SHELVED_PRESETS
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS
from common.domain import FormalPlan, ResolvedBrief
from composition_model import get_model
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.prelude_arch import PreludeArchModel
from driver_pipeline import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR, resolve_tension_curve
from planner import formal_planner
from tracer import NULL_TRACER

_S: str = "soprano"
_B: str = "bass"
_SWAP: str = "swap_turn"
_PHASE: str = "phase"


# ---- SAME-TREE: the plan's spans and its schedule are one statement ---------------------------

# Compose-free: the plan alone, built by compose's own prefix (driver.compose, from `resolve` to
# `formal_planner.plan`) and stopped before the render. A small seed set per Form.
_DEVICE_SCHEDULE_SEEDS: tuple[int, ...] = (1, 2)
_ARCH_SEEDS: tuple[int, ...] = (1,)


def _genres_on(form: str) -> list[str]:
    """Every live roster genre on *form*, read from data/genres/*.yaml, never named (M010)."""
    genres = sorted(
        p.stem for p in Path(GENRES_DIR).glob("*.yaml")
        if p.stem not in SHELVED_PRESETS
        and (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("form") == form)
    assert genres, f"no live roster genre is on the {form!r} Form; the same-tree check has nothing to test"
    return genres


def _formal_plan(genre: str, seed: int) -> tuple[ResolvedBrief, FormalPlan]:
    """compose's plan prefix: resolve, the tension curve, the scoring, the model, the pair, no `--bars`,
    plan. Nothing written, nothing rendered."""
    brief_dict: dict[str, object] = {"genre": genre, "seed": seed}
    brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
    curve = resolve_tension_curve(brief_dict=brief_dict, affect=brief.affect)
    scoring = _resolve_scoring(brief=brief, humanise_profile=None)[0]
    model = get_model(brief.composition_model)
    pair = model.generate_pair(brief=brief, tracer=NULL_TRACER)
    brief = dataclasses.replace(brief, schedule_bars=None)
    return brief, formal_planner.plan(brief=brief, pair=pair, scoring=scoring, tension_curve=curve, model=model)


def _same_tree_faults(plan: FormalPlan) -> list[str]:
    """Where the plan's figuration spans and its owner schedule disagree: a span whose lead role is
    not its bars' owner, or schedule bars that are not exactly the figuration bars."""
    schedule = plan.owner_schedule
    if schedule is None:
        return ["the plan carries no owner schedule"]
    span_bars = sorted(b for fg in plan.figurations for b in range(fg.start_bar, fg.start_bar + fg.bars))
    faults = [] if span_bars == list(range(schedule.first_bar, schedule.end_bar)) else [
        f"the schedule owns b{schedule.first_bar}-{schedule.end_bar - 1}, the figurations cover {span_bars}"]
    for fg in plan.figurations:
        inside = schedule.first_bar <= fg.start_bar and fg.start_bar + fg.bars <= schedule.end_bar
        owners = schedule.owners(start=fg.start_bar, bars=fg.bars) if inside else ()
        if owners != (fg.lead_role,) * fg.bars:
            faults.append(f"span b{fg.start_bar}+{fg.bars} is {fg.lead_role}-led, the schedule says {owners}")
    return faults


def _plans() -> list[tuple[ResolvedBrief, FormalPlan]]:
    return ([_formal_plan(g, seed) for g in _genres_on(DeviceScheduleModel.name) for seed in _DEVICE_SCHEDULE_SEEDS]
            + [_formal_plan(g, seed) for g in _genres_on(PreludeArchModel.name) for seed in _ARCH_SEEDS])


def check_every_span_lead_role_is_its_bars_owner_on_real_plans() -> None:
    """On real plans of both spun-path Forms: every figuration span is led by the owner of every one
    of its bars, and the schedule owns exactly the figuration bars. The arch's causes are all
    `phase`; a fixed-division piece never has a swap turn. Then the check itself must REJECT a plan
    with one span's lead flipped, and one with a span dropped."""
    plans = _plans()
    assert {b.composition_model for b, _p in plans} == {DeviceScheduleModel.name, PreludeArchModel.name}
    for brief, plan in plans:
        where = (brief.genre, brief.seed)
        assert _same_tree_faults(plan) == [], (where, _same_tree_faults(plan))
        causes = {t.cause for t in plan.owner_schedule.turns}
        assert brief.composition_model != PreludeArchModel.name or causes == {_PHASE}, (where, causes)
        assert brief.contract != CONTRACT_FIXED_LEAPING_BASS or _SWAP not in causes, (where, causes)
    _brief, plan = plans[0]
    first = plan.figurations[0]
    flipped = dataclasses.replace(first, lead_role=_B if first.lead_role == _S else _S)
    doctored = dataclasses.replace(plan, figurations=[flipped, *plan.figurations[1:]])
    assert _same_tree_faults(doctored), "a flipped lead role must be a fault"
    dropped = dataclasses.replace(plan, figurations=list(plan.figurations[:-1]))
    assert _same_tree_faults(dropped), "a schedule owning bars no span covers must be a fault"
