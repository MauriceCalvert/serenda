"""Proportional base placement of a de-duplicated key list onto bars.

Extracted from ``key_planner.allocate_key_bars`` (M008 size split). This
module owns only the *nominal* shape: first area ~35% of the piece, the
tonic return at ~80%, middle areas dividing the remainder equally. The
arrival jitter that turns those proportions into a centre rather than a
stamp lives in ``key_planner_arrival_jitter``.
"""

_FIRST_AREA_FRACTION: float = 0.35
_TONIC_RETURN_FRACTION: float = 0.80


def base_journey(
    *,
    merged: list[str],
    total_bars: int,
) -> list[tuple[int, str]]:
    """Anchor the de-duplicated *merged* keys to bars by nominal proportion.

    Proportions per the spec: first area ~35% of the piece, the tonic
    return begins at ~80%, middle areas divide the remainder equally.
    The first pair is always ``(1, merged[0])``.
    """
    n: int = len(merged)
    if n == 1:
        return [(1, merged[0])]
    if n == 2:
        second: int = round(total_bars * _FIRST_AREA_FRACTION) + 1
        return [(1, merged[0]), (second, merged[1])]
    first_end: int = round(total_bars * _FIRST_AREA_FRACTION)   # last bar of area 0
    return_bar: int = round(total_bars * _TONIC_RETURN_FRACTION)  # first bar of final area
    n_middle: int = n - 2
    middle_span: int = return_bar - 1 - first_end
    assert middle_span >= n_middle, (
        f"Cannot fit {n_middle} middle key areas into {middle_span} bars "
        f"(total_bars={total_bars}, journey={merged})"
    )
    journey: list[tuple[int, str]] = [(1, merged[0])]
    for i in range(n_middle):
        bar: int = first_end + 1 + (i * middle_span) // n_middle
        journey.append((bar, merged[i + 1]))
    journey.append((return_bar, merged[-1]))
    return journey
