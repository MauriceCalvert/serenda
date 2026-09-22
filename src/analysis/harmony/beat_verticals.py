"""What the two voices sound ON THE BEAT, and how often that is a perfect octave.

W4's ceiling. The checker's parallel rule (D013) is NOTE-TO-NOTE: it judges two consecutive
common-offset verticals, exempts contrary motion, and a single passing note between two
octaves breaks the pair. So an octave on one beat followed by an octave on the next is
invisible to it at every seat. W4 added the rule that sees it -- the checker's `beat_octaves`
warning (`checker.piece_checker_beat_octaves`) -- and this is the measurement it answers to:
how often BACH does that, per piece.

The unit is the METRE'S BEAT, not the note: the quarter in 4/4 and 3/4, the eighth in 3/8,
the dotted quarter in 9/8 and 12/8 (`theory.metre_beats`, through `analysis.form.beat_grid`).
A beat where either voice is silent is OPEN and is counted apart -- it is neither an octave
nor a not-octave, and folding it into the denominator would make a resting piece look
consonant.

A consecutive pair is two SUCCESSIVE non-open beats both sounding interval class 0, split by
what the voices did between them, because the four cases are four different faults: `held`
(neither voice moved -- one sonority, not two), `oblique` (one moved), `similar` (both moved
the same way -- the classic forbidden octaves at one beat's remove) and `contrary` (the case
D013 exempts by design, and the one the duetto's bar 32 is made of). The motion rule and its
four names live in the checker module (`motion_name`, `MOTIONS`) and are read from there, so the
census and the kind it calibrates cannot drift (L017); the three moving cases are the kind's
faults.

PER PIECE, NEVER POOLED. A ceiling read off a mean would be a number no piece has; the
artefact carries each work's own shares and the p10/p50/p90 envelope over them.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.form.beat_grid import polyphony_at, sounding_at
from checker.piece_checker_beat_octaves import MOTIONS, motion_name
from common.constants_piece import PIECE_OCTAVE_CLASS, PIECE_OCTAVE_SEMITONES

# The perfect fifth, counted beside the octave (PIECE_OCTAVE_CLASS, the interval class W4's metric
# arm is about) so the octave share can be read against a second perfect interval rather than
# against nothing.
_FIFTH_CLASS: int = 7


@dataclass(frozen=True)
class BeatVertical:
    """What the two voices sound at one beat. `None` where a voice is silent."""
    t: Fraction
    hi: "int | None"
    lo: "int | None"
    polyphonic: bool          # either voice sounded more than one note here

    @property
    def open(self) -> bool:
        return self.hi is None or self.lo is None

    @property
    def interval_class(self) -> "int | None":
        return None if self.open else (self.hi - self.lo) % PIECE_OCTAVE_SEMITONES


@dataclass(frozen=True)
class BeatCensus:
    """One movement's beat census. Counts only -- the shares are the report's arithmetic."""
    beats: int
    open_beats: int
    polyphonic_beats: int
    octave_beats: int
    fifth_beats: int
    downbeats: int
    downbeat_octaves: int
    consecutive_pairs: int
    consecutive_octaves: dict[str, int]


def verticals(*, upper: list[tuple[Fraction, Fraction, int]],
              lower: list[tuple[Fraction, Fraction, int]],
              grid: tuple[Fraction, ...]) -> tuple[BeatVertical, ...]:
    """The two voices sampled on the beat grid."""
    assert grid and grid[0] == 0, (
        f"the beat grid must start at the movement's own bar 1 downbeat, got {grid[:1]}")
    return tuple(BeatVertical(
        t=t, hi=sounding_at(rows=upper, t=t), lo=sounding_at(rows=lower, t=t),
        polyphonic=polyphony_at(rows=upper, t=t) > 1 or polyphony_at(rows=lower, t=t) > 1)
        for t in grid)


def _motion(before: BeatVertical, after: BeatVertical) -> str:
    """How the two voices got from one octave to the next -- the checker's rule, read from its one
    home so the ceiling and the `beat_octaves` kind it calibrates cannot drift (L017)."""
    return motion_name(a1=before.hi, b1=before.lo, a2=after.hi, b2=after.lo)


def census(*, verts: tuple[BeatVertical, ...],
           downbeats: frozenset[Fraction]) -> BeatCensus:
    """The counts. A consecutive pair needs BOTH beats sounding, so it is counted over the
    pairs that could have been octaves, never over every grid step."""
    assert verts, "a census needs at least one beat"
    sounding = [v for v in verts if not v.open]
    pairs = [(a, b) for a, b in zip(verts, verts[1:]) if not a.open and not b.open]
    motions: dict[str, int] = {name: 0 for name in MOTIONS}
    for before, after in pairs:
        if before.interval_class == PIECE_OCTAVE_CLASS and after.interval_class == PIECE_OCTAVE_CLASS:
            motions[_motion(before, after)] += 1
    return BeatCensus(
        beats=len(verts),
        open_beats=len(verts) - len(sounding),
        polyphonic_beats=sum(1 for v in verts if v.polyphonic),
        octave_beats=sum(1 for v in sounding if v.interval_class == PIECE_OCTAVE_CLASS),
        fifth_beats=sum(1 for v in sounding if v.interval_class == _FIFTH_CLASS),
        downbeats=sum(1 for v in sounding if v.t in downbeats),
        downbeat_octaves=sum(1 for v in sounding
                             if v.t in downbeats and v.interval_class == PIECE_OCTAVE_CLASS),
        consecutive_pairs=len(pairs),
        consecutive_octaves=motions)


def shares(census_row: BeatCensus) -> dict[str, "float | None"]:
    """The three shares W4 reads, `None` where the denominator is zero -- never divided,
    never defaulted to 0.0 (a piece with no sounding beat has no octave share)."""
    sounding: int = census_row.beats - census_row.open_beats
    moving: int = sum(census_row.consecutive_octaves[name] for name in MOTIONS
                      if name != "held")
    return {
        "octave_share": census_row.octave_beats / sounding if sounding else None,
        "downbeat_octave_share": (census_row.downbeat_octaves / census_row.downbeats
                                  if census_row.downbeats else None),
        "consecutive_octave_share": (moving / census_row.consecutive_pairs
                                     if census_row.consecutive_pairs else None),
    }
