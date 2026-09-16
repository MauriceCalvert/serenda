"""The break grammar loader and the break-plan draw (prelude break plan A2/A3/A5).

The loader reads the real mined grammar and refuses a malformed one; the draw is deterministic,
never flat on the swap dialogue, keeps only realisable kinds, and snaps each crest to a block seam;
the swell block is the eligible block nearest the crest.
"""
from pathlib import Path

import pytest

from common.constants_two_voice_contract import (
    CONTRACT_FIXED_LEAPING_BASS, CONTRACT_INTERLOCKED_BASS_ENGINE, CONTRACT_SWAP_DIALOGUE,
)
from planner.break_grammar_vocabulary import BreakGrammar, BreakMember, MemberEvent, load_break_grammar
from planner.break_plan import REALISABLE_KINDS, draw_break_plan, snap_to_seam, swell_block

_MINED: Path = Path(__file__).resolve().parents[1] / "data" / "mined" / "motion_preludes" / "break_grammar.yaml"
_SEAMS: frozenset[int] = frozenset({1, 16, 20, 22, 25})


def _member(work: str, *events: tuple[str, int, int], bars: int = 20, contract: str = "swap_dialogue") -> BreakMember:
    return BreakMember(work=work, bars=bars, contract=contract, events=tuple(
        MemberEvent(kind=k, lo=lo, hi=hi, fraction=((lo + hi) / 2) / bars) for k, lo, hi in events))


def check_loads_the_mined_grammar_with_flat_members_kept() -> None:
    g = load_break_grammar(_MINED)
    assert len(g.members) == 20
    assert any(not m.events for m in g.members), "the flat class is in the alphabet"
    assert any(e.kind == "seam" for m in g.members for e in m.events)
    assert all(0.0 < e.fraction <= 1.0 for m in g.members for e in m.events)


def check_loader_rejects_a_missing_file_an_unknown_kind_and_a_window_outside_the_piece(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="mine_prelude_break"):
        load_break_grammar(tmp_path / "none.yaml")
    bad_kind = tmp_path / "k.yaml"
    bad_kind.write_text('preludes:\n  "BWV 1":\n    bars: 10\n    contract: swap_dialogue\n    events: [{kind: bloom, bars: [1, 4]}]\n', encoding="utf-8")
    with pytest.raises(AssertionError, match="names no kind"):
        load_break_grammar(bad_kind)
    bad_window = tmp_path / "w.yaml"
    bad_window.write_text('preludes:\n  "BWV 1":\n    bars: 10\n    contract: swap_dialogue\n    events: [{kind: swell, bars: [9, 12]}]\n', encoding="utf-8")
    with pytest.raises(AssertionError, match="not a window"):
        load_break_grammar(bad_window)


def check_swap_dialogue_never_draws_a_flat_set_and_keeps_only_realisable_kinds() -> None:
    g = BreakGrammar(members=(
        _member("flat"), _member("loose", ("loosening", 9, 12)),
        _member("mig", ("migration", 5, 8), ("staircase", 13, 16))))
    for seed in range(40):
        plan = draw_break_plan(grammar=g, seed=seed, contract=CONTRACT_SWAP_DIALOGUE, total_bars=24, seams=_SEAMS)
        assert plan.member == "mig" and [e.kind for e in plan.events] == ["migration"]
        assert plan.events[0].run == 4 and plan.events[0].bar in _SEAMS
    assert all(k in REALISABLE_KINDS for k in ("swell", "migration", "seam"))


def check_a_self_carrying_contract_may_draw_flat_and_the_draw_is_deterministic() -> None:
    g = BreakGrammar(members=(_member("flat"), _member("swell", ("swell", 13, 16))))
    plans = {draw_break_plan(grammar=g, seed=s, contract=CONTRACT_FIXED_LEAPING_BASS, total_bars=24, seams=_SEAMS).member for s in range(40)}
    assert plans == {"flat", "swell"}
    a = draw_break_plan(grammar=g, seed=7, contract=CONTRACT_FIXED_LEAPING_BASS, total_bars=24, seams=_SEAMS)
    b = draw_break_plan(grammar=g, seed=7, contract=CONTRACT_FIXED_LEAPING_BASS, total_bars=24, seams=_SEAMS)
    assert a == b


def check_snap_goes_to_the_nearest_seam_ties_later() -> None:
    assert snap_to_seam(bar=17, seams=_SEAMS) == 16
    assert snap_to_seam(bar=18, seams=_SEAMS) == 20, "a tie goes to the later seam"
    with pytest.raises(AssertionError):
        snap_to_seam(bar=3, seams=frozenset())


def check_swell_block_is_the_eligible_block_nearest_the_crest() -> None:
    blocks = [(1, 15, "D.trade"), (16, 4, "D.imitate"), (20, 2, "D.modulate"), (22, 3, "D.sequence.down"), (25, 3, "D.sequence.up")]
    assert swell_block(blocks=blocks, crest_bar=8, total_bars=30) == 1, "the ground is too long; the next block carries it"
    assert swell_block(blocks=blocks, crest_bar=21, total_bars=30) == 2
    assert swell_block(blocks=blocks, crest_bar=27, total_bars=30) == 2, "blocks 3 and 4 end past the 0.75 closing bound (24/30, 27/30)"
    assert swell_block(blocks=[(1, 15, "D.trade")], crest_bar=8, total_bars=17) is None


def check_the_pedal_prelude_line_is_never_flat_its_body_is_the_dialogue() -> None:
    """Decision 2 reads the TEXTURE, not the contract's name: at B1b step 1 the interlocked engine's
    body is the swap dialogue, so it draws among event-carrying members only. REJECTS a pool test
    keyed on `contract != swap_dialogue`, which would hand the pedal line flat pieces."""
    g = BreakGrammar(members=(_member("flat"), _member("swell", ("swell", 13, 16))))
    plans = {draw_break_plan(grammar=g, seed=s, contract=CONTRACT_INTERLOCKED_BASS_ENGINE, total_bars=24, seams=_SEAMS).member for s in range(40)}
    assert plans == {"swell"}


def check_swell_block_never_crests_on_an_exempt_pedal_block() -> None:
    """A held pedal is not a diminution panel. REJECTS an eligibility that admits the 3-bar opening
    pedal -- here the only short block before the closing bound, so without the exemption it would
    carry the swell at bar 1."""
    blocks = [(1, 3, "D.pedal.tonic"), (4, 15, "D.trade"), (19, 4, "D.sequence.down")]
    assert swell_block(blocks=blocks, crest_bar=12, total_bars=24) == 0, "unexempt, the opener is the nearest eligible block"
    assert swell_block(blocks=blocks, crest_bar=12, total_bars=24, exempt=frozenset({0})) is None
    assert swell_block(blocks=blocks + [(23, 2, "D.pedal")], crest_bar=12, total_bars=40, exempt=frozenset({0, 3})) == 2


def check_a_migration_is_placed_inside_a_swap_ground_with_room_for_its_run() -> None:
    """The migration's carrier is the swap ground: a crest drawn past it snaps back to the ground's
    last seam that leaves room for the run; a crest already inside stays; a piece with no swap
    ground keeps the drawn bar (unrealised). Falsifiable against the raw seam snap (bar 16, the
    imitate block, where no hand-over exists)."""
    from common.testing.dto_builders import a_brief
    from composition_model.device_schedule_break import _place_migration
    from planner.break_plan import BreakPlan, PlannedEvent

    blocks = [(1, 5, "D.trade"), (6, 4, "D.trade"), (10, 6, "D.trade"), (16, 4, "D.imitate"), (20, 2, "D.modulate")]
    drawn = BreakPlan(member="x", events=(PlannedEvent(kind="migration", bar=16, run=4),))
    placed = _place_migration(plan=drawn, blocks=blocks)
    assert placed.migration == (10, 4), "the last ground seam with room for four bars"
    inside = BreakPlan(member="x", events=(PlannedEvent(kind="migration", bar=6, run=4),))
    assert _place_migration(plan=inside, blocks=blocks).migration == (6, 4)
    none = _place_migration(plan=drawn, blocks=[(1, 4, "D.sequence.up"), (5, 4, "D.imitate")])
    assert none.migration == (16, 4)
