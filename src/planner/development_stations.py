"""Which journey STATION each walked block stands at, and where the tonal far point is.

The four stations are the corpus's own (`common.constants.JOURNEY_STATIONS`, the vocabulary S0's
entry-spacing and interior-cadence mines report against), read here off the planned journey
instead of off a mined one: the FAR POINT is the arrival at the greatest tonal distance from home,
the RETURN is the last home area, the EXPOSITION is everything before the first departure, and
everything between is the MIDDLE.

ONE RULE with S0's (`analysis.form.journey_stations.station_at`), so a planned station and a mined
one mean the same thing: "home" is the home TONIC PITCH CLASS, mode ignored -- a parallel-mode area
(C minor under a C home) is still home, exactly as the mine reads it. For a journey of diatonic
degrees this changes nothing (`key_planner.degree_key` never names the home pitch class in the
other mode); the rule is stated once so the two layers cannot disagree on the parallel-mode case.
"""
from __future__ import annotations

from planner.climax_placement import fifths_distance
from planner.key_planner import tonic_midi_class


def _is_home(*, key: str, home: str) -> bool:
    """Home is the tonic PITCH CLASS, mode ignored (S0's rule)."""
    return tonic_midi_class(key) == tonic_midi_class(home)


def far_point_index(*, keys: list[str]) -> int | None:
    """THE far-point rule: the position in *keys* (a journey's keys in order, `keys[0]` its home)
    of the key at the greatest fifths distance from home, or None when no key leaves home.

    Ties go to the LATER position, as `climax_block` breaks them: the build rises, so the second
    visit to the same remove is the peak. Stated once, over bare keys, because two layers need it
    before and after the arrivals have bars: the journey's reservation reads it off the brief's key
    path to size the far point's area (`composition_model.imitative_reservation`), and the draw
    reads it through `far_point_bar` to stack the pile there."""
    home: str = keys[0]
    candidates: list[tuple[int, int]] = [
        (fifths_distance(key=key, home=home), index)
        for index, key in enumerate(keys) if not _is_home(key=key, home=home)]
    return max(candidates)[1] if candidates else None


def far_point_bar(*, key_journey: list[tuple[int, str]], span: range) -> int | None:
    """The arrival bar inside *span* at the greatest fifths distance from home, or None when the
    journey never leaves home inside the development -- `far_point_index` over the arrivals the
    span holds, so the draw's far point is the reservation's whenever every departure from home
    lies in the development, which the imitative journey's own bounds guarantee (its first arrival
    follows the exposition, and its last area is the tonic return)."""
    inside: list[tuple[int, str]] = [(bar, key) for bar, key in key_journey if bar in span]
    index: int | None = far_point_index(keys=[key_journey[0][1], *(key for _b, key in inside)])
    return None if index is None else inside[index - 1][0]


def tonic_return_bar(*, key_journey: list[tuple[int, str]]) -> int:
    """The bar the last home area begins on -- the RETURN station's first bar."""
    home: str = key_journey[0][1]
    return max((bar for bar, key in key_journey if _is_home(key=key, home=home)),
               default=key_journey[0][0])


def station_of(*, start_bar: int, far_point: int | None, tonic_return: int) -> str:
    """The station a block beginning at *start_bar* stands at."""
    if far_point is not None and start_bar == far_point:
        return "far_point"
    return "return" if start_bar >= tonic_return else "middle"


def seam_station(*, key_journey: list[tuple[int, str]], arrival_bar: int) -> str:
    """The station of the interior key ARRIVAL at *arrival_bar* -- S0's `station_at` over the
    planned journey: `exposition` before the first departure from home, `return` at the last home
    area, `far_point` at the farthest arrival of the whole journey (ties to the later), else
    `middle`. The seam-grade draw reads its table's row for this station (fingerprints W3).

    Unlike `station_of`, nothing after the return is `return`: a journey that ends away from home
    has no return station, as the mine has none."""
    arrivals: list[int] = [bar for bar, _key in key_journey[1:]]
    assert arrival_bar in arrivals, (
        f"bar {arrival_bar} is not an interior arrival of the key journey {key_journey}: a seam "
        f"station is read at a key change, never inside an area or at the piece's first bar")
    home: str = key_journey[0][1]
    departures: list[int] = [bar for bar, key in key_journey if not _is_home(key=key, home=home)]
    if not departures or arrival_bar < departures[0]:
        return "exposition"
    if arrival_bar == tonic_return_bar(key_journey=key_journey):
        return "return"
    whole: range = range(key_journey[0][0], key_journey[-1][0] + 1)
    if arrival_bar == far_point_bar(key_journey=key_journey, span=whole):
        return "far_point"
    return "middle"
