"""The ROLES of a sectional piece's parts (docs/Tier3_Design/toccata.md S6e.4 item 1): the LEAD (the formation's first
part: the sweep's upper hand, the Adagio's runner), the FOUNDATION (the bass: the sweep's lower hand, the support's
bass) and the INNER parts between them in the formation's body order, top first. Read from the formation, never from a
pitch range: a part either hand may play rides the keyboard's whole compass, so a range cannot tell it from the lead.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import Scoring
from playability.playability_hand_reach import ReachBody, reach_bodies


@dataclass(frozen=True)
class SectionParts:
    lead: int
    inner: tuple[int, ...]          # top first; empty on a two-part piece
    foundation: int

    @property
    def outer(self) -> tuple[int, int]:
        """The two hand-bound parts the sweep runs in: the lead and the foundation."""
        return self.lead, self.foundation


def section_parts(*, scoring: Scoring) -> SectionParts:
    """The lead, the inner parts and the foundation of *scoring*'s formation (module docstring)."""
    formation = scoring.formation
    assert formation is not None, (
        "the sectional Form reads its parts' roles from the formation; score the piece from its formation binding "
        "(driver_scoring.scoring_from_formation)")
    lead, foundation = formation.first_in_order(), formation.foundation()
    order: list[int] = [formation.index(name) for body in formation.bodies for name in body.order]
    inner: tuple[int, ...] = tuple(p for p in order if p not in (lead, foundation))
    assert lead != foundation and set(order) == set(scoring.assignments), (
        f"formation {formation.name!r}: parts {order} with lead {lead} and foundation {foundation} must be the "
        f"scoring's {sorted(scoring.assignments)}, the lead and the foundation distinct")
    return SectionParts(lead=lead, inner=inner, foundation=foundation)


def support_body(*, scoring: Scoring, parts: tuple[int, ...]) -> ReachBody:
    """The one hand-spanned body that plays every one of *parts* (keyboard_4_hands: the keyboard, span 12)."""
    bodies = [b for b in reach_bodies(scoring) if set(parts) <= set(b.voices)]
    assert len(bodies) == 1, (
        f"the parts {parts} must be played by one body stating a hand_span, got {[b.name for b in bodies]}: bind "
        f"a keyboard formation that states one (keyboard_4_hands)")
    return bodies[0]
