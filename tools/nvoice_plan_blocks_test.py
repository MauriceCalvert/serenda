"""tools/nvoice_plan_blocks: the block re-derivation's self-checks and the swap roles, against production's.

No compose: blocks, figuration spans and owner schedules are hand-built (dto_builders, `of_bars`). Falsifiers
first (E007) -- the three self-checks each REFUSE the fixture that breaks them: a role list that disagrees with
the plan (c), on a swap bar and on a bar of another cause; a re-derived schedule that is not the plan's turn for
turn, one that owns other bars than the blocks, and a plan that carries none (c); a span that crosses a block
seam (b); and a block union that differs from the figuration body (a). The trade view (`planned_roles`) is
pinned to production's `plan_owner_schedule` on the swap bars. The re-derivation on real plans is proved by the
census run itself, where every device_schedule plan passes these asserts.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_blocks as blk  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.constants_texture import OWNER_CAUSE_PEDAL, OWNER_CAUSE_SOLO, OWNER_CAUSE_SPIN  # noqa: E402
from common.constants_texture import OWNER_CAUSE_SWAP_TURN  # noqa: E402
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE  # noqa: E402
from common.domain_span_texture import OwnerSchedule, of_bars  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan  # noqa: E402
from composition_model import get_model  # noqa: E402
from composition_model.device_schedule_geometry import recipes  # noqa: E402
from planner.device_schedule_owner import plan_owner_schedule  # noqa: E402

S, B = "soprano", "bass"
BLOCKS = [(1, 4, "D.trade"), (5, 2, "D.pedal")]


def _spans(*runs: tuple[int, int, str]) -> list:
    return [a_figuration_spec(start_bar=s, bars=n, lead_role=role) for s, n, role in runs]


GOOD_SPANS = _spans((1, 2, S), (3, 1, B), (4, 1, S), (5, 2, S))
GOOD_PLANNED = {1: S, 2: S, 3: B, 4: S}
T, P = OWNER_CAUSE_SWAP_TURN, OWNER_CAUSE_PEDAL
GOOD_SCHEDULE = of_bars(first_bar=1, owners=[S, S, B, S, S, S], causes=[T, T, T, T, P, P])


def _read(model_name: str, stage: str = DONE) -> PlanRead:
    return PlanRead(genre="fixture", seed=1, home_key=None, stage_reached=stage, refusal=None, brief=a_brief(),
                    scoring=None, model=get_model(model_name), pair=None, plan=a_plan(), trace=())


def check_consistent_blocks_pass_and_count_the_planned_bars() -> None:
    assert blk.verify_blocks(blocks=BLOCKS, figurations=GOOD_SPANS, planned=GOOD_PLANNED) == 4


def check_the_whole_schedule_checks_every_body_bar_and_counts_each_cause() -> None:
    assert blk.owner_roles(GOOD_SCHEDULE) == {1: S, 2: S, 3: B, 4: S, 5: S, 6: S}
    assert blk.verify_blocks(blocks=BLOCKS, figurations=GOOD_SPANS, planned=blk.owner_roles(GOOD_SCHEDULE)) == 6
    assert blk.verify_schedule(derived=GOOD_SCHEDULE, carried=GOOD_SCHEDULE, blocks=BLOCKS) == {P: 2, T: 4}


def check_a_role_list_that_disagrees_with_the_plan_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"\(c\).*3: \('soprano', 'bass'\)"):
        blk.verify_blocks(blocks=BLOCKS, figurations=GOOD_SPANS, planned={**GOOD_PLANNED, 3: S})


def check_a_plan_whose_roles_disagree_off_the_swap_blocks_is_refused() -> None:
    """(c) is every cause now: a D.solo block the schedule gives the bass, which the plan leads from the top."""
    solo = [(1, 4, "D.trade"), (5, 2, "D.solo")]
    derived = of_bars(first_bar=1, owners=[S, S, B, S, B, B], causes=[T, T, T, T, OWNER_CAUSE_SOLO, OWNER_CAUSE_SOLO])
    with pytest.raises(AssertionError, match=r"\(c\).*\{5: \('bass', 'soprano'\), 6: \('bass', 'soprano'\)\}"):
        blk.verify_blocks(blocks=solo, figurations=GOOD_SPANS, planned=blk.owner_roles(derived))


def check_a_schedule_that_is_not_the_plans_turn_for_turn_is_refused() -> None:
    """The same owner on every bar for a different REASON is still a different schedule."""
    spun = of_bars(first_bar=1, owners=[S, S, B, S, S, S], causes=[T, T, T, T, OWNER_CAUSE_SPIN, OWNER_CAUSE_SPIN])
    with pytest.raises(AssertionError, match=r"\(c\): turn index -> .*\(3, OwnerTurn\(start=5, .*cause='spin'\), "
                                             r"OwnerTurn\(start=5, .*cause='pedal'\)\)"):
        blk.verify_schedule(derived=spun, carried=GOOD_SCHEDULE, blocks=BLOCKS)
    short = of_bars(first_bar=1, owners=[S, S, B, S, S], causes=[T, T, T, T, P])
    with pytest.raises(AssertionError, match=r"\(c\): turn index -> .*\(3, OwnerTurn\(start=5, bars=1"):
        blk.verify_schedule(derived=short, carried=GOOD_SCHEDULE, blocks=BLOCKS)


def check_a_carried_schedule_with_an_extra_trailing_turn_is_refused() -> None:
    """The turn-for-turn comparison must see a turn the derived schedule does not have at all."""
    extra = of_bars(first_bar=1, owners=[S, S, B, S, S, S, B],
                    causes=[T, T, T, T, P, P, T])
    with pytest.raises(AssertionError, match=r"\(c\): turn index -> .*\(4, None, OwnerTurn\(start=7"):
        blk.verify_schedule(derived=GOOD_SCHEDULE, carried=extra, blocks=BLOCKS)


def check_a_schedule_that_owns_other_bars_than_the_blocks_is_refused() -> None:
    short = of_bars(first_bar=1, owners=[S, S, B, S, S], causes=[T, T, T, T, P])
    with pytest.raises(AssertionError, match=r"\(c\): the schedule owns bars \[6\]"):
        blk.verify_schedule(derived=short, carried=short, blocks=BLOCKS)


def check_a_plan_that_carries_no_owner_schedule_is_refused() -> None:
    with pytest.raises(AssertionError, match="carries no owner schedule"):
        blk.verify_schedule(derived=GOOD_SCHEDULE, carried=None, blocks=BLOCKS)


def check_a_span_across_a_block_seam_is_refused() -> None:
    crossing = _spans((1, 2, S), (3, 1, B), (4, 2, S), (6, 1, S))
    with pytest.raises(AssertionError, match=r"\(b\).*\(4, 2\)"):
        blk.verify_blocks(blocks=BLOCKS, figurations=crossing, planned=GOOD_PLANNED)


def check_a_block_union_that_differs_from_the_body_is_refused() -> None:
    short_body = _spans((1, 2, S), (3, 1, B), (4, 1, S), (5, 1, S))
    with pytest.raises(AssertionError, match=r"\(a\).*\[6\]"):
        blk.verify_blocks(blocks=BLOCKS, figurations=short_body, planned=GOOD_PLANNED)


def check_overlapping_blocks_or_spans_are_refused() -> None:
    with pytest.raises(AssertionError, match="the blocks overlap"):
        blk.verify_blocks(blocks=[(1, 4, "D.trade"), (4, 3, "D.pedal")], figurations=GOOD_SPANS, planned={})
    with pytest.raises(AssertionError, match="figuration spans overlap"):
        blk.verify_blocks(blocks=BLOCKS, figurations=GOOD_SPANS + _spans((6, 1, S)), planned={})


def check_a_fixed_contract_is_all_soprano_before_the_migration() -> None:
    assert blk.block_roles(start=5, bars=4, swap=None, halve_from=None, migration=None) == [S] * 4


def check_the_migration_flips_its_run_and_nothing_else() -> None:
    before = blk.block_roles(start=1, bars=8, swap=2, halve_from=None, migration=None)
    after = blk.block_roles(start=1, bars=8, swap=2, halve_from=None, migration=(4, 2))
    assert after == [B if bar in (4, 5) else role for bar, role in enumerate(before, start=1)]
    assert blk.block_roles(start=1, bars=8, swap=2, halve_from=None, migration=(20, 3)) == before
    assert before[:2] == [S, S] and B in before, "a swap block hands the figure over"


def check_an_empty_block_is_refused() -> None:
    with pytest.raises(AssertionError, match="is empty"):
        blk.block_roles(start=3, bars=0, swap=2, halve_from=None, migration=None)


def check_only_swap_blocks_are_planned() -> None:
    swap = blk.planned_roles(blocks=[(1, 6, "D.trade"), (7, 3, "D.pedal")], contract=CONTRACT_SWAP_DIALOGUE,
                             total_bars=12, migration=None)
    assert sorted(swap) == list(range(1, 7)) and B in swap.values()
    fixed = blk.planned_roles(blocks=[(1, 6, "D.trade"), (7, 3, "D.pedal")], contract=CONTRACT_FIXED_LEAPING_BASS,
                              total_bars=12, migration=(2, 2))
    assert fixed == {1: S, 2: B, 3: B, 4: S, 5: S, 6: S}, "a fixed contract still migrates"


@pytest.mark.parametrize("contract", [CONTRACT_SWAP_DIALOGUE, CONTRACT_FIXED_LEAPING_BASS])
@pytest.mark.parametrize("migration", [None, (5, 4), (11, 4)])
def check_the_trade_view_is_productions_schedule_on_the_swap_bars(contract: str,
                                                                  migration: tuple[int, int] | None) -> None:
    """The sweep's arithmetic at HEAD's own period IS production's: two abutting trades (each restarting), the
    press bar inside the second (round(16 * .65) = 10, in b7-12), a migration inside, across a seam and clipped."""
    blocks = [(1, 6, "D.trade"), (7, 6, "D.trade"), (13, 3, "D.pedal")]
    schedule: OwnerSchedule = plan_owner_schedule(blocks=blocks, devices=recipes().devices, contract=contract,
                                                  total_bars=16, migration=migration, solo_role=S, seed=1)
    trade = {bar: owner for bar, owner in blk.owner_roles(schedule).items() if bar <= 12}
    assert blk.planned_roles(blocks=blocks, contract=contract, total_bars=16, migration=migration) == trade


def check_a_plan_that_is_not_device_schedule_or_not_finished_is_refused() -> None:
    with pytest.raises(AssertionError, match="not a device_schedule one"):
        blk.device_blocks(_read("imitative"))
    with pytest.raises(AssertionError, match="has no finished plan"):
        blk.device_blocks(_read("device_schedule", stage="plan"))


# --- the WIRING on real plans ---------------------------------------------------------------------------------

# Seeds 7 and 19: on the roster's device-schedule genres they carry, between them, every owner cause the
# device walk produces -- swap turns, a migration run, a D.solo block, develop rosalias, plain spins and a
# pedal (measured 2026-09-23). The check does not require that coverage; it is why these seeds were chosen.
_WIRING_SEEDS: tuple[int, ...] = (7, 19)


def check_device_blocks_proves_real_plans_every_bar_and_every_cause() -> None:
    """`build_spans` makes ONE `plan_owner_schedule` call that both the spans and the carried schedule
    read, so only an INDEPENDENT re-derivation can catch wrong arguments in it (pre-break blocks, no
    migration, a literal solo register, a wrong piece length). `device_blocks` re-derives from
    plan_break's own output, the break plan's migration, `solo_lead_role` and the plan's length, and
    asserts it equals the carried schedule turn for turn and every span's lead role bar for bar."""
    import yaml
    from common.constants_taxonomy import SHELVED_PRESETS
    from composition_model.device_schedule_model import DeviceScheduleModel
    from driver_scoring import GENRES_DIR
    from nvoice_plan_read import plan_read
    genres = sorted(p.stem for p in Path(GENRES_DIR).glob("*.yaml") if p.stem not in SHELVED_PRESETS
                    and (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("form") == DeviceScheduleModel.name)
    assert genres, "no live roster genre is on the device_schedule Form"
    for genre in genres:
        for seed in _WIRING_SEEDS:
            read = plan_read(genre, seed, None)
            if read.stage_reached != DONE:
                continue
            proved = blk.device_blocks(read)
            assert proved.checked_bars == sum(proved.checked_by_cause.values()) > 0, (genre, seed)
