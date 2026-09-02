# Degree convention: 1-based. Duration convention: whole-note units.

"""The transport-map algebra (`docs/Tier3_Design/canon_engine.md` section 3.2, spec
section 3).

A `TransportMap` is an affine map on (time, diatonic staff position); this module is its
algebra. Stage 0 shipped the crossing-class predicate (design section 6); Stage 1 adds
`image_time`, `image_position` and `compose`. `twisted` (spiral wrap copies) is deferred
to Stage 6: a spiral image carries a real SEMITONE shift per turn, which `TransportMap`
(diatonic `level` only) cannot yet express -- adding it is a Stage-6 domain extension,
built where spiral is (design section 3.3). Pure, deterministic.
"""

from fractions import Fraction

from common.domain_canon import TransportMap

_DEGREES_PER_OCTAVE = 7


def image_time(
    *, m: TransportMap, onset: Fraction, duration: Fraction, span: Fraction,
) -> tuple[Fraction, Fraction]:
    """The (onset, duration) of a generator note under `m`: delayed, time-scaled, and --
    when `reverse` -- retrograded within the generator's `span`."""
    source = span - onset - duration if m.reverse else onset
    return (m.delay + m.scale * source, m.scale * duration)


def image_position(*, m: TransportMap, pos: int) -> int:
    """The diatonic staff position of a generator note at `pos` under `m`: shifted by
    `level`, or (when `inversion`) mirrored about the axis degree's position first."""
    return m.level + (2 * (m.axis - 1) - pos if m.inversion else pos)


def _pos_affine(m: TransportMap) -> tuple[int, int]:
    """The position action of `m` as `p -> a*p + b` (a = -1 iff inversion)."""
    a = -1 if m.inversion else 1
    b = m.level + (2 * (m.axis - 1) if m.inversion else 0)
    return a, b


def compose(*, outer: TransportMap, inner: TransportMap) -> TransportMap:
    """`outer` applied after `inner`, exact on the affine parts (time delay/scale and the
    position line); `reverse` and `inversion` compose by parity, `mode` is real iff either
    is (design section 3.2). The reverse time term is span-dependent and applied by
    `image_time`, so only the flag composes here."""
    a_outer, b_outer = _pos_affine(outer)
    a_inner, b_inner = _pos_affine(inner)
    a = a_outer * a_inner
    b = a_outer * b_inner + b_outer
    return TransportMap(
        delay=outer.delay + outer.scale * inner.delay, scale=outer.scale * inner.scale,
        reverse=outer.reverse != inner.reverse, level=b, inversion=(a < 0), axis=1,
        mode=("real" if "real" in (outer.mode, inner.mode) else "tonal"),
    )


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
