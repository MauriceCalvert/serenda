"""Which journey STATION each walked block stands at, and where the tonal far point is.

The three stations are the corpus's own (`analysis.form.journey_stations`, the vocabulary S0's
entry-spacing mine reports piles against), read here off the planned journey instead of off a
mined one: the FAR POINT is the arrival at the greatest tonal distance from home, the RETURN is
the last home-key area, and everything between the exposition and the return is the MIDDLE.
"""
from __future__ import annotations

from planner.climax_placement import fifths_distance


def far_point_bar(*, key_journey: list[tuple[int, str]], span: range) -> int | None:
    """The arrival bar inside *span* at the greatest fifths distance from home, or None when the
    journey never leaves home inside the development.

    Ties go to the LATER arrival, as `climax_block` breaks them: the build rises, so the second
    visit to the same remove is the peak."""
    home: str = key_journey[0][1]
    candidates: list[tuple[int, int]] = [
        (fifths_distance(key=key, home=home), bar)
        for bar, key in key_journey if bar in span and key != home]
    return max(candidates)[1] if candidates else None


def tonic_return_bar(*, key_journey: list[tuple[int, str]]) -> int:
    """The bar the last home-key area begins on -- the RETURN station's first bar."""
    home: str = key_journey[0][1]
    return max((bar for bar, key in key_journey if key == home), default=key_journey[0][0])


def station_of(*, start_bar: int, far_point: int | None, tonic_return: int) -> str:
    """The station a block beginning at *start_bar* stands at."""
    if far_point is not None and start_bar == far_point:
        return "far_point"
    return "return" if start_bar >= tonic_return else "middle"
