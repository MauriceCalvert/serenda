# Degree convention: 1-based. Duration convention: whole-note units.

"""The transport-map algebra (`docs/Tier3_Design/canon_engine.md` section 3.2).

A `TransportMap` is an affine map on (time, diatonic staff position); this module is
its algebra. Stage 0 ships only the CROSSING-CLASS predicate the loader's refusal
needs (design section 6); Stage 1 extends this same module with `image_time`,
`image_position`, `compose` and `twisted` (spec section 3). Pure, deterministic.
"""

from common.domain_canon import TransportMap

_DEGREES_PER_OCTAVE = 7


def crossing_class(*, m: TransportMap) -> str:
    """The crossing class of one image relative to its generator's identity register
    (design section 6): `seatable` when a seat keeps image and leader apart -- a direct
    map at an octave or wider -- else `structural` (the image's register sweeps through
    the leader's: unison/second .. sixth, any inversion, reverse or time-scaling)."""
    seatable = (
        not m.inversion and not m.reverse and m.scale == 1
        and abs(m.level) >= _DEGREES_PER_OCTAVE
    )
    return "seatable" if seatable else "structural"


def pair_crossing_class(*, a: TransportMap, b: TransportMap) -> str:
    """The crossing class of two images of ONE generator, relative to each other. Two
    direct same-speed images an octave or more apart in level are `seatable`; anything
    that makes their registers sweep through each other -- different time-scale,
    a reverse, opposite inversion sense, or a level gap under an octave -- is
    `structural`. `crossing_class` is this against an identity leader."""
    seatable = (
        a.scale == b.scale and not a.reverse and not b.reverse
        and a.inversion == b.inversion
        and abs(a.level - b.level) >= _DEGREES_PER_OCTAVE
    )
    return "seatable" if seatable else "structural"
