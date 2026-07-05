"""Arrival-jitter and re-clamp for a proportional key journey.

Extracted from ``key_planner.allocate_key_bars`` (M008 size split).
v1.3 item 1, OD-1 tier 1: every arrival after the first shifts by a draw
in ``[-ARRIVAL_JITTER_MAX, +ARRIVAL_JITTER_MAX]``, then the journey is
re-clamped to stay strictly ascending with at least ``MIN_KEY_AREA_BARS``
per area -- the proportions become a centre, not a stamp.
"""

from rng import RngSource

MIN_KEY_AREA_BARS: int = 3
ARRIVAL_JITTER_MAX: int = 2


def jittered_journey(
    *,
    journey: list[tuple[int, str]],
    total_bars: int,
    jitter_rng: RngSource,
) -> list[tuple[int, str]]:
    """Return *journey* with every arrival after the first jittered and re-clamped.

    The first arrival is fixed. Each later arrival is drawn within
    ``ARRIVAL_JITTER_MAX``, then clamped so the journey stays strictly
    ascending, keeps ``MIN_KEY_AREA_BARS`` per area, and the last area
    keeps at least ``MIN_KEY_AREA_BARS`` before the end.
    """
    jittered: list[tuple[int, str]] = [journey[0]]
    for b, k in journey[1:]:
        jittered.append((
            b + jitter_rng.randint(-ARRIVAL_JITTER_MAX, ARRIVAL_JITTER_MAX),
            k,
        ))
    clamped: list[tuple[int, str]] = [jittered[0]]
    for idx, (b, k) in enumerate(jittered[1:], start=1):
        remaining: int = len(jittered) - 1 - idx
        lo: int = clamped[-1][0] + MIN_KEY_AREA_BARS
        hi: int = total_bars - MIN_KEY_AREA_BARS * (remaining + 1) + 1
        clamped.append((max(lo, min(b, hi)), k))
    return clamped
