"""The per-piece BREAK PLAN: which form events this piece carries and where they crest
(docs/Tier3_Design/prelude_break_plan.md S5.1, as amended by the step-0 mine).

Bach's motion prelude is one figure whose FORM is the break of that figure: a density swell, a
carrier migration into the bass, a terminal seam where the bass doubles its onsets, a currency
staircase, a contrapuntal loosening. The mine (`break_grammar.yaml`) records each source piece's
event SET with its crest positions. The plan draws ONE member's set on its own stream -- the kinds
co-occur as Bach's do, never a pooled kind rate -- keeps the kinds the engine can realise today, and
places each crest at this piece's corresponding span position, SNAPPED to the nearest block seam so
an event lands on a structural joint (the mine refuted the far-point anchor: 5 of 14; the crest
position per kind is stable across 20 and 91 pieces). Operator decisions 2, 3 and 6: a swap-dialogue
piece never draws a flat set (the flat class is refused there), the count is the member's own (no
cap), and the diminution wave fires only as a drawn SWELL.

Deterministic in the seed (A005); the draw is the only RNG here.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from common.constants_planner_axes import SEED_AXIS_BREAK_SALT
from common.constants_two_voice_contract import SELF_CARRYING_CONTRACTS
from planner.break_grammar_vocabulary import BreakGrammar, BreakMember
from planner.climax_placement import CLIMAX_LATEST_END, CLIMAX_MAX_BARS

# The event kinds the engine realises today: the swell is the climax diminution (device_schedule_
# climax), the migration a bass-led run of the trade ground (device_isa), the seam the peer lifted to
# the figure's onset cap before the close (peer_rhythm_source). Loosening is measured, not built (B5);
# the staircase is step B4. A drawn member's other kinds are dropped and the trace says so.
REALISABLE_KINDS: frozenset[str] = frozenset({"swell", "migration", "seam"})


@dataclass(frozen=True)
class PlannedEvent:
    kind: str
    bar: int      # the crest, snapped to a block seam of THIS piece (1-based)
    run: int      # the event's width in bars: its source window's


@dataclass(frozen=True)
class BreakPlan:
    member: str                          # the source piece the set was drawn from; "" for no plan
    events: tuple[PlannedEvent, ...]

    def event(self, kind: str) -> "PlannedEvent | None":
        return next((e for e in self.events if e.kind == kind), None)

    @property
    def migration(self) -> "tuple[int, int] | None":
        """(first bar, run) of the migration, or None."""
        e = self.event("migration")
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
    """Draw one member's event set and place it in this piece. A piece whose texture does not carry
    itself (the swap dialogue, and the pedal-prelude line whose body is that dialogue) draws among
    the members with at least one realisable event; a self-carrying contract among all members, so
    it may come out flat (decision 2, `SELF_CARRYING_CONTRACTS`)."""
    assert total_bars > 0, f"draw_break_plan: total_bars {total_bars} is not a length"
    pool = [m for m in grammar.members if contract in SELF_CARRYING_CONTRACTS or _realisable(m)]
    assert pool, "draw_break_plan: no member of the break grammar carries a realisable event"
    member: BreakMember = random.Random(seed + SEED_AXIS_BREAK_SALT).choice(pool)
    events = tuple(
        PlannedEvent(kind=e.kind, run=e.hi - e.lo + 1,
                     bar=snap_to_seam(bar=round(e.fraction * total_bars), seams=seams))  # lawcheck: L028 the source's crest position rescaled to this piece's bars, as the spine rescales its phases
        for e in member.events if e.kind in REALISABLE_KINDS)
    return BreakPlan(member=member.work, events=events)


def swell_block(
    *, blocks: list[tuple[int, int, str]], crest_bar: int, total_bars: int,
    exempt: frozenset[int] = frozenset(),
) -> "int | None":
    """The block that carries a drawn SWELL: the climax-eligible block (at most CLIMAX_MAX_BARS,
    ending by CLIMAX_LATEST_END of the span -- climax_placement's own bounds) whose start is nearest
    the swell's crest bar, a tie going to the later one. None when no block is eligible (the crest
    falls inside the ground and nothing after it qualifies). *exempt* names block indices that are
    never eligible -- the pedals, whose held foundation is not a diminution panel
    (composition_model.device_schedule_pedal)."""
    eligible = [
        (i, start) for i, (start, bars, _dev) in enumerate(blocks)
        if i not in exempt
        and bars <= CLIMAX_MAX_BARS and (start + bars - 1) / total_bars <= CLIMAX_LATEST_END]  # lawcheck: L028 climax_placement's own end bound
    if not eligible:
        return None
    return min(reversed(eligible), key=lambda e: abs(e[1] - crest_bar))[0]
