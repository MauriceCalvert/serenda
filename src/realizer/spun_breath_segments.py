"""FILL 2's part of a phrase breath, as SEGMENTS of the principal's time from P (stage BR, the BR design's S5.1).

A window a phrase breath touches (`SpunWindow.breath`, fill 1's `BreathTouch` copied off the runner's window) hands its
principal one plan of the breath, read per tier, per side and per CALLING family -- the family of the span the window
lies in, never the landing span's (critique 2 build m6: two Q1 breaths' approaches lie in the span before the
landing's). Before P every family keeps its own rhythm. From P (`segments`):

- a full or thinning comma, the principal BELOW the runner: it HOLDS the dominant root into the landing (the thinning
  comma's arrival), then lands on the tonic root there;
- a full comma, the principal ABOVE the (holding) runner: it CARRIES the approach rhythm into the landing, never on
  the dominant root, its last note the leading tone, then lands on the tonic by step; at a thinning comma it carries
  into the arrival the same way, resolves to the tonic there and carries the continuation rhythm toward its own
  landing on the third a felt beat later, by step;
- plain, the runner landing at P (the residual): the principal carries the approach rhythm and lands;
- plain, a HELD family (the held support, the suspension: `PRINCIPAL_BY_FAMILY`'s role H) lands on its OWN last strike
  in W at or before the landing and holds it to the release (`BREATH_SEGMENT_STRIKE_LAND`), stepping into it as the
  upper part (`step_in`: built to the step its assert checks, the BR design's S7.2);
- plain, a moving upper family (the peer; never the shadow): its own onsets, the last before the landing a step from
  it -- or, where that step note would fall on a felt beat and last a whole felt beat, the approach rhythm instead
  (`carries`, critique 2 music MAJOR 1: ONE approach rhythm per breath);
- plain otherwise (a lower family, the shadow): its own onsets, then the landing.

The segment kinds are the role table's vocabulary (`realizer.spun_breath`, its one reader besides the filters); they,
the role kinds and the carry's last-onset kinds live in `common.constants_breath` (L002: several modules read them).
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate, cycle, takewhile

from common.constants_breath import (
    BREATH_CARRIER_PRINCIPAL,
    BREATH_LAST_LEADING_TONE,
    BREATH_LAST_STEP,
    BREATH_ROLE_CARRY,
    BREATH_ROLE_HOLD,
    BREATH_ROLE_LAND,
    BREATH_SEGMENT_BASE,
    BREATH_SEGMENT_BASE_STEP,
    BREATH_SEGMENT_STRIKE_LAND,
    BREATH_TIER_PLAIN,
)
from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from common.constants_texture import PRINCIPAL_BY_FAMILY, SEAT_ROLE_HELD
from common.domain_breath import BreathTouch, PhraseBreath


@dataclass(frozen=True)
class Segment:
    """One stretch of the principal's breath, [start, end): its kind, and the filters its onsets read -- what its last
    onset must be (`last`), whether it never sounds the held root (`avoid_root`), whether its first onset is the
    tonic (`opens_on_tonic`: the thinning comma's resolution at the arrival) and whether the part steps into its
    landing (`step_in`)."""
    start: Fraction
    end: Fraction
    kind: str
    last: str | None = None
    avoid_root: bool = False
    opens_on_tonic: bool = False
    step_in: bool = False


def segments(*, touch: BreathTouch, runner_above: bool, family: str) -> tuple[Segment, ...]:
    """The principal's segments from P under *touch* (module docstring); *runner_above*: the principal is the LOWER
    part; *family*: the calling family's name."""
    b: PhraseBreath = touch.breath
    if b.tier != BREATH_TIER_PLAIN:
        return _held_below(b) if runner_above else _carried_above(b)
    moving_upper: bool = not runner_above and family != FIGURE_FAMILY_PARALLEL
    land = Segment(start=b.landing, end=b.release, kind=BREATH_ROLE_LAND, step_in=moving_upper)
    if touch.carrier == BREATH_CARRIER_PRINCIPAL:
        return (Segment(start=b.approach, end=b.landing, kind=BREATH_ROLE_CARRY,
                        last=None if runner_above else BREATH_LAST_STEP),
                Segment(start=b.landing, end=b.release, kind=BREATH_ROLE_LAND, step_in=not runner_above))
    if PRINCIPAL_BY_FAMILY[family][0] == SEAT_ROLE_HELD:
        return (Segment(start=b.window_start, end=b.release, kind=BREATH_SEGMENT_STRIKE_LAND, step_in=not runner_above),)
    if not moving_upper:
        return Segment(start=b.approach, end=b.landing, kind=BREATH_SEGMENT_BASE), land
    return Segment(start=b.approach, end=b.landing, kind=BREATH_SEGMENT_BASE_STEP, last=BREATH_LAST_STEP), land


def _held_below(b: PhraseBreath) -> tuple[Segment, ...]:
    """A comma's lower principal: the dominant root held from P into the landing (the arrival), the tonic root there."""
    into: Fraction = b.landing if b.arrival is None else b.arrival
    return (Segment(start=b.approach, end=into, kind=BREATH_ROLE_HOLD),
            Segment(start=into, end=b.release, kind=BREATH_ROLE_LAND))


def _carried_above(b: PhraseBreath) -> tuple[Segment, ...]:
    """A comma's upper principal: the approach carried into the leading tone (2 -> 7 -> 1), the tonic by step; at a
    thinning comma the resolution at the arrival, then the continuation toward its own landing, by step."""
    land = Segment(start=b.landing, end=b.release, kind=BREATH_ROLE_LAND, step_in=True)
    if b.arrival is None:
        return (Segment(start=b.approach, end=b.landing, kind=BREATH_ROLE_CARRY, last=BREATH_LAST_LEADING_TONE,
                        avoid_root=True), land)
    return (Segment(start=b.approach, end=b.arrival, kind=BREATH_ROLE_CARRY, last=BREATH_LAST_LEADING_TONE,
                    avoid_root=True),
            Segment(start=b.arrival, end=b.landing, kind=BREATH_ROLE_CARRY, last=BREATH_LAST_STEP,
                    avoid_root=True,
                    opens_on_tonic=True), land)


def onsets_from(*, start: Fraction, end: Fraction, rhythm: Sequence[Fraction]) -> list[Fraction]:
    """*rhythm*'s IOIs tiled from *start*, every onset before *end*: a carried stretch's onsets."""
    assert rhythm and min(rhythm) > 0, f"a carried rhythm {tuple(rhythm)} must be positive IOIs"
    return list(takewhile(lambda at: at < end, accumulate(cycle(rhythm), initial=start)))


def on_felt_beat(*, onset: Fraction, felt: Fraction, bar_start: Fraction) -> bool:
    """Whether *onset* falls on a felt beat of the bar starting at *bar_start* (two times, one unit)."""
    return (onset - bar_start) % felt == 0


def carries(*, own: Sequence[Fraction], end: Fraction, felt: Fraction, bar_start: Fraction) -> bool:
    """The carry switch (critique 2 music MAJOR 1): a moving upper principal whose step into its landing -- its last
    own onset before *end* -- would fall on a felt beat and last a whole felt beat carries the approach rhythm over P
    instead (a note of a felt beat is a held note, not motion arriving)."""
    return bool(own) and end - own[-1] >= felt and on_felt_beat(onset=own[-1], felt=felt, bar_start=bar_start)
