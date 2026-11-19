"""A PRESENCE REST: one part's planned silence below span level (docs/Tier3_Design/nvoice_parts.md S4.7).

The plan states it; the producer leaves its window silent; it never changes a span's seat (so it never meets the
T-principal invariant) and is never density thinning (#0107). Its causes are a closed set of their own:
`entry` -- the `entry` hand-off mark's beat of silence before an incoming lead (S4.3; drawn on the trio sonata from
Bach's shares, ruling (B) 2026-10-02, `planner.handoff_mark_draw`).
`interruption` -- a part cuts short its figure while the accompaniment carries on.
Not a `PhraseBreath` (`common.domain_breath`): that is a joint two-part gesture, this is one part's silence.
"""
from dataclasses import dataclass
from fractions import Fraction

PRESENCE_CAUSE_ENTRY: str = "entry"
PRESENCE_CAUSE_INTERRUPTION: str = "interruption"
PRESENCE_CAUSE_THINNING: str = "thinning"
PRESENCE_REST_CAUSES: frozenset[str] = frozenset({PRESENCE_CAUSE_ENTRY, PRESENCE_CAUSE_INTERRUPTION, PRESENCE_CAUSE_THINNING})


@dataclass(frozen=True)
class PresenceRest:
    """Part *part* silent over [start, end), whole-note units from the piece's start, for *cause*."""
    part: int
    start: Fraction
    end: Fraction
    cause: str

    def __post_init__(self) -> None:
        assert self.part >= 0 and Fraction(0) <= self.start < self.end and self.cause in PRESENCE_REST_CAUSES, (
            f"presence rest {self}: a part index, a non-empty window from the piece's start on, and a cause in "
            f"{sorted(PRESENCE_REST_CAUSES)}")
