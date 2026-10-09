"""The journey shape a grammar slice measures (fingerprints ruling (b), 2026-09-23).

The imitative genres place their key journey by their slice's station shares -- the first area ends
at the `exposition` share, the tonic return begins at one less the `return` share -- and every
other genre keeps the spec's 35 % / 80 %. The guard that admits a route measures it under the SAME
shape the executor places it by. Fixtures are authored, or read from the committed
`entry_spacing.yaml` through the loader the engine reads (E008).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from imitative.imitative_journey import draw_route
from planner.journey_mode_balance import non_home_mode_bar_fraction
from planner.journey_station_shape import journey_shape_for, load_station_shape
from planner.key_planner import allocate_key_bars
from planner.key_planner_journey_shape import HISTORICAL_SHAPE, JourneyShape, base_journey

# The slice every imitative genre walks (ruling 5): a corpus slice, not a roster genre (M010).
_INVENTIONS: str = "inventions"
_PER_WORK: str = """\
per_work:
  W1: {metre: [4, 4], subject_whole_notes: "1", exact: {gaps_bars: ["4", "3"]}}
"""


def _authored(*, tmp_path: Path, shares: str) -> Path:
    """An authored `entry_spacing.yaml` whose ruled population carries *shares*."""
    path = tmp_path / "entry_spacing.yaml"
    path.write_text(
        "population: {population_ruling: exact}\n"
        f"pooled:\n  exact:\n    station_bar_shares: {shares}\n" + _PER_WORK,
        encoding="utf-8")
    return path


def check_the_committed_inventions_shape_is_the_measured_station_shares() -> None:
    """The first area is the exposition station's share and the return one less the return
    station's, read from the committed artefact."""
    shape = load_station_shape(slice_name=_INVENTIONS)
    assert shape == JourneyShape(first_area=0.1978, tonic_return=1.0 - 0.25)


def check_a_genre_naming_no_slice_keeps_the_historical_shape() -> None:
    assert journey_shape_for(slice_name="") == HISTORICAL_SHAPE
    assert journey_shape_for(slice_name=_INVENTIONS) == load_station_shape(slice_name=_INVENTIONS)


def check_an_authored_slice_gives_its_own_shape(tmp_path: Path) -> None:
    path = _authored(tmp_path=tmp_path, shares=(
        "{exposition: 0.1, middle: 0.6, far_point: 0.1, return: 0.2}"))
    assert load_station_shape(slice_name="fixture", path=path) == JourneyShape(
        first_area=0.1, tonic_return=0.8)


def check_shares_that_do_not_partition_the_bars_are_refused(tmp_path: Path) -> None:
    """MUST-REJECT: four shares summing to 0.9 are not a partition of the slice's bars."""
    path = _authored(tmp_path=tmp_path, shares=(
        "{exposition: 0.1, middle: 0.5, far_point: 0.1, return: 0.2}"))
    with pytest.raises(AssertionError, match="sum to"):
        load_station_shape(slice_name="fixture", path=path)


def check_a_missing_station_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a table without its `return` station states no tonic return."""
    path = _authored(tmp_path=tmp_path, shares="{exposition: 0.2, middle: 0.7, far_point: 0.1}")
    with pytest.raises(AssertionError, match="must map exactly"):
        load_station_shape(slice_name="fixture", path=path)


def check_a_zero_share_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a zero exposition share would put the first arrival on bar 1."""
    path = _authored(tmp_path=tmp_path, shares=(
        "{exposition: 0.0, middle: 0.7, far_point: 0.1, return: 0.2}"))
    with pytest.raises(AssertionError, match="strictly"):
        load_station_shape(slice_name="fixture", path=path)


def check_a_shape_whose_return_precedes_its_first_arrival_is_refused() -> None:
    """MUST-REJECT: the tonic return cannot begin before the first area ends."""
    with pytest.raises(AssertionError, match="first_area < tonic_return"):
        JourneyShape(first_area=0.6, tonic_return=0.5)


def check_the_first_arrival_moves_to_the_measured_share() -> None:
    """Duetto G/1's journey over its 45-bar body: the historical shape holds G to bar 16, the
    measured one to bar 9 (S4's confirmed key areas, re-mined 2026-10-09); the return is at bar 36 under the
    historical shape and bar 34 under the measured one."""
    merged = ["G", "D", "Em", "Bm", "G"]
    assert base_journey(merged=merged, total_bars=45) == [
        (1, "G"), (17, "D"), (23, "Em"), (29, "Bm"), (36, "G")]
    assert base_journey(
        merged=merged, total_bars=45, shape=load_station_shape(slice_name=_INVENTIONS),
    ) == [(1, "G"), (10, "D"), (18, "Em"), (26, "Bm"), (34, "G")]


def check_allocate_key_bars_defaults_to_the_historical_shape() -> None:
    """Every model that states no shape is placed exactly as before."""
    keys = ["C", "C", "G", "Dm", "C"]
    assert allocate_key_bars(keys=keys, total_bars=35) == base_journey(
        merged=["C", "G", "Dm", "C"], total_bars=35)


def check_the_guard_measures_the_shape_the_piece_is_placed_by() -> None:
    """Two minor areas of three: 0.30 of the bars under 35 % / 80 %, 0.368 under the measured
    shape -- the guard must see the second, because that is where the piece puts its bars."""
    labels = ["I", "V", "V", "vi", "iii", "I"]
    shape = load_station_shape(slice_name=_INVENTIONS)
    assert non_home_mode_bar_fraction(journey_labels=labels, home_mode="major") == 0.3
    assert non_home_mode_bar_fraction(
        journey_labels=labels, home_mode="major", shape=shape) == 0.368


def check_the_route_draw_takes_the_shape() -> None:
    """A route whose opposite-mode areas the historical shape admits and the measured one does
    not is refused under the measured one. MUST-REJECT half: under a shape whose middle is all
    of the body, two minor areas of two exceed the cap however they are drawn."""
    dwell = {"major": {"vi": 0.5, "iii": 0.4}, "minor": {"III": 0.5, "VII": 0.4}}
    wide = JourneyShape(first_area=0.01, tonic_return=0.99)
    route = draw_route(dwell=dwell, home_mode="major", exposition_labels=["I", "V"], tonic="I",
                       seed=1, salt=0, route_lengths=(2,))
    assert {"vi", "iii"} & set(route), f"the historical shape admits a minor excursion: {route}"
    with pytest.raises(AssertionError, match="admits no route"):
        draw_route(dwell=dwell, home_mode="major", exposition_labels=["I", "V"], tonic="I",
                   seed=1, salt=0, route_lengths=(2,), shape=wide)
