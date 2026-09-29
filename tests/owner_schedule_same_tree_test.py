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

from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS
from common.domain import FormalPlan
from common.domain_formation import Formation
from common.domain_owner_schedule import lead_role_of
from common.testing.spun_plans import spun_plans
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.prelude_arch import PreludeArchModel

_S: str = "soprano"
_B: str = "bass"
_SWAP: str = "swap_turn"
_PHASE: str = "phase"


# ---- SAME-TREE: the plan's spans and its schedule are one statement ---------------------------

# Compose-free (common.testing.spun_plans): the plan alone, built by compose's own prefix and stopped before
# the render, for every live genre on every spun-path Form. A small seed set.
_SEEDS: tuple[int, ...] = (1, 2)


def _same_tree_faults(plan: FormalPlan, formation: Formation) -> list[str]:
    """Where the plan's figuration spans and its owner schedule disagree: a span whose lead role is
    not its bars' owner part's (`lead_role_of` on the piece's *formation*, K2), or schedule bars that are
    not exactly the figuration bars."""
    schedule = plan.owner_schedule
    if schedule is None:
        return ["the plan carries no owner schedule"]
    span_bars = sorted(b for fg in plan.figurations for b in range(fg.start_bar, fg.start_bar + fg.bars))
    faults = [] if span_bars == list(range(schedule.first_bar, schedule.end_bar)) else [
        f"the schedule owns b{schedule.first_bar}-{schedule.end_bar - 1}, the figurations cover {span_bars}"]
    for fg in plan.figurations:
        inside = schedule.first_bar <= fg.start_bar and fg.start_bar + fg.bars <= schedule.end_bar
        owners = tuple(lead_role_of(part=p, formation=formation)
                       for p in schedule.owners(start=fg.start_bar, bars=fg.bars)) if inside else ()
        if owners != (fg.lead_role,) * fg.bars:
            faults.append(f"span b{fg.start_bar}+{fg.bars} is {fg.lead_role}-led, the schedule says {owners}")
    return faults


def check_every_span_lead_role_is_its_bars_owner_on_real_plans() -> None:
    """On real plans of both spun-path Forms: every figuration span is led by the owner of every one
    of its bars, and the schedule owns exactly the figuration bars. The arch's causes are all
    `phase`; a fixed-division piece never has a swap turn. Then the check itself must REJECT a plan
    with one span's lead flipped, and one with a span dropped."""
    plans = spun_plans(seeds=_SEEDS)
    assert {p.brief.composition_model for p in plans} == {DeviceScheduleModel.name, PreludeArchModel.name}
    for p in plans:
        where = (p.brief.genre, p.brief.seed)
        assert p.scoring.formation is not None, where
        assert _same_tree_faults(p.plan, p.scoring.formation) == [], (
            where, _same_tree_faults(p.plan, p.scoring.formation))
        causes = {t.cause for t in p.plan.owner_schedule.turns}
        assert p.brief.composition_model != PreludeArchModel.name or causes == {_PHASE}, (where, causes)
        assert p.brief.contract != CONTRACT_FIXED_LEAPING_BASS or _SWAP not in causes, (where, causes)
    plan, formation = plans[0].plan, plans[0].scoring.formation
    first = plan.figurations[0]
    flipped = dataclasses.replace(first, lead_role=_B if first.lead_role == _S else _S)
    doctored = dataclasses.replace(plan, figurations=[flipped, *plan.figurations[1:]])
    assert _same_tree_faults(doctored, formation), "a flipped lead role must be a fault"
    dropped = dataclasses.replace(plan, figurations=list(plan.figurations[:-1]))
    assert _same_tree_faults(dropped, formation), "a schedule owning bars no span covers must be a fault"
