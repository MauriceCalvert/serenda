# Degree convention: 1-based. Duration convention: whole-note units.

"""The per-solve MINT CACHE for cell images (canon_breathing P3).

A cell's minted pitches depend on the LINE, the contour offset its transport seats it at, the voice
it sounds in, and the local key each of its notes falls in -- none of which is the NODE. Only the
onsets are the node's, and they are the same notes shifted by the generator's current length. So the
same cell at the same offset is re-minted at every node that offers it, and the depth-first search
offers most cells at most nodes.

Keyed on the local KEYS rather than on the generator onset, so the cache survives across nodes: a
`key_plan: single` canon resolves one key for every note and hits on every repeat, while a journey
canon keys per station and stays exact rather than fast. The cache lives on the solve context, so it
is per-solve -- nothing leaks between two solves of different material (L017: one mint, one reader).

**The key is the LINE, not its name.** A link-padded candidate is named for the cell it pads and
the diatonic step its link takes (`canon_span_domain.linked`), but its link note LASTS the room
left in the span -- so `S[0:4]~+1` is a different line at a half-bar span from at a whole-bar one,
under one name. Keying on the name served one of them the other's durations, which composed a
DIFFERENT canon (measured on `canon_contrary` C/1000: the leader diverges from bar 10). A WeaveLine
is frozen and hashable, so the identity that decides the mint is the identity that keys it."""

from dataclasses import replace
from fractions import Fraction

from weave.weave_line import WeaveLine
from weave.weave_note import Placed

CacheKey = tuple[int, WeaveLine, tuple[int, int], tuple[str, ...]]


def local_keys(*, cell, key_at, gen_base: Fraction) -> tuple[str, ...]:
    """The local key minting each of `cell`'s notes at this generator position."""
    out: list[str] = []
    local: Fraction = Fraction(0)
    for duration in cell.durations:
        out.append(key_at(gen_base + local))
        local += duration
    return tuple(out)


def cached(
    *, store: dict, voice: int, cell: WeaveLine, offsets: tuple[int, int], keys: tuple[str, ...],
    mint, shift: Fraction, body_end: Fraction,
) -> list[Placed]:
    """`mint()`'s notes for this (voice, line, offsets, keys), minted once and re-onset per node.

    `mint` is called only on a miss and must produce the notes at generator base 0; `shift` is the
    generator's current length, which is the only thing that differs between two nodes offering the
    same line at the same offset."""
    entry: CacheKey = (voice, cell, offsets, keys)
    if entry not in store:
        store[entry] = tuple(mint())
    return [replace(p, onset=onset, duration=min(p.duration, body_end - onset))
            for p in store[entry] if (onset := p.onset + shift) < body_end]
