"""tools/nvoice_plan_blocks: the block re-derivation's self-checks and the swap roles, against production's.

No compose: blocks, figuration spans and owner schedules are hand-built (dto_builders, `of_bars`). Falsifiers
first (E007) -- the three self-checks each REFUSE the fixture that breaks them: a role list that disagrees with
the plan (c), on a swap bar and on a bar of another cause; a re-derived schedule that is not the plan's turn for
turn, one that owns other bars than the blocks, and a plan that carries none (c); a span that crosses a block
seam (b); and a block union that differs from the figuration body (a). The trade view (`planned_roles`) is
pinned to production's `plan_owner_schedule` on the swap bars. The re-derivation on real plans is proved by the
census run itself, where every device_schedule plan passes these asserts.

THE CLOCK is threaded, never read (S2 build plan S2.1, tests H4): `head_clock` is derived from its homes
(`two_voice_clock`, the swap recipe's `swap_halves_at`), a block rolled under another ratio hands over where
that ratio says, and the two calls that PROVE a HEAD plan (`planned_roles`, `device_blocks`) refuse a clock whose
halving disagrees with the recipe's, or any other field off HEAD's; a vocabulary with two halvings has no one clock.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_blocks as blk  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.constants_texture import OWNER_CAUSE_PEDAL, OWNER_CAUSE_SOLO, OWNER_CAUSE_SPIN  # noqa: E402
from common.constants_texture import OWNER_CAUSE_SWAP_TURN  # noqa: E402
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE  # noqa: E402
from common.domain_owner_schedule import OwnerSchedule, of_bars  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan  # noqa: E402
from composition_model import get_model  # noqa: E402
from composition_model.device_schedule_geometry import recipes  # noqa: E402
from planner.device_schedule_owner import plan_owner_schedule  # noqa: E402
from planner.owner_clock import OwnerParts, two_voice_clock  # noqa: E402

S, B = "soprano", "bass"   # the census's role LABELS (`owner_roles`, `block_roles`, a span's lead in them)
PS, PB = 0, 1              # the schedule's owner PARTS on the default two-part binding (K2), a span's lead (K3)
_PART_OF: dict[str, int] = {S: PS, B: PB}
N2_PARTS = OwnerParts(rotation=(PS, PB), pedal=PS, develop=PS, spin=PS, migration=PB)
BLOCKS = [(1, 4, "D.trade"), (5, 2, "D.pedal")]
HEAD = blk.head_clock(devices=recipes().devices)


def _spans(*runs: tuple[int, int, str]) -> list:
    """Spans of (start, bars, the census word for the lead part)."""
    return [a_figuration_spec(start_bar=s, bars=n, lead_part=_PART_OF[role]) for s, n, role in runs]


GOOD_SPANS = _spans((1, 2, S), (3, 1, B), (4, 1, S), (5, 2, S))
GOOD_PLANNED = {1: S, 2: S, 3: B, 4: S}
T, P = OWNER_CAUSE_SWAP_TURN, OWNER_CAUSE_PEDAL
GOOD_SCHEDULE = of_bars(first_bar=1, owners=[PS, PS, PB, PS, PS, PS], causes=[T, T, T, T, P, P])
# An OwnerTurn's repr since K2 closes on its two defaulted fields, empty on every census turn.
_TURN_TAIL: str = r", co_owner=None, mark=frozenset\(\)\)"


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
    derived = of_bars(first_bar=1, owners=[PS, PS, PB, PS, PB, PB],
                      causes=[T, T, T, T, OWNER_CAUSE_SOLO, OWNER_CAUSE_SOLO])
    with pytest.raises(AssertionError, match=r"\(c\).*\{5: \('bass', 'soprano'\), 6: \('bass', 'soprano'\)\}"):
        blk.verify_blocks(blocks=solo, figurations=GOOD_SPANS, planned=blk.owner_roles(derived))


def check_a_schedule_that_is_not_the_plans_turn_for_turn_is_refused() -> None:
    """The same owner on every bar for a different REASON is still a different schedule."""
    spun = of_bars(first_bar=1, owners=[PS, PS, PB, PS, PS, PS],
                   causes=[T, T, T, T, OWNER_CAUSE_SPIN, OWNER_CAUSE_SPIN])
    with pytest.raises(AssertionError, match=r"\(c\): turn index -> .*\(3, OwnerTurn\(start=5, .*cause='spin'"
                                             + _TURN_TAIL + r", OwnerTurn\(start=5, .*cause='pedal'"
                                             + _TURN_TAIL + r"\)"):
        blk.verify_schedule(derived=spun, carried=GOOD_SCHEDULE, blocks=BLOCKS)
    short = of_bars(first_bar=1, owners=[PS, PS, PB, PS, PS], causes=[T, T, T, T, P])
    with pytest.raises(AssertionError, match=r"\(c\): turn index -> .*\(3, OwnerTurn\(start=5, bars=1"):
        blk.verify_schedule(derived=short, carried=GOOD_SCHEDULE, blocks=BLOCKS)


def check_a_carried_schedule_with_an_extra_trailing_turn_is_refused() -> None:
    """The turn-for-turn comparison must see a turn the derived schedule does not have at all."""
    extra = of_bars(first_bar=1, owners=[PS, PS, PB, PS, PS, PS, PB],
                    causes=[T, T, T, T, P, P, T])
    with pytest.raises(AssertionError, match=r"\(c\): turn index -> .*\(4, None, OwnerTurn\(start=7"):
        blk.verify_schedule(derived=GOOD_SCHEDULE, carried=extra, blocks=BLOCKS)


def check_a_schedule_that_owns_other_bars_than_the_blocks_is_refused() -> None:
    short = of_bars(first_bar=1, owners=[PS, PS, PB, PS, PS], causes=[T, T, T, T, P])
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
    assert blk.block_roles(start=5, bars=4, swap=None, halve_from=None, migration=None, clock=HEAD) == [S] * 4


def check_the_migration_flips_its_run_and_nothing_else() -> None:
    before = blk.block_roles(start=1, bars=8, swap=2, halve_from=None, migration=None, clock=HEAD)
    after = blk.block_roles(start=1, bars=8, swap=2, halve_from=None, migration=(4, 2), clock=HEAD)
    assert after == [B if bar in (4, 5) else role for bar, role in enumerate(before, start=1)]
    assert blk.block_roles(start=1, bars=8, swap=2, halve_from=None, migration=(20, 3), clock=HEAD) == before
    assert before[:2] == [S, S] and B in before, "a swap block hands the figure over"


def check_an_empty_block_is_refused() -> None:
    with pytest.raises(AssertionError, match="is empty"):
        blk.block_roles(start=3, bars=0, swap=2, halve_from=None, migration=None, clock=HEAD)


def check_only_swap_blocks_are_planned() -> None:
    swap = blk.planned_roles(blocks=[(1, 6, "D.trade"), (7, 3, "D.pedal")], contract=CONTRACT_SWAP_DIALOGUE,
                             total_bars=12, migration=None, clock=HEAD)
    assert sorted(swap) == list(range(1, 7)) and B in swap.values()
    fixed = blk.planned_roles(blocks=[(1, 6, "D.trade"), (7, 3, "D.pedal")], contract=CONTRACT_FIXED_LEAPING_BASS,
                              total_bars=12, migration=(2, 2), clock=HEAD)
    assert fixed == {1: S, 2: B, 3: B, 4: S, 5: S, 6: S}, (
        "the census arithmetic applies a run it is handed (production refuses one under this contract)")


@pytest.mark.parametrize("contract", [CONTRACT_SWAP_DIALOGUE, CONTRACT_FIXED_LEAPING_BASS])
@pytest.mark.parametrize("migration", [None, (5, 4), (11, 4)])
def check_the_trade_view_is_productions_schedule_on_the_swap_bars(contract: str,
                                                                  migration: tuple[int, int] | None) -> None:
    """The sweep's arithmetic at HEAD's own period IS production's: two abutting trades (each restarting), the
    press bar inside the second (round(16 * .65) = 10, in b7-12), a migration inside, across a seam and clipped.
    Production REFUSES a run under a contract that admits none (M2, ruled 2026-09-28); the census view does not
    (it is arithmetic over what it is handed), so that cell of the grid expects the refusal."""
    blocks = [(1, 6, "D.trade"), (7, 6, "D.trade"), (13, 3, "D.pedal")]
    if migration is not None and contract == CONTRACT_FIXED_LEAPING_BASS:
        with pytest.raises(AssertionError, match="admits no migration"):
            plan_owner_schedule(blocks=blocks, devices=recipes().devices, contract=contract, total_bars=16,
                                migration=migration, solo_part=PS, parts=N2_PARTS, seed=1)
        return
    schedule: OwnerSchedule = plan_owner_schedule(blocks=blocks, devices=recipes().devices, contract=contract,
                                                  total_bars=16, migration=migration, solo_part=PS, parts=N2_PARTS,
                                                  seed=1)
    trade = {bar: owner for bar, owner in blk.owner_roles(schedule).items() if bar <= 12}
    assert blk.planned_roles(blocks=blocks, contract=contract, total_bars=16, migration=migration,
                             clock=HEAD) == trade


# --- the ONE clock, threaded -------------------------------------------------------------------------------

def check_head_clock_is_two_voice_clock_and_the_swap_recipes_halving() -> None:
    """Derived from its homes, never a literal (L017): the ratio and key of `two_voice_clock`, the halving of every
    recipe that trades."""
    devices = recipes().devices
    base = two_voice_clock(devices=devices)
    halvings = {r.swap_halves_at for r in devices.values() if r.swap_period_bars is not None}
    assert (HEAD.ratio, HEAD.coprime, {HEAD.halves_at}) == (base.ratio, base.coprime, halvings)


def check_a_block_rolls_at_the_clocks_ratio_not_a_global_one() -> None:
    """A period-3 soprano turn: HEAD's ratio (2.27) ranks a one-bar bass turn (role period 4), the N=3 law's 1.60 a
    two-bar one (role period 5, both coprime to the key), so the roles move with the clock handed and nothing else."""
    lower = dataclasses.replace(HEAD, ratio=1.6)
    assert blk.block_roles(start=1, bars=8, swap=3, halve_from=None, migration=None, clock=HEAD) == [
        S, S, S, B, S, S, S, B]
    assert blk.block_roles(start=1, bars=8, swap=3, halve_from=None, migration=None, clock=lower) == [
        S, S, S, B, B, S, S, S]


@pytest.mark.parametrize("field, value", [("halves_at", None), ("halves_at", 0.5), ("ratio", 1.6), ("coprime", 5)])
def check_an_n2_call_refuses_a_clock_off_heads(field: str, value: object) -> None:
    """MUST-REJECT (S2.1): the calls that prove a HEAD plan take HEAD's clock. A halving off the swap recipe's is two
    homes for one value; another ratio or key is another law. Both proving calls refuse, naming the field."""
    other = dataclasses.replace(HEAD, **{field: value})
    with pytest.raises(AssertionError, match=rf"planned_roles: an N=2 call proves a HEAD plan.*'{field}'"):
        blk.planned_roles(blocks=BLOCKS, contract=CONTRACT_SWAP_DIALOGUE, total_bars=6, migration=None, clock=other)
    with pytest.raises(AssertionError, match=rf"device_blocks \(fixture seed 1\): an N=2 call.*'{field}'"):
        blk.device_blocks(_read("device_schedule"), clock=other)


def check_a_vocabulary_with_two_halvings_has_no_head_clock() -> None:
    """MUST-REJECT: a second swap recipe halving elsewhere would be two clocks; the same halving restated is one."""
    devices = dict(recipes().devices)
    (trade,) = [name for name, r in devices.items() if r.swap_period_bars is not None]
    devices["D.second_trade"] = dataclasses.replace(devices[trade], name="D.second_trade", swap_halves_at=0.5)
    with pytest.raises(AssertionError, match=r"head_clock: the swap recipes halve at \[0.5, 0.65\]"):
        blk.head_clock(devices=devices)
    devices["D.second_trade"] = dataclasses.replace(devices[trade], name="D.second_trade")
    assert blk.head_clock(devices=devices) == HEAD


def check_a_plan_that_is_not_device_schedule_or_not_finished_is_refused() -> None:
    with pytest.raises(AssertionError, match="not a device_schedule one"):
        blk.device_blocks(_read("imitative"), clock=HEAD)
    with pytest.raises(AssertionError, match="has no finished plan"):
        blk.device_blocks(_read("device_schedule", stage="plan"), clock=HEAD)


# --- the WIRING on real plans ---------------------------------------------------------------------------------

# Seeds 7 and 19: on the roster's device-schedule genres they carry, between them, every owner cause the
# device walk produces -- swap turns, a migration run, a D.solo block, develop rosalias, plain spins and a
# pedal (measured 2026-09-23). The check does not require that coverage; it is why these seeds were chosen.
_WIRING_SEEDS: tuple[int, ...] = (7, 19)


def check_device_blocks_proves_real_plans_every_bar_and_every_cause() -> None:
    """`build_spans` makes ONE `plan_owner_schedule` call that both the spans and the carried schedule
    read, so only an INDEPENDENT re-derivation can catch wrong arguments in it (pre-break blocks, no
    migration, a literal solo register, a wrong piece length). `device_blocks` re-derives from
    plan_break's own output, the break plan's migration, `solo_lead_part` and the preset's `owner_parts` on the
    scored formation, and the plan's length, and
    asserts it equals the carried schedule turn for turn and every span's lead part bar for bar."""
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
            proved = blk.device_blocks(read, clock=HEAD)
            assert proved.checked_bars == sum(proved.checked_by_cause.values()) > 0, (genre, seed)
