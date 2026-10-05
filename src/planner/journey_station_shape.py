"""The journey shape a grammar slice MEASURES: its station shares as a `JourneyShape`.

(Fingerprints W1, the layout settle's companion; campaign doc section 4 W1, LS10.)

Ruling (b) of the fingerprints campaign (2026-09-23): the imitative model's first area and tonic
return are the slice's measured station shares, not the spec's 35 % / 80 %. The shares are S0's
(`data/mined/<slice>/entry_spacing.yaml`, `pooled.<ruled>.station_bar_shares`): each station's
share of the slice's bars, the key-area journey read off `tKeyArea`
(`src/analysis/form/journey_stations.py`). The `exposition` station is the movement's OPENING home
area -- the exposition and whatever the home key holds after it -- so it is the first area; the
`return` station is the final tonic area, so the return begins at one less its share.

Bach's shares are of the MOVEMENT and the journey is allocated over the BODY, which stops before
the appended close. The close is two or three bars of a 30-50-bar piece, so the return's share is
stated a little long; both shares are read, never adjusted (D008), and the arrival clamps of
`key_planner_arrival_jitter` stay the floor under either.
"""
from __future__ import annotations

from functools import cache
from pathlib import Path

from planner.development_links import _MINED, _TABLE, _document
from planner.key_planner_journey_shape import HISTORICAL_SHAPE, JourneyShape

_STATIONS: tuple[str, ...] = ("exposition", "middle", "far_point", "return")
# The four shares partition the slice's bars; the mine rounds each to four places.
_PARTITION_TOLERANCE: float = 0.01


@cache
def load_station_shape(*, slice_name: str, path: Path | None = None) -> JourneyShape:
    """The slice's measured journey shape: the first area ends at the `exposition` station's
    share, and the tonic return begins at one less the `return` station's."""
    doc: dict = _document(slice_name=slice_name, path=path)
    where: str = str(path if path is not None else _MINED / slice_name / _TABLE)
    ruling: str = doc["population"]["population_ruling"]
    shares: object = ((doc.get("pooled") or {}).get(ruling) or {}).get("station_bar_shares")
    assert isinstance(shares, dict) and set(shares) == set(_STATIONS), (
        f"{where}: `pooled.{ruling}.station_bar_shares` must map exactly {list(_STATIONS)} to "
        f"shares, got {shares!r} -- re-mine the slice "
        f"(`tools/mine_entry_spacing.py --db <canonical.db> --slice {slice_name}`)")
    for station, share in shares.items():
        assert isinstance(share, (int, float)) and 0.0 < float(share) < 1.0, (
            f"{where}: station `{station}` has share {share!r}, not a fraction strictly "
            f"between 0 and 1")
    total: float = sum(float(share) for share in shares.values())
    assert abs(total - 1.0) <= _PARTITION_TOLERANCE, (
        f"{where}: the station shares sum to {total}, not 1 -- they must partition the "
        f"slice's bars")
    return JourneyShape(
        first_area=float(shares["exposition"]),
        tonic_return=1.0 - float(shares["return"]))


def journey_shape_for(*, slice_name: str) -> JourneyShape:
    """The shape a brief's journey is placed by: its `device_grammar` slice's measured stations
    when the genre names one, else the spec's historical shape.

    ONE statement of the choice, read by the executor (`CompositionModel.plan_spine`) and by the
    route guard (`imitative.imitative_journey.draw_route` through the model's `journey_labels`),
    so the guard never estimates a placement the piece does not get. The slice is the brief's
    `journey_shape` (`brief_slice.journey_slice`: the genre's `journey_shape:`, else its
    `device_grammar:`); only the imitative genres name one; a genre that names none states
    no measured journey, and the historical shape is its authored answer, not a degraded one."""
    if not slice_name:
        return HISTORICAL_SHAPE
    return load_station_shape(slice_name=slice_name)
