"""The `rotation` tenure law on a spun Form (stage KB3.2: output/nvoice_parts/kb3/design.md;
`planner.spun_rotation_owner`), on the shipped `keyboard_3` formation and the shipped device recipes.

Must-rejects: a lead change off the Form's events; a foundation leading a pedal block; a migration run not the
foundation's; a lead change inside the co-run panel; a starved part (every_part_turn, hard); a part whose only turn
is the co-run panel; a formation with no tenure. E008: properties of the law, never a golden schedule.
"""
import pytest

from common.constants_texture import (
    OWNER_CAUSE_MIGRATION, OWNER_CAUSE_PEDAL, OWNER_CAUSE_SOLO, OWNER_CAUSE_SPIN, OWNER_CAUSE_SWELL,
)
from common.domain_owner_schedule import OwnerSchedule
from common.formation_load import load_formation
from composition_model.device_schedule_geometry import recipes
from planner.device_schedule_owner import migrated_bars
from planner.spun_rotation_owner import _assert_turns, plan_rotation_schedule, spun_lead_events
from tracer import NULL_TRACER

_K3 = load_formation("keyboard_3")
_UPPER, _MIDDLE, _LOWER = (_K3.index(p) for p in ("upper", "middle", "lower"))
# A prelude-like walk: three trade grounds, a solo, an imitation, the gather's pedal (b1-25).
_BLOCKS = ((1, 5, "D.trade"), (6, 3, "D.trade"), (9, 7, "D.trade"), (16, 2, "D.solo"), (18, 4, "D.imitate"),
           (22, 4, "D.pedal"))


def _plan(*, seed: int, migration=None, corun=None, blocks=_BLOCKS, formation=_K3) -> OwnerSchedule:
    return plan_rotation_schedule(
        blocks=blocks, devices=recipes().devices, contract="swap_dialogue", migration=migration, corun=corun,
        formation=formation, first_lead=_UPPER, seed=seed, principal_of=formation.principal_of, tracer=NULL_TRACER)


def _by_bar(schedule: OwnerSchedule) -> dict[int, tuple[int, str]]:
    return {t.start + i: (t.owner, t.cause) for t in schedule.turns for i in range(t.bars)}


def check_the_events_are_the_forms_own() -> None:
    none = frozenset()
    assert spun_lead_events(blocks=_BLOCKS, migrated=none, corun=None) == [6, 9, 16, 18, 22]
    moved = migrated_bars(blocks=_BLOCKS, devices=recipes().devices, migration=(9, 4))
    assert spun_lead_events(blocks=_BLOCKS, migrated=moved, corun=None) == [6, 9, 13, 16, 18, 22]
    # Inside the co-run panel no event survives; its first bar is one.
    assert spun_lead_events(blocks=_BLOCKS, migrated=none, corun=(17, 4)) == [6, 9, 16, 17, 22]


def check_a_migration_is_realised_over_trade_bars_only() -> None:
    """Critique 2: a run the break plan left over a D.solo and the pedal is unrealised there (period_pair's own
    reading), so it fixes no lead and names no bar `migration` outside the trades."""
    moved = migrated_bars(blocks=_BLOCKS, devices=recipes().devices, migration=(14, 10))
    assert moved == frozenset({14, 15})
    for seed in range(20):
        by_bar = _by_bar(_plan(seed=seed, migration=(14, 10)))
        assert {b for b, (_o, c) in by_bar.items() if c == OWNER_CAUSE_MIGRATION} == {14, 15}
        assert by_bar[16][1] == OWNER_CAUSE_SOLO and all(by_bar[b][0] != _LOWER for b in range(22, 26))


@pytest.mark.parametrize("seed", range(40))
def check_the_lead_changes_only_at_an_event_and_every_part_leads(seed: int) -> None:
    by_bar = _by_bar(_plan(seed=seed))
    events = set(spun_lead_events(blocks=_BLOCKS, migrated=frozenset(), corun=None))
    changes = {b for b in by_bar if b - 1 in by_bar and by_bar[b][0] != by_bar[b - 1][0]}
    assert changes <= events, (seed, sorted(changes))
    assert {owner for owner, _c in by_bar.values()} == {_UPPER, _MIDDLE, _LOWER}


@pytest.mark.parametrize("seed", range(40))
def check_the_foundation_never_leads_the_pedal_and_owns_the_migration(seed: int) -> None:
    by_bar = _by_bar(_plan(seed=seed, migration=(9, 4)))
    assert all(owner != _LOWER for owner, cause in by_bar.values() if cause == OWNER_CAUSE_PEDAL)
    assert all(by_bar[b] == (_LOWER, OWNER_CAUSE_MIGRATION) for b in range(9, 13))
    assert by_bar[16][1] == OWNER_CAUSE_SOLO and by_bar[1][1] == OWNER_CAUSE_SPIN


def check_a_foundation_leading_into_a_pedal_hands_over_there() -> None:
    """Deterministic (critique 2): the foundation leads from bar 1; the pedal at bar 4 forces the hand-over."""
    blocks = ((1, 3, "D.trade"), (4, 4, "D.pedal"), (8, 4, "D.imitate"), (12, 4, "D.trade"))
    for seed in range(10):
        schedule = plan_rotation_schedule(
            blocks=blocks, devices=recipes().devices, contract="swap_dialogue", migration=None, corun=None,
            formation=_K3, first_lead=_LOWER, seed=seed, principal_of=_K3.principal_of, tracer=NULL_TRACER)
        by_bar = _by_bar(schedule)
        assert by_bar[1][0] == _LOWER and all(by_bar[b][0] != _LOWER for b in range(4, 8)), by_bar


def check_a_migration_from_the_first_bar_opens_on_the_foundation() -> None:
    by_bar = _by_bar(_plan(seed=3, migration=(1, 3)))
    assert [by_bar[b] for b in (1, 2, 3)] == [(_LOWER, OWNER_CAUSE_MIGRATION)] * 3


@pytest.mark.parametrize("seed", range(20))
def check_the_corun_panel_holds_its_first_bars_lead(seed: int) -> None:
    by_bar = _by_bar(_plan(seed=seed, corun=(18, 4)))
    assert {by_bar[b] for b in range(18, 22)} == {(by_bar[18][0], OWNER_CAUSE_SWELL)}


def check_a_starved_part_is_refused() -> None:
    """Two blocks, one event: three parts cannot all lead (every_part_turn, hard)."""
    with pytest.raises(AssertionError, match="hold no single-owner turn"):
        _plan(seed=1, blocks=((1, 10, "D.trade"), (11, 6, "D.imitate")))


def check_a_part_whose_only_turn_is_the_corun_is_starved() -> None:
    """S4.2: a co-run turn does not count. Upper b1-4, middle b5-8 inside the panel only, lower b9-12."""
    bars_of = [(_UPPER, OWNER_CAUSE_SPIN)] * 4 + [(_MIDDLE, OWNER_CAUSE_SWELL)] * 4 + [(_LOWER, OWNER_CAUSE_SPIN)] * 4
    with pytest.raises(AssertionError, match=r"parts \[%d\]" % _MIDDLE):
        _assert_turns(bars_of=bars_of, first_bar=1, eligible=[_UPPER, _MIDDLE, _LOWER])
    _assert_turns(bars_of=[(o, OWNER_CAUSE_SPIN) for o, _c in bars_of], first_bar=1, eligible=[_UPPER, _MIDDLE, _LOWER])


def check_a_formation_with_no_tenure_is_refused() -> None:
    with pytest.raises(AssertionError, match="states no `tenure`"):
        _plan(seed=1, formation=load_formation("keyboard_3_rh"))
