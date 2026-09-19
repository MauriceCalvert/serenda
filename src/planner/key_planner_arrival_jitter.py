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
"""

from rng import RngSource

MIN_KEY_AREA_BARS: int = 3
ARRIVAL_JITTER_MAX: int = 2


def minimum_total_bars(
    *,
    arrivals: int,
    min_area_bars: int = MIN_KEY_AREA_BARS,
    last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1,
) -> int:
    """The shortest body `jittered_journey` can clamp *arrivals* arrivals into.

    The clamp below bounds arrival `idx` between `first_arrival_min_bar` and
    `total_bars - last_area_min_bars - min_area_bars * remaining + 1`; a body admits the journey
    exactly when that window is non-empty at the FIRST arrival, and the later ones follow because
    each is clamped against its predecessor. So this is one inequality solved for `total_bars` --
    the same three bounds, read the other way round, which is why it takes the caller's bounds by
    the same keywords and cannot drift from them.

    `arrivals` is counted AFTER the duplicate merge (`key_planner.arrival_count`): the opening
    tonic is not an arrival, and an octave-answer exposition that repeats it does not add one."""
    assert arrivals >= 0, f"a journey cannot have {arrivals} arrivals"
    if arrivals == 0:
        return first_arrival_min_bar - 1 + last_area_min_bars
    return (
        first_arrival_min_bar - 1
        + min_area_bars * (arrivals - 1)
        + last_area_min_bars)


def jittered_journey(
    *,
    journey: list[tuple[int, str]],
    total_bars: int,
    jitter_rng: RngSource,
    min_area_bars: int = MIN_KEY_AREA_BARS,
    last_area_min_bars: int = MIN_KEY_AREA_BARS,
    first_arrival_min_bar: int = 1,
) -> list[tuple[int, str]]:
    """Return *journey* with every arrival after the first jittered and re-clamped.

    The first journey entry is fixed. Each later arrival is drawn within ``ARRIVAL_JITTER_MAX``,
    then clamped so the journey stays strictly ascending, keeps *min_area_bars* per area, starts
    no earlier than *first_arrival_min_bar*, and leaves *last_area_min_bars* after the last
    arrival."""
    assert min_area_bars >= 1 and last_area_min_bars >= 1, (
        f"key-area bounds must be at least a bar, got min {min_area_bars} / "
        f"last {last_area_min_bars}")
    jittered: list[tuple[int, str]] = [journey[0]]
    for b, k in journey[1:]:
        jittered.append((
            b + jitter_rng.randint(-ARRIVAL_JITTER_MAX, ARRIVAL_JITTER_MAX),
            k,
        ))
    clamped: list[tuple[int, str]] = [jittered[0]]
    for idx, (b, k) in enumerate(jittered[1:], start=1):
        remaining: int = len(jittered) - 1 - idx
        lo: int = max(clamped[-1][0] + min_area_bars, first_arrival_min_bar)
        hi: int = total_bars - last_area_min_bars - min_area_bars * remaining + 1
        assert lo <= hi, (
            f"key area {idx} ({k}) has no legal arrival bar in a {total_bars}-bar body: it must "
            f"begin at or after bar {lo} and leave {last_area_min_bars} bars after the last "
            f"arrival plus {min_area_bars} for each of the {remaining} area(s) still to come. "
            f"The journey {[k for _b, k in journey]} does not fit -- lengthen the body "
            f"(GENRE_BARS_RANGE) or shorten the key path"
        )
        clamped.append((max(lo, min(b, hi)), k))
    return clamped
