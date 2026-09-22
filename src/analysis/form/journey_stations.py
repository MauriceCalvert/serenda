"""WHERE on its key journey a bar of a mined movement sits: the four stations.

A measurement that says "the piles are at bar 18 and bar 46" says nothing a form engine can
place an entry by; one that says "the piles are at the far point and at the tonic return"
does. So this turns a movement's `tKeyArea` path into a station per bar, using the corpus's
own key areas and the tree's own circle-of-fifths distance (`theory.fifths`) -- the same
measure `climax_placement` calls a far point, so the mined station and the planned one mean
the same thing.

TWO THINGS A READER MUST WEIGH. The home is the FIRST area's key, never the catalogue's:
`anchor_home` relabels the opening area to the catalogue key in both its branches, so the
first row carries the home whatever its `method`, and taking it from there keeps this
independent of a second key lookup. And every row of the movement is read, `detected` and
`anchored` alike -- the corpus's detector states areas at bar granularity, so a movement can
open with a one-bar home area and its `exposition` station is then one bar long. That is the
detector's resolution showing through, and it is reported as such rather than smoothed: a
smoothing rule here would be this module inventing a form the corpus did not state.
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.harmony.journey_mine import parse_key
from theory.fifths import fifths_distance_pc

# The closed set is `common.constants.JOURNEY_STATIONS` (`middle` is the residue, so every bar of
# every movement gets a station), homed there because the planner reads the same four stations off
# its own journey (`planner.development_stations`) and may not import `analysis`.


@dataclass(frozen=True)
class Area:
    """One `tKeyArea` row, with its fifths distance from the movement's home."""
    bar_lo: int
    bar_hi: int
    pc: int
    mode: str
    distance: int


def areas_from_rows(*, rows: list[tuple[int, int, str]]) -> tuple[Area, ...]:
    """`(bar_lo, bar_hi, key)` rows in bar order -> the movement's areas.

    Pass EVERY row of the movement, never a `method` subset: the areas partition the bars,
    and a subset would leave holes that `station_at` would have to guess across."""
    assert rows, "a movement with no tKeyArea row has no journey to place a bar on"
    home_pc, _home_mode = parse_key(key=rows[0][2])
    out: list[Area] = []
    for bar_lo, bar_hi, key in rows:
        assert bar_lo <= bar_hi, f"key area [{bar_lo}, {bar_hi}] runs backwards"
        assert not out or bar_lo > out[-1].bar_hi, (
            f"key area [{bar_lo}, {bar_hi}] overlaps or precedes [{out[-1].bar_lo}, "
            f"{out[-1].bar_hi}]; pass the rows sorted by bar_lo, and all of them")
        pc, mode = parse_key(key=key)
        out.append(Area(bar_lo=bar_lo, bar_hi=bar_hi, pc=pc, mode=mode,
                        distance=fifths_distance_pc(pc=pc, home_pc=home_pc)))
    return tuple(out)


def far_point_area(*, areas: tuple[Area, ...]) -> Area:
    """The area farthest from home on the circle of fifths; ties go to the LATER area,
    as `climax_placement`'s own far point does."""
    assert areas, "no areas to take a far point from"
    best: int = max(area.distance for area in areas)
    return [area for area in areas if area.distance == best][-1]


def _index_of(areas: tuple[Area, ...], bar: int) -> int:
    inside: list[int] = [i for i, a in enumerate(areas) if a.bar_lo <= bar <= a.bar_hi]
    assert inside, (
        f"bar {bar} lies outside every key area ([{areas[0].bar_lo}, {areas[-1].bar_hi}]); "
        f"the areas and the bar come from different movements, or the row set is partial")
    return inside[0]


def station_at(*, areas: tuple[Area, ...], bar: int) -> str:
    """The station of *bar*: exposition before the first departure, return in the last home
    area, far_point in the farthest, middle for everything between."""
    index: int = _index_of(areas, bar)
    home_pc: int = areas[0].pc
    departures: list[int] = [i for i, a in enumerate(areas) if a.pc != home_pc]
    if not departures or index < departures[0]:
        return "exposition"
    homes: list[int] = [i for i, a in enumerate(areas) if a.pc == home_pc]
    if homes and homes[-1] != 0 and index == homes[-1]:
        return "return"
    if areas[index] is far_point_area(areas=areas):
        return "far_point"
    return "middle"
