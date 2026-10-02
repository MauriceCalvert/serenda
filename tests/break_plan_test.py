"""The break grammar loader and the break-plan draw (prelude break plan A2/A3/A5).

The loader reads the real mined grammar and refuses a malformed one; the draw is deterministic,
never flat on the swap dialogue, keeps only realisable kinds, and snaps each crest to a block seam;
the swell block is the eligible block nearest the crest.

The migration ban (M2, ruled 2026-09-28): under a contract that admits no migration (`admits_migration`
False) the draw keeps the member and drops its migration, and every drawn event the plan does not keep
-- a kind not built, or a migration the contract forbids -- rides on `dropped` with why, which both
trace channels print (`dropped_clause`, D003). Every check is by contract and by every shipped grammar,
never by genre (M010); each names the wrong build it rejects.
"""
import dataclasses
import random
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants_planner_axes import SEED_AXIS_BREAK_SALT
from common.constants_root import MINED_DIR
from common.constants_two_voice_contract import (
    CONTRACT_FIXED_LEAPING_BASS,
    CONTRACT_SWAP_DIALOGUE,
    CONTRACTS_BUILT,
)
from common.domain_subject import GestureCell
from common.testing.dto_builders import a_brief
from composition_model.device_schedule_break import _place_migration, plan_break
from device_schedule.device_schedule_contract import admits_migration
from planner.break_grammar_vocabulary import BreakGrammar, BreakMember, MemberEvent, load_break_grammar
from planner.break_plan import (
    DROPPED_BY_CONTRACT,
    DROPPED_UNBUILT,
    NO_BREAK_PLAN,
    REALISABLE_KINDS,
    BreakPlan,
    DroppedEvent,
    PlannedEvent,
    draw_break_plan,
    dropped_clause,
    snap_to_seam,
    swell_block,
)

_MINED: Path = Path(__file__).resolve().parents[1] / "data" / "mined" / "motion_preludes" / "break_grammar.yaml"
_SEAMS: frozenset[int] = frozenset({1, 16, 20, 22, 25})
_MIGRATION: str = "migration"
# Every built contract that forbids the migration, read off the contract module (never a literal list).
_BANNING: tuple[str, ...] = tuple(sorted(c for c in CONTRACTS_BUILT if not admits_migration(contract=c)))
# The existing placement check's blocks: three abutting trades, an imitate, a modulate. A migration drawn at b16
# re-snaps to (10, 4), so `_place_migration` reaches its rebuild.
_PLACE_BLOCKS: list[tuple[int, int, str]] = [
    (1, 5, "D.trade"), (6, 4, "D.trade"), (10, 6, "D.trade"), (16, 4, "D.imitate"), (20, 2, "D.modulate")]
# Every shipped break grammar, by file (the slice names are data, never written here).
_SHIPPED: tuple[Path, ...] = tuple(sorted(MINED_DIR.glob("*/break_grammar.yaml")))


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


def check_the_swap_dialogue_keeps_a_migration_only_member_and_its_migration() -> None:
    """The swap dialogue never draws a flat set (its pool keeps the members with a realisable kind), keeps
    only realisable kinds, and KEEPS the migration (it admits one); the member's unbuilt staircase rides on
    `dropped` as not built, at its drawn crest. Rejects a global edit of REALISABLE_KINDS (the ban written as
    'migration is not realisable'): the pool would empty here and every swap-dialogue member would move."""
    g = BreakGrammar(members=(
        _member("flat"), _member("loose", ("loosening", 9, 12)),
        _member("mig", ("migration", 5, 8), ("staircase", 13, 16))))
    for seed in range(40):
        plan = draw_break_plan(grammar=g, seed=seed, contract=CONTRACT_SWAP_DIALOGUE, total_bars=24, seams=_SEAMS)
        assert plan.member == "mig" and [e.kind for e in plan.events] == [_MIGRATION]
        assert plan.events[0].run == 4 and plan.events[0].bar in _SEAMS
        assert [(d.event.kind, d.why) for d in plan.dropped] == [("staircase", DROPPED_UNBUILT)], plan.dropped
        assert plan.dropped[0].event.bar in _SEAMS and plan.dropped[0].event.run == 4
    assert REALISABLE_KINDS == frozenset({"swell", _MIGRATION, "seam"}), (
        "the swap dialogue's pool authority: the migration ban is the contract's, never a narrowed kind set")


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


def check_a_migration_is_placed_inside_a_swap_ground_with_room_for_its_run() -> None:
    """The migration's carrier is the swap ground: a crest drawn past it snaps back to the ground's
    last seam that leaves room for the run; a crest already inside stays; a piece with no swap
    ground keeps the drawn bar (unrealised). Falsifiable against the raw seam snap (bar 16, the
    imitate block, where no hand-over exists)."""
    blocks = _PLACE_BLOCKS
    drawn = BreakPlan(member="x", events=(PlannedEvent(kind="migration", bar=16, run=4),))
    placed = _place_migration(plan=drawn, blocks=blocks)
    assert placed.migration == (10, 4), "the last ground seam with room for four bars"
    inside = BreakPlan(member="x", events=(PlannedEvent(kind="migration", bar=6, run=4),))
    assert _place_migration(plan=inside, blocks=blocks).migration == (6, 4)
    none = _place_migration(plan=drawn, blocks=[(1, 4, "D.sequence.up"), (5, 4, "D.imitate")])
    assert none.migration == (16, 4)


# ---- the migration ban (M2) and the dropped events (D003) -------------------------------------------------

def _oracle_member(grammar: BreakGrammar, seed: int) -> BreakMember:
    """The member a contract with an UNFILTERED pool draws: the whole grammar, on the break stream."""
    return random.Random(seed + SEED_AXIS_BREAK_SALT).choice(grammar.members)


def _drawn(event: MemberEvent, *, total_bars: int, seams: frozenset[int]) -> PlannedEvent:
    """A member event at its drawn crest in this piece (the draw's own rescale-and-snap)."""
    return PlannedEvent(kind=event.kind, run=event.hi - event.lo + 1,
                        bar=snap_to_seam(bar=round(event.fraction * total_bars), seams=seams))


def check_a_contract_that_admits_no_migration_drops_it_and_keeps_the_member() -> None:
    """Under every built contract that admits no migration, seeds 0-199 over a fixture grammar (flat; migration
    only; swell + migration; seam; migration + loosening): the member is the unfiltered draw's own (the member
    stream never moves), no migration is kept, the kept events are the member's realisable non-migration kinds,
    and every other drawn event is on `dropped`, in the member's order, at its DRAWN crest, with why. Rejects a
    pool filtered by the kept kinds (the member moves: a migration-only member is never drawn) and a build that
    drops without recording (`dropped` empty)."""
    assert _BANNING, "no built contract forbids the migration: this check has nothing to test"
    g = BreakGrammar(members=(
        _member("flat"), _member("mig", ("migration", 5, 8)),
        _member("swellmig", ("swell", 13, 16), ("migration", 5, 8)), _member("seam", ("seam", 17, 20)),
        _member("migloose", ("migration", 5, 8), ("loosening", 9, 12))))
    seen: set[str] = set()
    for contract in _BANNING:
        for seed in range(200):
            plan = draw_break_plan(grammar=g, seed=seed, contract=contract, total_bars=24, seams=_SEAMS)
            member = _oracle_member(g, seed)
            seen.add(member.work)
            where = (contract, seed, member.work)
            assert plan.member == member.work, (where, plan.member)
            assert plan.migration is None and all(e.kind != _MIGRATION for e in plan.events), (where, plan)
            drawn = [_drawn(e, total_bars=24, seams=_SEAMS) for e in member.events]
            kept = [e for e in drawn if e.kind in REALISABLE_KINDS and e.kind != _MIGRATION]
            assert list(plan.events) == kept, (where, plan.events)
            assert list(plan.dropped) == [
                DroppedEvent(event=e, why=DROPPED_UNBUILT if e.kind not in REALISABLE_KINDS else DROPPED_BY_CONTRACT)
                for e in drawn if e not in kept], (where, plan.dropped)
    assert seen == {m.work for m in g.members}, f"seeds 0-199 drew only {sorted(seen)}: the check is not exhaustive"


def check_a_plan_emptied_by_the_contract_is_still_a_drawn_plan() -> None:
    """A migration-only member under a contract that forbids the migration keeps NO event and is still a drawn
    plan: its member named, `events == ()`, never NO_BREAK_PLAN. Rejects returning NO_BREAK_PLAN, which
    `plan_break` and the model's far-point flag read as 'no grammar' and answer with the retired far-point
    diminution."""
    g = BreakGrammar(members=(_member("mig", ("migration", 5, 8)),))
    for contract in _BANNING:
        plan = draw_break_plan(grammar=g, seed=0, contract=contract, total_bars=24, seams=_SEAMS)
        assert plan.member == "mig" and plan.events == () and plan.migration is None, plan
        assert plan is not NO_BREAK_PLAN and plan != NO_BREAK_PLAN, plan
        assert [d.event.kind for d in plan.dropped] == [_MIGRATION], plan.dropped


def check_placing_a_migration_carries_the_dropped_events() -> None:
    """`_place_migration` re-snaps the KEPT migration into its swap ground and carries the plan's dropped
    events through untouched -- on the placement check's own blocks, where a run drawn at b16 re-snaps to
    (10, 4), so the rebuild is the path exercised. Rejects the old positional rebuild
    `BreakPlan(member, events)`, which loses `dropped`."""
    loose = DroppedEvent(event=PlannedEvent(kind="loosening", bar=20, run=4), why=DROPPED_UNBUILT)
    drawn = BreakPlan(member="x", events=(PlannedEvent(kind=_MIGRATION, bar=16, run=4),), dropped=(loose,))
    placed = _place_migration(plan=drawn, blocks=_PLACE_BLOCKS)
    assert placed.migration == (10, 4), "the rebuild ran: the run re-snapped into the ground"
    assert placed.member == "x" and placed.dropped == (loose,), placed


def check_every_shipped_grammar_under_a_banning_contract_keeps_no_migration_and_the_member() -> None:
    """Every shipped `data/mined/*/break_grammar.yaml`, under every built contract that forbids the migration,
    seeds 1-90: no migration kept, every drawn migration on `dropped` as forbidden by the contract, and the
    member the unfiltered draw's own. Non-vacuous: at least one migration is dropped per grammar."""
    assert _SHIPPED and _BANNING, (_SHIPPED, _BANNING)
    seams: frozenset[int] = frozenset({1, 6, 10, 16, 20, 24})
    for path in _SHIPPED:
        g = load_break_grammar(path)
        banned = 0
        for contract in _BANNING:
            for seed in range(1, 91):
                plan = draw_break_plan(grammar=g, seed=seed, contract=contract, total_bars=30, seams=seams)
                member = _oracle_member(g, seed)
                assert plan.member == member.work and plan.migration is None, (path.parent.name, contract, seed)
                drawn_migrations = sum(e.kind == _MIGRATION for e in member.events)
                forbidden = [d for d in plan.dropped if d.why == DROPPED_BY_CONTRACT]
                assert len(forbidden) == drawn_migrations and all(d.event.kind == _MIGRATION for d in forbidden), (
                    path.parent.name, contract, seed, plan.dropped)
                banned += drawn_migrations
        assert banned, f"{path}: no seed of 1-90 drew a migration, so the ban was never exercised here"


def check_the_dropped_clause_names_every_dropped_event_with_why() -> None:
    """`dropped_clause` is "" for a plan with nothing dropped (NO_BREAK_PLAN included); otherwise "; dropped: "
    and one item per dropped event, in order, its kind, DRAWN crest and run and its why in the trace's words.
    A DroppedEvent with a why the trace cannot print is refused."""
    assert dropped_clause(plan=NO_BREAK_PLAN, contract=CONTRACT_SWAP_DIALOGUE) == ""
    kept_only = BreakPlan(member="x", events=(PlannedEvent(kind="seam", bar=9, run=4),))
    assert dropped_clause(plan=kept_only, contract=CONTRACT_SWAP_DIALOGUE) == ""
    g = BreakGrammar(members=(_member("migloose", ("migration", 5, 8), ("loosening", 9, 12)),))
    for contract in _BANNING:
        plan = draw_break_plan(grammar=g, seed=0, contract=contract, total_bars=24, seams=_SEAMS)
        clause = dropped_clause(plan=plan, contract=contract)
        head = "; dropped: "
        assert clause.startswith(head) and len(plan.dropped) == 2, (clause, plan.dropped)
        words = {DROPPED_UNBUILT: "not built", DROPPED_BY_CONTRACT: f"forbidden by the {contract} contract"}
        assert clause[len(head):].split(", ") == [
            f"{d.event.kind} drawn@b{d.event.bar} x{d.event.run} ({words[d.why]})" for d in plan.dropped], clause
    with pytest.raises(AssertionError, match="not one of"):
        DroppedEvent(event=PlannedEvent(kind="loosening", bar=9, run=4), why="bogus")


class _Decisions:
    """A local recording tracer: the decision lines `plan_break` states (the only port it calls)."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


# A semiquaver cell: it cannot diminish (no swell panel to place), so the plan's other events are the subject.
_CELL: GestureCell = GestureCell(intervals=(2, -1, 2, -1), durations=(Fraction(1, 16),) * 5)


def _l2b(*, schedule_type: str, contract: str, seed: int) -> tuple[str, BreakPlan]:
    """`plan_break`'s one L2b line and its plan, for a brief on *schedule_type*'s grammar."""
    brief = dataclasses.replace(a_brief(contract=contract, seed=seed), schedule_type=schedule_type,
                                texture="leaping_bass_2v")   # the banning contract's own preset (it lists no co-run cause)
    recorder = _Decisions()
    *_rest, plan = plan_break(blocks=list(_PLACE_BLOCKS), probe=_CELL, key_journey=[(1, "C")], home="C",
                              total_bars=24, brief=brief, tracer=recorder)
    lines = [line for line in recorder.lines if line.startswith("L2b ")]
    assert len(lines) == 1, recorder.lines
    return lines[0], plan


def check_the_l2b_line_ends_with_the_dropped_clause() -> None:
    """For every shipped grammar's slice under every built contract that forbids the migration: at the lowest
    seed whose member carries a migration, the L2b line ends with the plan's `dropped_clause`; at the lowest
    seed whose member drops nothing, the line carries no clause."""
    for path in _SHIPPED:
        g = load_break_grammar(path)
        for contract in _BANNING:
            migrating = next(s for s in range(1, 1000)
                             if any(e.kind == _MIGRATION for e in _oracle_member(g, s).events))
            line, plan = _l2b(schedule_type=path.parent.name, contract=contract, seed=migrating)
            clause = dropped_clause(plan=plan, contract=contract)
            assert clause and line.endswith(clause), (path.parent.name, migrating, line)
            plain = next(s for s in range(1, 1000) if all(
                e.kind in REALISABLE_KINDS and e.kind != _MIGRATION for e in _oracle_member(g, s).events))
            line, plan = _l2b(schedule_type=path.parent.name, contract=contract, seed=plain)
            assert plan.dropped == () and "dropped:" not in line, (path.parent.name, plain, line)
