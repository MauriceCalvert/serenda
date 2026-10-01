"""SAME-TREE: a real plan's figuration spans and its owner schedule are one statement (prelude_voices.md S10
S1.0 C3). Split from the owner-law unit tests so a break anywhere in compose's plan prefix fails only this file.

What it proves on real plans of both spun-path Forms: every span is led by the owner of every one of its bars,
and the schedule owns exactly the figuration bars. What it cannot prove, because `build_spans` makes one
`plan_owner_schedule` call that both sides read: that the call's ARGUMENTS are right (plan_break's output
blocks, the break plan's migration, the drawn solo register, the piece length). That wiring is proved against an
independent re-derivation by `tools/nvoice_plan_blocks.device_blocks` (its real-plan test, and the census's
self-check (c) over every body bar of every device plan).

The migration ban (M2) on real plans: a genre whose contract admits no migration plans no `migration` turn at a
seed whose drawn run the pre-ban tree would have realised. Genres are read from the roster, never named (M010).
"""
import dataclasses
import random

from brief.brief_resolver import resolve
from common.constants_planner_axes import SEED_AXIS_BREAK_SALT
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS
from common.domain import FormalPlan
from common.testing.spun_plans import genres_on, plan_prefix, spun_path_forms, spun_plans
from composition_model.device_schedule_break import _place_migration, break_grammar_path, planned_break
from composition_model.device_schedule_geometry import recipes
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.device_schedule_tree import piece_tiling
from composition_model.prelude_arch import PreludeArchModel
from device_schedule.device_schedule_contract import admits_migration
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from planner.break_grammar_vocabulary import load_break_grammar

_SWAP: str = "swap_turn"
_PHASE: str = "phase"
_MIGRATION: str = "migration"
# How far up the seed axis the ban check looks for a seed whose member carries a migration.
_SEED_REACH: int = 90


# ---- SAME-TREE: the plan's spans and its schedule are one statement ---------------------------

# Compose-free (common.testing.spun_plans): the plan alone, built by compose's own prefix and stopped before
# the render, for every live genre on every spun-path Form. A small seed set.
_SEEDS: tuple[int, ...] = (1, 2)


def _same_tree_faults(plan: FormalPlan) -> list[str]:
    """Where the plan's figuration spans and its owner schedule disagree: a span whose lead part is
    not its bars' owner part (K3: one part, end to end), or schedule bars that are not exactly the
    figuration bars."""
    schedule = plan.owner_schedule
    if schedule is None:
        return ["the plan carries no owner schedule"]
    span_bars = sorted(b for fg in plan.figurations for b in range(fg.start_bar, fg.start_bar + fg.bars))
    faults = [] if span_bars == list(range(schedule.first_bar, schedule.end_bar)) else [
        f"the schedule owns b{schedule.first_bar}-{schedule.end_bar - 1}, the figurations cover {span_bars}"]
    for fg in plan.figurations:
        inside = schedule.first_bar <= fg.start_bar and fg.start_bar + fg.bars <= schedule.end_bar
        owners = schedule.owners(start=fg.start_bar, bars=fg.bars) if inside else ()
        if owners != (fg.lead_part,) * fg.bars:
            faults.append(f"span b{fg.start_bar}+{fg.bars} is led by part {fg.lead_part}, the schedule says "
                          f"parts {owners}")
    return faults


def check_every_span_lead_part_is_its_bars_owner_on_real_plans() -> None:
    """On real plans of both spun-path Forms: every figuration span is led by the owner of every one
    of its bars, and the schedule owns exactly the figuration bars. The arch's causes are all
    `phase`; a fixed-division piece never has a swap turn. Then the check itself must REJECT a plan
    with one span's lead flipped, and one with a span dropped."""
    plans = spun_plans(seeds=_SEEDS)
    assert {p.brief.composition_model for p in plans} == {DeviceScheduleModel.name, PreludeArchModel.name}
    for p in plans:
        where = (p.brief.genre, p.brief.seed)
        assert p.scoring.formation is not None, where
        assert _same_tree_faults(p.plan) == [], (where, _same_tree_faults(p.plan))
        causes = {t.cause for t in p.plan.owner_schedule.turns}
        assert p.brief.composition_model != PreludeArchModel.name or causes == {_PHASE}, (where, causes)
        assert p.brief.contract != CONTRACT_FIXED_LEAPING_BASS or _SWAP not in causes, (where, causes)
    plan, formation = plans[0].plan, plans[0].scoring.formation
    assert formation is not None
    first = plan.figurations[0]
    upper, foundation = formation.first_in_order(), formation.foundation()
    flipped = dataclasses.replace(first, lead_part=foundation if first.lead_part == upper else upper)
    doctored = dataclasses.replace(plan, figurations=[flipped, *plan.figurations[1:]])
    assert _same_tree_faults(doctored), "a flipped lead part must be a fault"
    dropped = dataclasses.replace(plan, figurations=list(plan.figurations[:-1]))
    assert _same_tree_faults(dropped), "a schedule owning bars no span covers must be a fault"


# ---- the migration ban on real plans (M2) --------------------------------------------------------------------

def _migrating_seeds(*, genre: str) -> list[int]:
    """The seeds 1.._SEED_REACH whose break-plan member carries a migration, for a *genre* whose contract forbids
    one (its pool is every member, so the member is the unfiltered draw's); [] when the genre admits a migration
    or its slice ships no break grammar."""
    brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief={"genre": genre, "seed": 1})
    path = break_grammar_path(schedule_type=brief.schedule_type)
    if path is None or admits_migration(contract=brief.contract):
        return []
    members = load_break_grammar(path).members
    return [s for s in range(1, _SEED_REACH + 1)
            if any(e.kind == _MIGRATION for e in random.Random(s + SEED_AXIS_BREAK_SALT).choice(members).events)]


def check_a_contract_that_admits_no_migration_plans_no_migration_turn() -> None:
    """On real plans of every spun-path genre whose contract admits no migration (ruled 2026-09-28): at the
    lowest seed whose member draws a migration that the pre-ban tree WOULD have realised -- its run re-placed by
    `_place_migration` into a swap ground of the plan's own tiling -- the plan carries no owner turn of cause
    `migration`, and its break plan keeps the run on `dropped`, never on `events`. Rejects the pre-ban tree (its
    plan has the turn) and a build that records the drop but keeps the event. The seeds (1, 2) of the check
    above draw flat members, so this check finds its own seed, and refuses to pass vacuously."""
    checked: list[tuple[str, int]] = []
    for form in spun_path_forms():
        for genre in genres_on(form):
            for seed in _migrating_seeds(genre=genre):
                spun = plan_prefix(genre=genre, seed=seed)
                causes = {t.cause for t in spun.plan.owner_schedule.turns}
                assert _MIGRATION not in causes, (genre, seed, spun.plan.owner_schedule.turns)
                total, blocks = piece_tiling(brief=spun.brief, plan=spun.plan)
                drawn = planned_break(brief=spun.brief, total_bars=total, blocks=blocks)
                assert drawn.migration is None, (genre, seed, drawn)
                runs = [d.event for d in drawn.dropped if d.event.kind == _MIGRATION]
                assert len(runs) == 1, (genre, seed, drawn.dropped)
                head = _place_migration(plan=dataclasses.replace(drawn, events=drawn.events + (runs[0],)),
                                        blocks=blocks)
                bar, _run = head.migration
                if not any(s <= bar < s + n and recipes().device(d).swap_period_bars is not None
                           for s, n, d in blocks):
                    continue
                checked.append((genre, seed))
                break
    assert checked, "no genre forbidding the migration drew a realisable one in seeds 1-90: the check is vacuous"
