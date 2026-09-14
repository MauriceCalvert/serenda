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

from common.domain_canon import CanonSpec, TransportMap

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


def image_pairs(*, spec: CanonSpec) -> tuple[tuple[int, int], ...]:
    """Every IMAGE voice pair of `spec`, ascending -- the pairs whose crossing is a
    construction fact rather than an accident. One definition, two users (L017): the R-4 load
    refusal walks them looking for a structural crossing on a shared body, and
    `planned_crossing_pairs` below filters them for the checker. A `free` voice -- the
    accompanied canon's composed bass -- is never here: it is harmonised against the pair, not
    derived from it, so its crossing with a strict voice is unplanned. `spec.voices` is
    index-sorted and dense (CanonSpec.__post_init__), so a voice index is its own position."""
    images: list[int] = [v.voice for v in spec.voices if v.kind == "image"]
    return tuple((a, b) for i, a in enumerate(images) for b in images[i + 1:])


def planned_crossing_pairs(*, spec: CanonSpec) -> tuple[tuple[int, int], ...]:
    """The voice pairs whose crossing this preset DECLARES planned -- L004's "intentional and
    marked" clause, R-4's `crossing_exempt: true` (#0356). Empty unless the preset says so, so
    the checker's exemption is the preset's own statement and nothing else. The declaration used
    to be read off the raw mapping at load and go no further, which licensed the shared-body
    SEATING while leaving every crossing it caused reported as unplanned."""
    return image_pairs(spec=spec) if spec.crossing_exempt else ()
