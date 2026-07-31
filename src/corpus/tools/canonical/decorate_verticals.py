"""Vertical intervals and voice-leading motion between STREAMS (`tVertical`, `tMotion`).

Ported from `analysis/decoration/{verticals,motion}`, joined here because both are
pair-wise sweeps over the same frames and both used the same `stream_top` helper (now in
`decorate_frames`, which retires the old private cross-import).

VERTICAL -- at each sounding frame, every distinct pair of sounding streams gives one
interval: the higher-pitched is `actuator_hi`, plus semitones, interval class, consonance.

MOTION -- between successive frames, each pair's motion is parallel / contrary / oblique /
similar. Tracked by actuator IDENTITY rather than by hi/lo, so a crossing does not
masquerade as contrary motion. `into_perfect` records that the motion ARRIVED at a perfect
consonance: a descriptive fact (points of repose and cadential arrival are made of them),
not a verdict.

THE PAIR IS TWO COLUMNS, NOT A LABEL. `stream_pair` used to be the string `f"{sa}-{sb}"`,
which only held two identities because a TEXT column could. With the actuator a foreign
key that denormalisation has nothing to recommend it: `actuator_a`/`actuator_b` are each
FK-able, and `CHECK (actuator_a < actuator_b)` states outright the canonical ordering the
label used to encode implicitly through `combinations(sorted(...), 2)`.

NO FAULT FLAGS HERE (operator ruling 2026-07-30). This module used to emit
`parallel_perfect` and `hidden`. Both are judgements about whether writing is CORRECT,
and grading Bach is a category error: if he wrote consecutive perfects he knew what he
was doing. Counterpoint faults belong to the music we generate, and they are already
checked there -- `src/checker/piece_checker_parallels.py` -- so carrying them here was
also a duplicate (A007). See finding #0215: measured over the built corpus the flags fired
406,166 times, ~99% of them on literal orchestral DOUBLING (continuo on the bass, oboes on
the violins), which is orchestration rather than error.

A caveat the stream read unit forces: where one stream carries two lines, its top pitch
alone represents it, so motion between the inner lines of one stream is invisible here.
That is the accepted cost of reading streams (the separator was measured and refused).
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from corpus.tools.canonical.decorate_frames import frames, stream_top
from corpus.tools.canonical.decorate_music import consonance, interval_class
from corpus.tools.canonical.decorate_rows import DecoRow

_PERFECT_IC = frozenset({0, 7})     # unison/octave (0) and fifth (7), mod 12


@dataclass(frozen=True)
class Vertical:
    offset:         float
    actuator_hi:    int
    actuator_lo:    int
    semitones:      int
    interval_class: int
    consonance:     str


@dataclass(frozen=True)
class Motion:
    offset:       float
    actuator_a:   int      # always < actuator_b -- the pair's canonical ordering
    actuator_b:   int
    motion:       str
    into_perfect: int      # arrived at a perfect consonance -- a fact, not a verdict


def verticals(notes: list[DecoRow]) -> list[Vertical]:
    """All distinct actuator-pair verticals at every sounding frame."""
    out: list[Vertical] = []
    for t, sounding in frames(notes):
        top = stream_top(sounding)
        for sa, sb in combinations(sorted(top), 2):
            hi, lo = (sa, sb) if top[sa] >= top[sb] else (sb, sa)
            semis = top[hi] - top[lo]
            out.append(Vertical(offset=round(t, 6), actuator_hi=hi, actuator_lo=lo,
                                semitones=semis, interval_class=interval_class(semis),
                                consonance=consonance(semis)))
    return out


def motion(notes: list[DecoRow]) -> list[Motion]:
    """Motion events for every actuator pair across successive frames.

    `sorted` over actuator ids orders numerically where it used to order
    lexicographically over `'<track>:<channel>'` labels. The emitted ROWS are unaffected
    -- hi/lo is decided by pitch above, and a Motion's pair is unordered -- but the
    a < b guarantee the CHECK constraint states comes from this sort, so it stays.
    """
    seq = [(t, stream_top(s)) for t, s in frames(notes)]
    streams = sorted({s for _, top in seq for s in top})
    out: list[Motion] = []
    for sa, sb in combinations(streams, 2):
        pts = [(t, top[sa], top[sb]) for t, top in seq if sa in top and sb in top]
        for (_, a1, b1), (t2, a2, b2) in zip(pts, pts[1:]):
            kind = _classify(_sign(a2 - a1), _sign(b2 - b1))
            if kind == "static":
                continue
            out.append(Motion(offset=round(t2, 6), actuator_a=sa, actuator_b=sb,
                              motion=kind,
                              into_perfect=int(abs(a2 - b2) % 12 in _PERFECT_IC)))
    return out


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _classify(da: int, db: int) -> str:
    if da == 0 and db == 0:
        return "static"
    if da == 0 or db == 0:
        return "oblique"
    if da == db:
        return "similar"
    return "contrary"
