"""Arrival-jitter and re-clamp for a proportional key journey.

Extracted from ``key_planner.allocate_key_bars`` (M008 size split).
v1.3 item 1, OD-1 tier 1: every arrival after the first shifts by a draw
in ``[-ARRIVAL_JITTER_MAX, +ARRIVAL_JITTER_MAX]``, then the journey is
re-clamped to stay strictly ascending with at least ``MIN_KEY_AREA_BARS``
per area -- the proportions become a centre, not a stamp.

The three bounds below are the caller's, defaulted to the historical behaviour. The imitative
development passes its own (fingerprints W1): a key arrival must be ESTABLISHED by a subject
statement and preceded by an episode bar, and the tonic return must still hold the return
statement, its link, the peroration and the dominant preparation. Those are arithmetic on real
spans -- the subject's length, the shortest renderable episode, the reserved preparation -- never
a fraction of a total, and they are imposed HERE, at the draw, so nothing downstream has to move
an arrival afterwards (D008: no post-hoc repair; the key-arrival SNAP that used to do exactly that
is deleted with this change).

A bound can also be PER AREA (`area_extra_bars`, the O3 fix, 2026-09-23): bars one named key area
must hold beyond `min_area_bars`, keyed by the journey index of the arrival that opens it. The
imitative far point's area owes the pile the exhibition ledger stacks there, which the uniform
bound never paid for; a body at the uniform floor clamped that area to the uniform minimum and the
development draw refused every walk.
"""

from collections.abc import Mapping
from types import MappingProxyType
from typing import TypedDict

from rng import RngSource

MIN_KEY_AREA_BARS: int = 3
ARRIVAL_JITTER_MAX: int = 2
NO_AREA_EXTRAS: Mapping[int, int] = MappingProxyType({})


class JourneyBounds(TypedDict, total=False):
    """The bounds a composition_model puts on its journey's arrival draw
    (`CompositionModel.journey_bounds`), by the keywords the clamp takes them. The one dict is
    splatted into `allocate_key_bars` (which hands it to `jittered_journey`) and into
    `minimum_total_bars`, so the clamp and the floor it solves read the same bounds. Every key
    absent keeps its default."""
    min_area_bars: int
    last_area_min_bars: int
    first_arrival_min_bar: int
    area_extra_bars: Mapping[int, int]


def _assert_area_extras(*, area_extra_bars: Mapping[int, int], arrivals: int) -> None:
    """Each extra names a real area -- 1..*arrivals*, the arrival that opens it -- and is not
    negative. Area 0 is the opening tonic's, bounded by `first_arrival_min_bar` instead."""
    assert all(1 <= area <= arrivals and bars >= 0 for area, bars in area_extra_bars.items()), (
        f"per-area extra bars {dict(area_extra_bars)} must each name a key area 1..{arrivals} (the "
        f"journey index of the arrival that opens it; the opening area is bounded by "
        f"first_arrival_min_bar) and reserve a non-negative count -- fix the model's "
        f"journey_bounds")


def minimum_total_bars(
    *,
    arrivals: int,
    min_area_bars: int = MIN_KEY_AREA_BARS,
    last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1,
    area_extra_bars: Mapping[int, int] = NO_AREA_EXTRAS,
) -> int:
    """The shortest body `jittered_journey` can clamp *arrivals* arrivals into.

    The clamp below bounds arrival `idx` between `first_arrival_min_bar` and
    `total_bars - last_area_min_bars - min_area_bars * remaining - extras + 1`, where `extras` is
    what `area_extra_bars` reserves for area `idx` and every area after it; a body admits the
    journey exactly when that window is non-empty at the FIRST arrival, and the later ones follow
    because each is clamped against its predecessor. So this is one inequality solved for
    `total_bars` -- the same four bounds, read the other way round, which is why it takes the
    caller's bounds by the same keywords and cannot drift from them.

    `arrivals` is counted AFTER the duplicate merge (`key_planner.arrival_count`): the opening
    tonic is not an arrival, and an octave-answer exposition that repeats it does not add one."""
    assert arrivals >= 0, f"a journey cannot have {arrivals} arrivals"
    _assert_area_extras(area_extra_bars=area_extra_bars, arrivals=arrivals)
    if arrivals == 0:
        return first_arrival_min_bar - 1 + last_area_min_bars
    return (
        first_arrival_min_bar - 1
        + min_area_bars * (arrivals - 1)
        + last_area_min_bars
        + sum(area_extra_bars.values()))


def jittered_journey(
    *,
    journey: list[tuple[int, str]],
    total_bars: int,
    jitter_rng: RngSource,
    min_area_bars: int = MIN_KEY_AREA_BARS,
    last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1,
    area_extra_bars: Mapping[int, int] = NO_AREA_EXTRAS,
) -> list[tuple[int, str]]:
    """Return *journey* with every arrival after the first jittered and re-clamped.

    The first journey entry is fixed. Each later arrival is drawn within ``ARRIVAL_JITTER_MAX``,
    then clamped so the journey stays strictly ascending, keeps *min_area_bars* per area -- plus
    what *area_extra_bars* reserves for a named one -- starts no earlier than
    *first_arrival_min_bar*, and leaves *last_area_min_bars* after the last arrival. The extras
    move only the clamp, never the draw: one `randint` per arrival either way, so a journey whose
    areas already hold them comes out bar-for-bar the same."""
    assert min_area_bars >= 1 and last_area_min_bars >= 1, (
        f"key-area bounds must be at least a bar, got min {min_area_bars} / "
        f"last {last_area_min_bars}")
    _assert_area_extras(area_extra_bars=area_extra_bars, arrivals=len(journey) - 1)
    jittered: list[tuple[int, str]] = [journey[0]]
    for b, k in journey[1:]:
        jittered.append((
            b + jitter_rng.randint(-ARRIVAL_JITTER_MAX, ARRIVAL_JITTER_MAX),
            k,
        ))
    clamped: list[tuple[int, str]] = [jittered[0]]
    for idx, (b, k) in enumerate(jittered[1:], start=1):
        remaining: int = len(jittered) - 1 - idx
        # This arrival closes area idx - 1 and opens area idx: the one before must hold its own
        # extra, and this one must leave room for its own and every later area's.
        lo: int = max(
            clamped[-1][0] + min_area_bars + area_extra_bars.get(idx - 1, 0),
            first_arrival_min_bar)
        extras: int = sum(bars for area, bars in area_extra_bars.items() if area >= idx)
        hi: int = total_bars - last_area_min_bars - min_area_bars * remaining - extras + 1
        assert lo <= hi, (
            f"key area {idx} ({k}) has no legal arrival bar in a {total_bars}-bar body: it must "
            f"begin at or after bar {lo} and leave {last_area_min_bars} bars after the last "
            f"arrival plus {min_area_bars} for each of the {remaining} area(s) still to come and "
            f"{extras} more that named areas reserve. The journey {[k for _b, k in journey]} does "
            f"not fit -- lengthen the body (the caller floors it by `minimum_total_bars` over these "
            f"same bounds) or shorten the key path"
        )
        clamped.append((max(lo, min(b, hi)), k))
    return clamped
