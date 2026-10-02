"""The BREAK PLAN's types (prelude_break_plan.md S5.1; stage A3b, `output/nvoice_parts/a3b/design.md` S2.1): the drawn
form events, kept or dropped, and the swell's OUTCOME -- whether a drawn swell sounds its density event (a second voice
running a figure of its own, the CO-RUN) and why not where it does not.

Moved here from `planner.break_plan` (which drafts the plan and re-exports these) so `common.domain_form.FormalPlan`
can carry the plan to the trace (`FormalPlan.break_plan`). The swell places a panel (`planner.swell_corun.place_swell`);
the comma's precedence then decides whether the panel runs (`planner.swell_corun.realise_swell`). The outcome rides
`BreakPlan.swell` to the owner schedule, the texture plan and the trace, which prints one clause per outcome
(`planner.swell_corun.swell_clause`, D003).
"""
from __future__ import annotations

from dataclasses import dataclass

# Why a drawn event is dropped (`DroppedEvent.why`); the trace's words for each are `planner.break_plan`'s.
DROPPED_UNBUILT: str = "unbuilt"
DROPPED_BY_CONTRACT: str = "contract"
DROPPED_WHYS: frozenset[str] = frozenset({DROPPED_UNBUILT, DROPPED_BY_CONTRACT})
_MIGRATION: str = "migration"
_SWELL: str = "swell"

# Why a swell is or is not realised (`SwellOutcome.why`).
SWELL_WHY_REALISED: str = "realised"
SWELL_WHY_MEMBER: str = "member_not_corun"       # the member's swell is a figure fill or an ornament (S9 Q1)
SWELL_WHY_PRESET: str = "preset_no_cause"        # the texture preset lists no co-run cause (legacy placement, S9 Q2)
SWELL_WHY_GRAMMAR: str = "no_grammar"            # the slice ships no co-run grammar (legacy placement)
SWELL_WHY_CARRIER: str = "no_carrier"            # no climax-eligible block whose second voice sounds
SWELL_WHY_SHORT: str = "short_panel"             # the widened panel is shorter than Bach's shortest co-run
SWELL_WHY_PACE: str = "pace_unfit"               # the panel cannot hold the member's bar classes in order (N1)
SWELL_WHY_BREATH: str = "breath"                 # a comma at the panel's last bar keeps its breath (N2)
SWELL_WHYS: frozenset[str] = frozenset({
    SWELL_WHY_REALISED, SWELL_WHY_MEMBER, SWELL_WHY_PRESET, SWELL_WHY_GRAMMAR, SWELL_WHY_CARRIER, SWELL_WHY_SHORT,
    SWELL_WHY_PACE, SWELL_WHY_BREATH})


@dataclass(frozen=True)
class SwellOutcome:
    realised: bool
    panel: tuple[int, int] | None    # (first bar, bars), post-widen; None when no panel is placed
    member: str                      # "BWV 863"
    why: str                         # one of SWELL_WHYS

    def __post_init__(self) -> None:
        tag: str = f"swell outcome ({self.member}, {self.why})"
        assert self.why in SWELL_WHYS, f"{tag}: why is not one of {sorted(SWELL_WHYS)}"
        assert self.realised == (self.why == SWELL_WHY_REALISED), (
            f"{tag}: realised is {self.realised}; a swell is realised exactly when its why is {SWELL_WHY_REALISED!r}")
        assert self.panel is not None or not self.realised, f"{tag}: a realised swell runs over a placed panel"
        assert self.panel is None or (self.panel[0] >= 1 and self.panel[1] >= 1), (
            f"{tag}: the panel {self.panel} is no (1-based first bar, bars)")
        assert self.why not in (SWELL_WHY_SHORT, SWELL_WHY_PACE, SWELL_WHY_BREATH) or self.panel is not None, (
            f"{tag}: a short or breathing panel is a placed panel, kept inert")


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
        assert self.why in DROPPED_WHYS, (
            f"DroppedEvent {self.event.kind}@b{self.event.bar}: why {self.why!r} is not one of "
            f"{sorted(DROPPED_WHYS)} (common.domain_break_plan); name a drop reason the trace can print")


@dataclass(frozen=True)
class BreakPlan:
    member: str                          # the source piece the set was drawn from; "" for no plan
    events: tuple[PlannedEvent, ...]     # KEPT: what the engine places and every reader sees
    dropped: tuple[DroppedEvent, ...] = ()   # drawn and not kept, each with why: read by the trace alone
    swell: SwellOutcome | None = None    # the kept swell's outcome (A3b); None where no swell is kept

    def __post_init__(self) -> None:
        assert (self.swell is None) or (self.event(_SWELL) is not None), (
            f"break plan from {self.member!r}: a swell outcome with no kept swell event")

    def event(self, kind: str) -> "PlannedEvent | None":
        return next((e for e in self.events if e.kind == kind), None)

    @property
    def migration(self) -> "tuple[int, int] | None":
        """(first bar, run) of the KEPT migration, or None (a dropped one is never a run)."""
        e = self.event(_MIGRATION)
        return None if e is None else (e.bar, e.run)

    @property
    def corun(self) -> "tuple[int, int] | None":
        """(first bar, bars) of the REALISED co-run panel, or None (an unrealised swell runs nothing)."""
        return self.swell.panel if self.swell is not None and self.swell.realised else None


NO_BREAK_PLAN: BreakPlan = BreakPlan(member="", events=())
