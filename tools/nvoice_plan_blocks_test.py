"""tools/nvoice_plan_blocks: the block re-derivation's self-checks and HEAD's swap roles.

No compose: blocks and figuration spans are hand-built (dto_builders). Falsifiers first (E007) -- the three
self-checks each REFUSE the fixture that breaks them: a role list that disagrees with the plan (c), a span
that crosses a block seam (b), and a block union that differs from the figuration body (a). The re-derivation
on real plans is proved by the census run itself, where every device_schedule plan passes these asserts.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_blocks as blk  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_plan  # noqa: E402
from composition_model import get_model  # noqa: E402

S, B = "soprano", "bass"
BLOCKS = [(1, 4, "D.trade"), (5, 2, "D.pedal")]


def _spans(*runs: tuple[int, int, str]) -> list:
    return [a_figuration_spec(start_bar=s, bars=n, lead_role=role) for s, n, role in runs]


GOOD_SPANS = _spans((1, 2, S), (3, 1, B), (4, 1, S), (5, 2, S))
GOOD_PLANNED = {1: S, 2: S, 3: B, 4: S}


def _read(model_name: str, stage: str = DONE) -> PlanRead:
    return PlanRead(genre="fixture", seed=1, home_key=None, stage_reached=stage, refusal=None, brief=a_brief(),
                    scoring=None, model=get_model(model_name), pair=None, plan=a_plan(), trace=())


def check_consistent_blocks_pass_and_count_the_swap_bars() -> None:
    assert blk.verify_blocks(blocks=BLOCKS, figurations=GOOD_SPANS, planned=GOOD_PLANNED) == 4


def check_a_role_list_that_disagrees_with_the_plan_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"\(c\).*3: \('soprano', 'bass'\)"):
        blk.verify_blocks(blocks=BLOCKS, figurations=GOOD_SPANS, planned={**GOOD_PLANNED, 3: S})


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


def check_a_plan_that_is_not_device_schedule_or_not_finished_is_refused() -> None:
    with pytest.raises(AssertionError, match="not a device_schedule one"):
        blk.device_blocks(_read("imitative"))
    with pytest.raises(AssertionError, match="has no finished plan"):
        blk.device_blocks(_read("device_schedule", stage="plan"))
