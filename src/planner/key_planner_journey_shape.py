"""Proportional base placement of a de-duplicated key list onto bars.

Extracted from ``key_planner.allocate_key_bars`` (M008 size split). This
module owns only the *nominal* shape: the first area's share of the body,
the tonic return's place in it, and middle areas dividing the remainder
equally. The arrival jitter that turns those proportions into a centre
rather than a stamp lives in ``key_planner_arrival_jitter``.

The shape is the CALLER's (ruling (b) of the fingerprints campaign, 2026-09-23). Its default,
``HISTORICAL_SHAPE``, is the spec's ~35% / ~80%, and every model that states no shape keeps it.
The imitative model states its grammar slice's MEASURED station shares instead
(``planner.journey_station_shape``): Bach's opening home area is 6-14 % of a movement, not 35 %,
and a first area that long holds the home key for a third of the piece -- blind Bob on duetto
G/1: *"The first 20 bars never leave G ... 43% of the piece standing still."*
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class JourneyShape:
    """Where the journey's areas sit, as fractions of the body: the first area ends at
    ``first_area`` of it and the tonic return begins at ``tonic_return``."""
    first_area: float
    tonic_return: float

    def __post_init__(self) -> None:
        assert 0.0 < self.first_area < self.tonic_return < 1.0, (
            f"a journey shape needs 0 < first_area < tonic_return < 1, got first_area "
            f"{self.first_area} and tonic_return {self.tonic_return}")


# The spec's nominal proportions (docs/Tier4_Specs/key_planner.md), kept for every model that
# states no shape of its own.
HISTORICAL_SHAPE: JourneyShape = JourneyShape(first_area=0.35, tonic_return=0.80)


def base_journey(
    *,
    merged: list[str],
    total_bars: int,
    shape: JourneyShape = HISTORICAL_SHAPE,
) -> list[tuple[int, str]]:
    """Anchor the de-duplicated *merged* keys to bars by nominal proportion.

    The first area ends at ``shape.first_area`` of the body, the tonic return begins at
    ``shape.tonic_return``, and middle areas divide the remainder equally.
    The first pair is always ``(1, merged[0])``.
    """
    n: int = len(merged)
    if n == 1:
        return [(1, merged[0])]
    if n == 2:
        second: int = round(total_bars * shape.first_area) + 1
        return [(1, merged[0]), (second, merged[1])]
    first_end: int = round(total_bars * shape.first_area)   # last bar of area 0
    return_bar: int = round(total_bars * shape.tonic_return)  # first bar of final area
    n_middle: int = n - 2
    middle_span: int = return_bar - 1 - first_end
    assert middle_span >= n_middle, (
        f"Cannot fit {n_middle} middle key areas into {middle_span} bars "
        f"(total_bars={total_bars}, journey={merged}, shape={shape})"
    )
    journey: list[tuple[int, str]] = [(1, merged[0])]
    for i in range(n_middle):
        bar: int = first_end + 1 + (i * middle_span) // n_middle
        journey.append((bar, merged[i + 1]))
    journey.append((return_bar, merged[-1]))
    return journey
