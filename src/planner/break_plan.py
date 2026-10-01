"""The per-piece BREAK PLAN: which form events this piece carries and where they crest
(docs/Tier3_Design/prelude_break_plan.md S5.1, as amended by the step-0 mine).

Bach's motion prelude is one figure whose FORM is the break of that figure: a density swell, a
carrier migration into the bass, a terminal seam where the bass doubles its onsets, a currency
staircase, a contrapuntal loosening. The mine (`break_grammar.yaml`) records each source piece's
event SET with its crest positions. The plan draws ONE member's set on its own stream -- the kinds
co-occur as Bach's do, never a pooled kind rate -- KEEPS the kinds the engine can realise today that
the piece's contract admits, and places each crest at this piece's corresponding span position,
SNAPPED to the nearest block seam so an event lands on a structural joint (the mine refuted the
far-point anchor: 5 of 14; the crest position per kind is stable across 20 and 91 pieces). Operator
decisions 2, 3 and 6: a swap-dialogue piece never draws a flat set (the flat class is refused there),
the count is the member's own (no cap), and the universal far-point diminution is retired: a drawn
SWELL places the climax panel, and (decision 6 as revised 2026-09-25, A3 REVISED) the panel never
diminishes -- Bach's swells hold the running note value.

Every other drawn event is DROPPED and kept on the plan with why (D003, `dropped_clause`): a kind not
built, or a MIGRATION under a contract that admits none (`admits_migration`: the fixed-division
praeludium, ruled 2026-09-28). Dropping never moves the member: the pool and the draw read no
contract but the swap dialogue's flat-class refusal, so the same seed draws the same member.

Deterministic in the seed (A005); the draw is the only RNG here.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from common.constants_planner_axes import SEED_AXIS_BREAK_SALT
from common.constants_two_voice_contract import CONTRACT_SWAP_DIALOGUE
from device_schedule.device_schedule_contract import admits_migration
from planner.break_grammar_vocabulary import BreakGrammar, BreakMember
from planner.climax_placement import CLIMAX_LATEST_END, CLIMAX_MAX_BARS

# The event kinds the engine places today: the swell places the climax panel and never diminishes it
# (A3 REVISED -- its density event, a second voice running a figure of its own, is not built), the
# migration a bass-led run of the trade ground (device_isa) where the contract admits one, the seam the
# peer lifted to the figure's onset cap before the close (peer_rhythm_source). Loosening is measured,
# not built (B5); the staircase is step B4. A drawn member's other kinds are dropped, and the plan keeps
# them with why, which the trace prints. It is also the swap dialogue's POOL authority (`_realisable`).
REALISABLE_KINDS: frozenset[str] = frozenset({"swell", "migration", "seam"})

# Why a drawn event is dropped (`DroppedEvent.why`), and the trace's words for each: ONE home for both
# (`dropped_clause` is the only reader of the words).
DROPPED_UNBUILT: str = "unbuilt"
DROPPED_BY_CONTRACT: str = "contract"
_DROPPED_SAYS: dict[str, str] = {
    DROPPED_UNBUILT: "not built",
    DROPPED_BY_CONTRACT: "forbidden by the {contract} contract",
}
_MIGRATION: str = "migration"


@dataclass(frozen=True)
class PlannedEvent:
    kind: str
    bar: int      # the crest, snapped to a block seam of THIS piece (1-based)
    run: int      # the event's width in bars: its source window's


@dataclass(frozen=True)
class DroppedEvent:
    """A drawn event the plan does not keep: its crest as DRAWN (a dropped run is never placed) and why."""
    event: PlannedEvent
    why: str      # DROPPED_UNBUILT or DROPPED_BY_CONTRACT

    def __post_init__(self) -> None:
        assert self.why in _DROPPED_SAYS, (
            f"DroppedEvent {self.event.kind}@b{self.event.bar}: why {self.why!r} is not one of "
            f"{sorted(_DROPPED_SAYS)} (planner.break_plan); name a drop reason the trace can print")


@dataclass(frozen=True)
class BreakPlan:
    member: str                          # the source piece the set was drawn from; "" for no plan
    events: tuple[PlannedEvent, ...]     # KEPT: what the engine places and every reader sees
    dropped: tuple[DroppedEvent, ...] = ()   # drawn and not kept, each with why: read by the trace alone

    def event(self, kind: str) -> "PlannedEvent | None":
        return next((e for e in self.events if e.kind == kind), None)

    @property
    def migration(self) -> "tuple[int, int] | None":
        """(first bar, run) of the KEPT migration, or None (a dropped one is never a run)."""
        e = self.event(_MIGRATION)
        return None if e is None else (e.bar, e.run)


NO_BREAK_PLAN: BreakPlan = BreakPlan(member="", events=())


def _realisable(member: BreakMember) -> bool:
    return any(e.kind in REALISABLE_KINDS for e in member.events)


def snap_to_seam(*, bar: int, seams: frozenset[int]) -> int:
    """The block seam nearest *bar*; a tie goes to the later one (a crest is 'at or just after')."""
    assert seams, "snap_to_seam: a piece with no block seams"
    return min(sorted(seams, reverse=True), key=lambda s: abs(s - bar))


def draw_break_plan(
    *, grammar: BreakGrammar, seed: int, contract: str, total_bars: int, seams: frozenset[int],
) -> BreakPlan:
    """Draw one member's event set and place it in this piece. A swap-dialogue piece draws among
    the members with at least one realisable event; a self-carrying contract among all members, so
    it may come out flat (decision 2). The member's events are then partitioned in its own order:
    KEPT, or DROPPED with why (`_why_dropped`); a plan whose kept set empties stays a drawn plan
    (member named, never NO_BREAK_PLAN, which would bring back the retired far-point diminution)."""
    assert total_bars > 0, f"draw_break_plan: total_bars {total_bars} is not a length"
    admits: bool = admits_migration(contract=contract)
    pool = [m for m in grammar.members if contract != CONTRACT_SWAP_DIALOGUE or _realisable(m)]
    assert pool, "draw_break_plan: no member of the break grammar carries a realisable event"
    member: BreakMember = random.Random(seed + SEED_AXIS_BREAK_SALT).choice(pool)
    judged: list[tuple[PlannedEvent, "str | None"]] = [
        (PlannedEvent(kind=e.kind, run=e.hi - e.lo + 1,
                      bar=snap_to_seam(bar=round(e.fraction * total_bars), seams=seams)),  # lawcheck: L028 the source's crest position rescaled to this piece's bars, as the spine rescales its phases
         _why_dropped(kind=e.kind, admits=admits))
        for e in member.events]
    return BreakPlan(member=member.work, events=tuple(e for e, why in judged if why is None),
                     dropped=tuple(DroppedEvent(event=e, why=why) for e, why in judged if why is not None))


def _why_dropped(*, kind: str, admits: bool) -> "str | None":
    """Why the draw does not keep a drawn *kind* (None: it keeps it). *admits*: the contract admits a migration."""
    if kind not in REALISABLE_KINDS:
        return DROPPED_UNBUILT
    return DROPPED_BY_CONTRACT if kind == _MIGRATION and not admits else None


def dropped_clause(*, plan: BreakPlan, contract: str) -> str:
    """The trace's account of the drawn events *plan* does not keep (D003), appended verbatim to the tree's
    BREAK node and to the `L2b` decision line: "" when nothing is dropped, else "; dropped: " and, per event
    in the member's order, "<kind> drawn@b<bar> x<run> (<why>)". The bar is the DRAWN crest -- a dropped run
    is never placed -- so it is not where an earlier tree placed a migration."""
    if not plan.dropped:
        return ""
    return "; dropped: " + ", ".join(
        f"{d.event.kind} drawn@b{d.event.bar} x{d.event.run} ({_DROPPED_SAYS[d.why].format(contract=contract)})"
        for d in plan.dropped)


def swell_block(
    *, blocks: list[tuple[int, int, str]], crest_bar: int, total_bars: int,
) -> "int | None":
    """The block that carries a drawn SWELL: the climax-eligible block (at most CLIMAX_MAX_BARS,
    ending by CLIMAX_LATEST_END of the span -- climax_placement's own bounds) whose start is nearest
    the swell's crest bar, a tie going to the later one. None when no block is eligible (the crest
    falls inside the ground and nothing after it qualifies)."""
    eligible = [
        (i, start) for i, (start, bars, _dev) in enumerate(blocks)
        if bars <= CLIMAX_MAX_BARS and (start + bars - 1) / total_bars <= CLIMAX_LATEST_END]  # lawcheck: L028 climax_placement's own end bound
    if not eligible:
        return None
    return min(reversed(eligible), key=lambda e: abs(e[1] - crest_bar))[0]
