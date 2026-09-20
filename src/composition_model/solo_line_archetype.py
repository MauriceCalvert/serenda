"""Draw a FORM ARCHETYPE and realise it (R10 S9; the shapes are `data/grammars/<slice>/archetypes.yaml`).

    realise(rng=..., archetype=...) -> ArchetypeLayout

Operator ruling 2026-09-20: the genre has two coherent forms and a piece draws one. This is the
realiser, and what it does NOT do is most of the point -- there is no length to draw, no band to
satisfy, no feasibility intersection and no rejection. The length is the sum of the phases.

THE ORDER OBEYS THREE RULES AND IS OTHERWISE FREE, which is the difference between a grammar and a
template. S3.3 refused a phase-type template and still does: BWV 1009 puts a home spin at phase 5
between a travelling spin at 4 and sequences at 6 and 8, so nothing here fixes a sequence of kinds.
What is fixed is (1) the opening and the close are positional, (2) every travelling spin precedes
every home spin -- the key itinerary seen at the phase level -- and (3) the first interior phase is
the archetype's own device. Everything else is a uniform arrangement.

The two lists are merged by a random interleave that PRESERVES each list's internal order, which is
how rule (2) survives the shuffle without being re-imposed afterwards: the spins go in already
ordered and nothing can move one past another.
"""
from __future__ import annotations

import random

from common.domain_archetype import (CLOSE, HOME_SPIN, OPENING, SEQUENCE, TRAVEL_SPIN, Archetype,
                                     ArchetypeLayout, ArchetypePhase)


def _draw(rng: random.Random, pool: tuple[tuple[int, int], ...], count: int) -> list[int]:
    """`count` values drawn from a `(value, count)` pool, in proportion to what the family wrote."""
    values = [value for value, _weight in pool]
    weights = [weight for _value, weight in pool]
    return rng.choices(values, weights=weights, k=count)


def _kinds(rng: random.Random, archetype: Archetype, slots: int) -> list[str]:
    """The interior kinds, ordered under the grammar: the archetype's device first, travel before home.

    The device is taken OUT of the pool and put at the head, never swapped into place afterwards. A
    swap exchanges two positions, and exchanging a travelling spin into a later slot can carry it
    past a home spin -- which breaks the one ordering rule the interleave exists to preserve. The
    aggregate's own invariant caught that; this is the construction that cannot commit it."""
    fillers = archetype.fillers()
    pool = [SEQUENCE] * archetype.sequences + rng.choices(
        [kind for kind, _w in fillers], weights=[w for _k, w in fillers],
        k=slots - archetype.sequences)
    head = [archetype.device] if archetype.device in pool else []
    for kind in head:
        pool.remove(kind)
    spins = ([TRAVEL_SPIN] * pool.count(TRAVEL_SPIN)) + ([HOME_SPIN] * pool.count(HOME_SPIN))
    free = [kind for kind in pool if kind not in (TRAVEL_SPIN, HOME_SPIN)]
    rng.shuffle(free)
    return head + _interleave(rng, spins, free)


def _interleave(rng: random.Random, ordered: list[str], free: list[str]) -> list[str]:
    """Merge two lists into one, each keeping its own internal order and the choice uniform."""
    positions = set(rng.sample(range(len(ordered) + len(free)), len(ordered)))
    ordered_it, free_it = iter(ordered), iter(free)
    return [next(ordered_it) if index in positions else next(free_it)
            for index in range(len(ordered) + len(free))]


def realise(*, rng: random.Random, archetype: Archetype) -> ArchetypeLayout:
    """One piece's form: the phases in order with their bars, and a length that is their sum."""
    count = rng.randint(*archetype.phase_count)
    kinds = [OPENING] + _kinds(rng, archetype, count - 2) + [CLOSE]
    bars = (_draw(rng, archetype.opening_lengths, 1)
            + _draw(rng, archetype.interior_lengths, count - 2)
            + _draw(rng, archetype.close_lengths, 1))
    phases: list[ArchetypePhase] = []
    at = 1
    for kind, length in zip(kinds, bars, strict=True):
        phases.append(ArchetypePhase(kind=kind, first_bar=at, last_bar=at + length - 1))
        at += length
    return ArchetypeLayout(archetype=archetype.name, phases=tuple(phases))
