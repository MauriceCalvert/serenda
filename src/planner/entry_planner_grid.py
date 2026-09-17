"""The development's entry-start grid: where re-entries start, shared by the entry loop and the key alignment.

Split from entry_planner_spans under M008 (#0468). One definition, so a key arrival can only land on a bar an entry
is actually placed on.
"""

from common.constants import MIN_EPISODE_BARS

# The connective episode between two development re-entries (bars). A real
# invention re-enters the subject roughly every (subject + a short episode) --
# BWV 775/780 run ~1 entry per 3 bars -- so the gap is short: episodes are
# connective tissue, not the 6-9 bar voids the old per-cadence rule left (and which
# no fill can develop). It equals MIN_EPISODE_BARS -- the tightest renderable gap
# (a shorter one is < 2 knots and cannot be built) -- so the grid is as dense as
# the renderer allows.
DEVELOPMENT_EPISODE_GAP_BARS: int = MIN_EPISODE_BARS


def development_starts(*, recap: int, voice_count: int, entry_bars: int) -> list[int]:
    """The bars the development's re-entries start on, before any collision nudge: one statement every
    (entry_bars + DEVELOPMENT_EPISODE_GAP_BARS) bars from the end of the exposition, each ending by the
    recap, the last abutting the recap where a gap shorter than MIN_EPISODE_BARS would strand an unrenderable
    episode. The ONE grid both the entry loop and the key-arrival alignment read (#0468): an arrival snapped
    to a start no statement can take lands inside an episode, which then sounds its first key's notes in
    the second key's slots."""
    period: int = entry_bars + DEVELOPMENT_EPISODE_GAP_BARS
    starts: list[int] = []
    bar: int = 1 + voice_count * entry_bars
    while bar + entry_bars <= recap:
        bar = abutted(bar=bar, recap=recap, entry_bars=entry_bars)
        starts.append(bar)
        if bar + entry_bars >= recap:
            break
        bar += period
    return starts


def abutted(*, bar: int, recap: int, entry_bars: int) -> int:
    """*bar*, or the start that abuts the recap when the gap it leaves before it is shorter than an episode:
    a 1-bar leftover is an unrenderable episode (< MIN_EPISODE_BARS knots), so the gap BEFORE the entry
    absorbs it."""
    if 0 < recap - (bar + entry_bars) < MIN_EPISODE_BARS:
        return recap - entry_bars
    return bar
