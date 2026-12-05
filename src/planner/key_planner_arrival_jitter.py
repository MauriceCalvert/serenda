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

And a bound can name NO area (`any_area_extra_bars`, toccata_implement.md S4g.2, 2026-10-08): bars
SOME area must hold beyond its own bound, wherever the draw puts them. The imitative development
walks a sequence panel in every draw of the inventions grammar, and a sequence needs, in one key
area, its departing statement and its shortest mined run past that area's opening ground; a journey
whose jitter spread the development evenly left no area that big, and the fugue planner refused a
quarter of all seeds (S4g.1). So the draw is CONDITIONED: where no area holds the bound, the jitter
is drawn again on the same stream, up to `WALK_ATTEMPTS_MAX`, then refused naming the areas. The
first draw is the unconditioned arithmetic, so a journey that already holds it is bar-for-bar the
same.
"""

import logging
from collections.abc import Mapping
from types import MappingProxyType
from typing import TypedDict

from common.constants import WALK_ATTEMPTS_MAX
from rng import RngSource

MIN_KEY_AREA_BARS: int = 3
ARRIVAL_JITTER_MAX: int = 2
NO_AREA_EXTRAS: Mapping[int, int] = MappingProxyType({})

_logger: logging.Logger = logging.getLogger(__name__)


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
    any_area_extra_bars: int
    rigid_gap_bars: int
    rigid_run_gaps: int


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
    any_area_extra_bars: int = 0,
    rigid_gap_bars: int = 0,
    rigid_run_gaps: int = 0,
) -> int:
    """The shortest body `jittered_journey` can clamp *arrivals* arrivals into.

    The clamp below bounds arrival `idx` between `first_arrival_min_bar` and
    `total_bars - last_area_min_bars - min_area_bars * remaining - extras + 1`, where `extras` is
    what `area_extra_bars` reserves for area `idx` and every area after it; a body admits the
    journey exactly when that window is non-empty at the FIRST arrival, and the later ones follow
    because each is clamped against its predecessor. So this is one inequality solved for
    `total_bars` -- the same four bounds, read the other way round, which is why it takes the
    caller's bounds by the same keywords and cannot drift from them. `any_area_extra_bars` is added
    ONCE where there are arrivals: the bars some area must hold past its own bound, so a body this
    long admits a draw that holds them (S4g.2).

    `arrivals` is counted AFTER the duplicate merge (`key_planner.arrival_count`): the opening
    tonic is not an arrival, and an octave-answer exposition that repeats it does not add one."""
    assert arrivals >= 0, f"a journey cannot have {arrivals} arrivals"
    assert any_area_extra_bars >= 0, (
        f"any_area_extra_bars {any_area_extra_bars} must be a non-negative bar count -- fix the "
        f"model's journey_bounds")
    _assert_area_extras(area_extra_bars=area_extra_bars, arrivals=arrivals)
    if arrivals == 0:
        return first_arrival_min_bar - 1 + last_area_min_bars
    # One bar of slack lets a run of rigid gaps break (`rigid_run`): the body is a bar longer.
    slack: int = 1 if rigid_gap_bars and arrivals >= 2 else 0
    return (
        slack
        + first_arrival_min_bar - 1
        + min_area_bars * (arrivals - 1)
        + last_area_min_bars
        + sum(area_extra_bars.values())
        + any_area_extra_bars)


def area_rooms(
    *,
    journey: list[tuple[int, str]],
    total_bars: int,
    min_area_bars: int = MIN_KEY_AREA_BARS,
    last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1,
    area_extra_bars: Mapping[int, int] = NO_AREA_EXTRAS,
) -> list[int]:
    """Each key area's ROOM: the bars it holds beyond its own bound in the clamp -- the opening
    area past the first arrival's floor, a middle area past `min_area_bars` and its own extra, the
    last area past `last_area_min_bars` and its own extra. One entry per area, journey order.

    The last area counts: the imitative development runs on past the tonic return to the recap
    (`entry_planner_spans._recap_bar`), and the room it leaves there past the return's own bound is
    exactly the head the development tiles (measured over the S4g.2 census: four of the seeds that
    plan today seat their sequence there)."""
    assert len(journey) >= 2, f"a journey of {len(journey)} area(s) has no arrival to room"
    bars: list[int] = [b for b, _k in journey]
    last: int = len(bars) - 1
    rooms: list[int] = [bars[1] - max(1 + min_area_bars, first_arrival_min_bar)]
    for idx in range(1, last):
        rooms.append(bars[idx + 1] - bars[idx] - min_area_bars - area_extra_bars.get(idx, 0))
    rooms.append(total_bars + 1 - bars[last] - last_area_min_bars - area_extra_bars.get(last, 0))
    return rooms


def jittered_journey(
    *,
    journey: list[tuple[int, str]],
    total_bars: int,
    jitter_rng: RngSource,
    min_area_bars: int = MIN_KEY_AREA_BARS,
    last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1,
    area_extra_bars: Mapping[int, int] = NO_AREA_EXTRAS,
    any_area_extra_bars: int = 0,
    rigid_gap_bars: int = 0,
    rigid_run_gaps: int = 0,
) -> list[tuple[int, str]]:
    """Return *journey* with every arrival after the first jittered and re-clamped.

    The first journey entry is fixed. Each later arrival is drawn within ``ARRIVAL_JITTER_MAX``,
    then clamped so the journey stays strictly ascending, keeps *min_area_bars* per area -- plus
    what *area_extra_bars* reserves for a named one -- starts no earlier than
    *first_arrival_min_bar*, and leaves *last_area_min_bars* after the last arrival. The extras
    move only the clamp, never the draw: one `randint` per arrival either way, so a journey whose
    areas already hold them comes out bar-for-bar the same.

    Where *any_area_extra_bars* is set and no area's room (`area_rooms`) holds it, the jitter is
    drawn AGAIN on the same stream, up to `WALK_ATTEMPTS_MAX` draws, and past them the journey is
    refused naming its areas -- never an arrival moved to make room (D008). The first draw is the
    unconditioned one, so a journey whose first draw holds the bound is unchanged."""
    assert min_area_bars >= 1 and last_area_min_bars >= 1, (
        f"key-area bounds must be at least a bar, got min {min_area_bars} / "
        f"last {last_area_min_bars}")
    _assert_area_extras(area_extra_bars=area_extra_bars, arrivals=len(journey) - 1)
    rooms: list[int] = []
    clamped: list[tuple[int, str]] = journey
    for draw in range(1, WALK_ATTEMPTS_MAX + 1):
        clamped = _clamped(
            jittered=[journey[0], *(
                (b + jitter_rng.randint(-ARRIVAL_JITTER_MAX, ARRIVAL_JITTER_MAX), k)
                for b, k in journey[1:])],
            journey=journey, total_bars=total_bars, min_area_bars=min_area_bars,
            last_area_min_bars=last_area_min_bars, first_arrival_min_bar=first_arrival_min_bar,
            area_extra_bars=area_extra_bars)
        if rigid_run(journey=clamped, opening=first_arrival_min_bar - min_area_bars,
                     gap_bars=rigid_gap_bars, run_gaps=rigid_run_gaps):
            continue
        if any_area_extra_bars == 0:
            return clamped
        rooms = area_rooms(
            journey=clamped, total_bars=total_bars, min_area_bars=min_area_bars,
            last_area_min_bars=last_area_min_bars, first_arrival_min_bar=first_arrival_min_bar,
            area_extra_bars=area_extra_bars)
        if max(rooms) >= any_area_extra_bars:
            if draw > 1:
                _logger.info(
                    "key journey drawn %d times until an area holds %d bars past its bound: %s, "
                    "rooms %s", draw, any_area_extra_bars, clamped, rooms)
            return clamped
    assert False, (
        f"the {[k for _b, k in journey]} journey over {total_bars} body bars: in "
        f"{WALK_ATTEMPTS_MAX} draws of its arrivals (each also free of a run of {rigid_run_gaps} rigid {rigid_gap_bars}-bar gaps) no key area held {any_area_extra_bars} bars "
        f"past its own bound (the room the model reserves for one panel, `any_area_extra_bars`); "
        f"the last draw {clamped} left the areas rooms {rooms}. The body is floored by "
        f"`minimum_total_bars` over these same bounds, so a draw exists only at more slack -- "
        f"lengthen the body or shorten the key path")


def rigid_run(
    *, journey: list[tuple[int, str]], opening: int, gap_bars: int, run_gaps: int,
) -> bool:
    """True when adjacent key areas fix *run_gaps* or more equal entry gaps of *gap_bars* (0 = off).

    An area of exactly one minimum block is one gap of *gap_bars*, an area of exactly two is two:
    no block can change length. A run of those across adjacent areas is the equal-gap clock the W1
    ruler (`development_ruler`) refuses at every draw, so the arrival draw is conditioned on it, on
    the same stream as the jitter (D008: nothing is moved to make room). *opening* is the first bar
    of the first development area (the first arrival's floor less one area)."""
    if gap_bars == 0:
        return False
    bars: list[int] = [opening, *(b for b, _k in journey[1:])]
    fixed: int = 0
    for length in (b - a for a, b in zip(bars, bars[1:])):
        gaps: int = 1 if length == gap_bars else 2 if length == 2 * gap_bars else 0
        fixed = fixed + gaps if gaps else 0
        if fixed >= run_gaps:
            return True
    return False


def _clamped(
    *,
    jittered: list[tuple[int, str]],
    journey: list[tuple[int, str]],
    total_bars: int,
    min_area_bars: int,
    last_area_min_bars: int,
    first_arrival_min_bar: int,
    area_extra_bars: Mapping[int, int],
) -> list[tuple[int, str]]:
    """*jittered* re-clamped arrival by arrival (the docstring of `jittered_journey`)."""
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
