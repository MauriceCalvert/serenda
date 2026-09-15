"""Which multiplier a bar gets, by its distance from the END of the piece (S5.5).

**Anchored to the last bar, never to the drawn `close_start`.** Every figure in
`planner_authority_measurements.md` S3 is a distance from the last bar: the `pre_close`
row is 2-4 bars from the close, `penultimate` is bar N-1, `final` is bar N, and at 5-8
bars out there is nothing. Anchoring to `close_start` instead would put the `pre_close`
multipliers on bars 7 to 9 from the end for a drawn `close.bars = 6` -- top decile, but
real -- inside the band the corpus measured as entirely non-significant.

The structural span (which bars the close engine APPENDS, S5.9) and the positional
context (which multiplier a bar GETS) are two different things. The context is named
`pre_close`, not `lead_in`, so the two are not confused.

Unwired, kept for its step (noted 2026-09-15): tests are the only callers. Its consumer is the
rhythm plan (`planner/rhythm_plan.py`, planner_authority step 5), which is not built and waits on
the `planner_axes` artefact of step 4.
"""
from close.close_length import ClosePlan
from common.constants import BAR_CONTEXTS, OPENING_BARS

# The unmeasured band. Reachable only by a bar inside the drawn departure AND more than
# four bars from the end -- so only when `close.bars >= 6`, the top decile. Its multiplier
# row is all 1.00 and marked UNMEASURED (S5.6): a declared gap with its measurement named
# (S7.9 item 5), never a finding.
_UNMEASURED_FROM: int = 5


def resolve_bar_context(
    *,
    bar: int,
    total_bars: int,
    close: ClosePlan,
    interior_cadence_bars: frozenset[int],
) -> str:
    """One of `BAR_CONTEXTS`, by an ordered rule list, first match wins.

    Ordered so a short close cannot make two contexts claim one bar: rules 1-3 do not care
    where the departure begins. At `close.bars = 1` the `pre_close` band is entirely
    lead-in bars; at 4 it is entirely departure bars; at 2 -- the median -- one of each.
    In every case the bar four from the end gets the multiplier measured for the bar four
    from the end, which is the only claim the corpus supports.
    """
    assert 1 <= bar <= total_bars, (
        f"bar {bar} is outside a piece of {total_bars} bars; the caller walks the plan's "
        f"own 1-based bars")
    distance: int = total_bars - bar          # 0-based distance from the last bar
    if distance == 0:
        return "final"
    if distance == 1:
        return "penultimate"
    if 2 <= distance <= 4:
        return "pre_close"
    # `bar >= close_start` is `distance <= close.bars - 1`, so with `distance >= 5` this is
    # reachable only from `close.bars >= 6`.
    close_start: int = total_bars - close.bars + 1
    if distance >= _UNMEASURED_FROM and bar >= close_start:
        return "in_cadence"
    if bar in interior_cadence_bars:
        return "at_interior_cadence"
    if bar + 1 in interior_cadence_bars or bar + 2 in interior_cadence_bars:
        return "pre_interior_cadence"
    if bar <= OPENING_BARS:
        return "opening"
    return "baseline"


assert {"final", "penultimate", "pre_close", "in_cadence", "at_interior_cadence",
        "pre_interior_cadence", "opening", "baseline"} == set(BAR_CONTEXTS), (
    "resolve_bar_context's returns and BAR_CONTEXTS have drifted apart; the multiplier "
    "table is keyed by exactly this set (S5.6)")
