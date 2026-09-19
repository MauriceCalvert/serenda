"""The seats a piece has already sounded, so no two entries are the same bar twice.

An entry's seat is deterministic in `(bar, key, treatment, lead)` and that is correct (A005/D010):
a statement is not re-seated by a die. But `entry_planner_build._search_anchor_grid` searches
delay x lead-drop x CS-anchor and returns the FIRST candidate that renders perfectly, so two
entries alike in everything but their bar resolve to the same seat -- same subject pitches, same
counter-line pitches, same octaves -- and the two bars are note-for-note identical. Blind Bob on
invention C/1000, 2026-09-19: bars 17-18 recur from bars 3-4 and 28-29 from 9-10; "of nine subject
entries only five are distinct musical events". Fingerprints W1 raised the collision rate, because
the ground's trade cells sit where the ground sits, which is mostly the home key.

The fix is the grid's own freedom, spent ONCE: among candidates the realisation gate scores
EQUALLY, one whose seat this piece has not sounded is preferred -- W2's exhibition law
(each combination once, in order) applied to the seat. It never trades quality for novelty: a
seat already taken still wins over a faultier fresh one, and a piece with no clean alternative
repeats its seat rather than degrade (L021). It is a GENERATOR, not a guard (D010): the repeat is
never rendered and then detected, it is never chosen.

The identity is what makes two bars identical: the same key, lead, treatment and delay over the
same pair sound the same degrees, so the per-note octaves complete it.
"""
from __future__ import annotations

from common.domain import EntrySpec

SeatKey = tuple[str, int, str, str, tuple[tuple[int, tuple[int, ...]], ...]]


def seat_key(*, spec: EntrySpec) -> SeatKey:
    """The seat identity of one entry: everything that fixes its rendered pitches."""
    return (
        spec.local_key,
        spec.lead_voice,
        spec.treatment,
        str(spec.delay),
        tuple(sorted((v, tuple(octs)) for v, octs in spec.octaves.items())),
    )


def seats_taken(*, entries: list[EntrySpec]) -> frozenset[SeatKey]:
    """Every seat the piece has sounded so far -- the exposition included, since a development
    entry that repeats the ANSWER's bars is the same paste (Bob's bars 17-18 = bars 3-4)."""
    return frozenset(seat_key(spec=spec) for spec in entries)
