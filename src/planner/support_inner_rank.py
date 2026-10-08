"""The RANKING of a struck support's head sets at one strike (docs/Tier3_Design/toccata.md S6e.4, S6f): the sets the
walking part reaches by STEPS from its previous head, ranked as they always were; and in the search's second pass
(toccata_implement.md S4h, a support no step-only walk can plan) a second TIER after them, the sets it reaches only
with its one consonant SKIP (`realizer.support_walk_skips`), ranked the same way. The search
(`planner.support_inner_search`) exhausts a strike's first tier before it tries the second, so Bach's walk steps by
preference and skips a third where no step continuation completes. Split out of `planner.support_inner_search` at the
M008 gate.
"""
from __future__ import annotations

from planner.support_inner import InnerRequest, head_cost, head_sets, want
from realizer.line_steps import pos_sounding
from realizer.support_walk_skips import reach
from register.skeleton import key_pos_midi


def ranked(r: InnerRequest, *, k: int, prev: tuple[int, ...] | None,
           skip: bool = False) -> tuple[list[tuple[int, ...]], ...]:
    """Strike *k*'s head sets in their tiers -- the skip's only with *skip* -- each by its own cost, then S6e's
    preferences (module docstring)."""
    walker: int = len(r.parts) - 1
    if prev is None:
        return (sorted(head_sets(r, k=k), key=lambda h: (
            head_cost(r, k=k, h=h, prev=r.before), _seam(r, h), _home(r, h), h)),)
    pm = key_pos_midi(key=r.key)
    p0: int = pos_sounding(pm=pm, slot=r.slots[k - 1], midi=prev[walker])
    aim: int = want(r, k=k - 1)
    moves: int = int(r.strikes[k - 1].duration / r.value)
    pays: dict[tuple[int, ...], int | None] = {h: 0 if moves < 2 else reach(
        pm=pm, slot=r.slots[k - 1], start=p0, target=pos_sounding(pm=pm, slot=r.slots[k], midi=h[walker]),
        moves=moves, skip=skip) for h in head_sets(r, k=k)}
    return tuple(sorted((h for h, paid in pays.items() if paid == tier), key=lambda h: (
        head_cost(r, k=k, h=h, prev=prev), sum(abs(a - b) for i, (a, b) in enumerate(zip(h, prev)) if i != walker),
        abs(abs(pos_sounding(pm=pm, slot=r.slots[k], midi=h[walker]) - p0) - aim), _home(r, h), h))
        for tier in ((0, 1) if skip else (0,)))


def _seam(r: InnerRequest, h: tuple[int, ...]) -> int:
    """How far a first head set moves from the parts' last pitches before the span (the seam), in semitones."""
    return 0 if r.before is None else sum(abs(a - b) for a, b in zip(h, r.before))


def _home(r: InnerRequest, h: tuple[int, ...]) -> int:
    """How far a head set lies from the parts' drawn homes, in semitones."""
    return sum(abs(p - c) for p, c in zip(h, r.homes))
