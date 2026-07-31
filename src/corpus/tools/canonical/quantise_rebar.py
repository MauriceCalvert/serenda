"""Segment-aware bar and beat from the source's own metre (POP section 4c).

No defaulting, ever: the old importer's `(4,4)` fallback quantised every piece as 4/4
and is the SPEC section 0 sin this corpus exists to retire. A source with no time
signature, or whose changes do not land on bar boundaries, writes bar and beat NULL for its
notes -- honest, and detectable (`metre_reliable = 0`).

beat is 1-based in the metre's DENOMINATOR units (measured convention: d(beat) /
d(Offset) equals the denominator in 98.6% of bars).

bar is 1-based and MOVEMENT-RELATIVE, anchored on `tMovement.origin_tick`. This docstring
said FILE-ABSOLUTE until 2026-08-01, and the disagreement with `canonical_quantise` was half
of #0225: the entity-model re-key (E2) made the movement the unit, so a windowed encoding's
bar 1 is its own, not the file's. What the old warning was really about survives and still
holds -- the origin is a STORED fact decided once at load, never a rebase applied by a
reader, which is what made the retired `::mvt` rebasing break every later re-read.

The anchor is the NOTATED start (the bar line at or before the movement's window), not its
first sounding note. Anchoring on the first note is only correct where the movement opens on
the beat with no rest; on an upbeat or a leading rest it rotates every bar and beat below.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class MetreSegment:
    at_whole: Fraction
    num: int
    den: int
    bars_before: int


@dataclass(frozen=True)
class MetreMap:
    segments: tuple[MetreSegment, ...]
    reason: str            # '' when usable; otherwise why bar/beat stay NULL

    @property
    def usable(self) -> bool:
        return not self.reason


def build_metre_map(*, changes: tuple[tuple[Fraction, int, int], ...]) -> MetreMap:
    """Accumulate bars over (position, num, den) changes, in file order by position."""
    if not changes:
        return MetreMap(segments=(), reason="movement carries no time signature")
    if changes[0][0] != 0:
        return MetreMap(segments=(), reason=(
            f"first time signature sits at {changes[0][0]} whole notes, not 0: "
            f"no metre is in force before it"))
    segments: list[MetreSegment] = []
    bars_before = 0
    for index, (at_whole, num, den) in enumerate(changes):
        if num <= 0 or den <= 0:
            return MetreMap(segments=(), reason=f"invalid metre {num}/{den}")
        segments.append(MetreSegment(at_whole=at_whole, num=num, den=den,
                                     bars_before=bars_before))
        if index + 1 == len(changes):
            break
        span = changes[index + 1][0] - at_whole
        bar_len = Fraction(num, den)
        if span % bar_len != 0:
            return MetreMap(segments=(), reason=(
                f"metre change at {changes[index + 1][0]} falls mid-bar "
                f"({span} whole notes of {num}/{den})"))
        bars_before += int(span / bar_len)
    return MetreMap(segments=tuple(segments), reason="")


def segment_at(*, offset: Fraction, metre: MetreMap) -> MetreSegment:
    """The metre segment in force at a position in whole notes.

    Extracted from `bar_and_beat` so the decoration pass reads the metre through the SAME
    authority that assigned `tNote.bar`/`beat` -- a second, independently written walk is
    how the two would drift apart (A007).
    """
    assert metre.usable, f"segment_at called on an unusable metre map: {metre.reason}"
    segment = metre.segments[0]
    for candidate in metre.segments:
        if candidate.at_whole > offset:
            break
        segment = candidate
    return segment


def bar_and_beat(*, offset: Fraction, metre: MetreMap) -> tuple[int, Fraction]:
    """The 1-based bar and denominator-unit beat of a position in whole notes."""
    segment = segment_at(offset=offset, metre=metre)
    bar_len = Fraction(segment.num, segment.den)
    rel = offset - segment.at_whole
    bars_in = int(rel / bar_len)
    beat = 1 + (rel - bars_in * bar_len) * segment.den
    return segment.bars_before + bars_in + 1, beat
