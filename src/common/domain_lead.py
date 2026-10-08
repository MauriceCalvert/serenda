"""The Form-axis LEAD SCHEDULE (split from `common.domain_plan` under M008; re-exported there and from
`common.domain`, so every import is unchanged)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class LeadSchedule:
    """The Form-axis lead-rotation schedule (Phase 4,
    voice_instrument_model.md S2): which voice is melodically primary at
    each *rotating* entry (the development/peroration entries -- the
    exposition states each part once in the formation's lead cycle,
    `common.imitative_parts.lead_cycle`, and is not rotated). `order` is the cycle of lead voices; `lead_for` indexes it by
    the rotating-entry index (D009: phrase_index-driven). Drawn once in the
    planner from the seed (A005) and replayed in the executor, so the
    schedule is deterministic per piece.

    The entry-grid lead view: the executor reads the lead here, and the
    render-mix lead timeline projects it onto the phrase grid (the performance
    render foregrounds whoever last took the subject)."""
    strategy: str
    order:    tuple[int, ...]   # the lead-voice cycle; never empty

    def __post_init__(self) -> None:
        assert self.order, "LeadSchedule.order must be non-empty"

    def lead_for(self, index: int) -> int:
        """The lead voice for the index-th rotating entry.

        The modulus is a cyclic index into the lead-voice rotation -- an identity
        (like degree % 7), not a bar-clock deriving a quantity in the wrong unit.
        """
        return self.order[index % len(self.order)]  # lawcheck: L028 cyclic index into the voice rotation, not cross-unit arithmetic
