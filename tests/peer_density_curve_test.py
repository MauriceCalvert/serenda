"""The peer-density POSITION CURVE -- the shape `density`'s median throws away.

A density SWELL is a within-movement trajectory, and the mine measured one per bar and then
collapsed it to `statistics.median(ratios)`. These tests pin the trajectory the curve must
recover, and the case it must refuse rather than pad.

Grounding: BWV 1088's peer onsets run 34 -> 85 -> 30 across b1-4 / b13-16 / b17-19 at a constant
16th currency (motion_preludes form_dossier.md) -- a 2.5x rise the median reports as one number.
"""

import statistics

import pytest

from analysis.device.peer_density_curve import CURVE_BINS, density_curve


def check_a_rising_movement_yields_a_rising_curve() -> None:
    """THE POINT OF THE CHANGE. A monotonically busier peer must read as a rising curve --
    this is the density-arch signature the planner needs in order to swell."""
    ratios: list[float] = [i / 32 for i in range(1, 33)]      # 32 bars, strictly rising
    curve: tuple[float, ...] = density_curve(ratios)
    assert len(curve) == CURVE_BINS
    assert list(curve) == sorted(curve), f"a rising movement gave a non-rising curve: {curve}"
    assert curve[-1] > curve[0]


def check_an_arch_yields_an_arch() -> None:
    """1088's actual shape: rise to a late peak, then collapse into the close. The peak must
    land in the curve's late-middle, not at either end."""
    ratios: list[float] = (
        [0.25] * 8 + [0.4] * 8 + [0.6] * 4 + [0.85] * 8 + [0.3] * 4)   # 32 bars
    curve: tuple[float, ...] = density_curve(ratios)
    peak: int = curve.index(max(curve))
    assert 0 < peak < CURVE_BINS - 1, f"the arch's peak fell at an edge: {curve}"
    assert curve[-1] < curve[peak], "the close must fall away from the peak"


def check_a_flat_movement_reads_flat_at_its_median() -> None:
    """The invariant that keeps the curve honest against the existing scalar: a stationary
    movement's curve is its density repeated, so the new field can never disagree with the old
    one about a piece that has no shape."""
    ratios: list[float] = [0.6] * 24
    curve: tuple[float, ...] = density_curve(ratios)
    assert set(curve) == {0.6}
    assert statistics.median(curve) == round(statistics.median(ratios), 4)


def check_every_bar_lands_in_exactly_one_bin() -> None:
    """The bins must PARTITION the movement -- no bar counted twice, none dropped -- for any
    length, including those that do not divide evenly by the bin count."""
    for n in (8, 9, 19, 23, 130):
        bounds: list[int] = [i * n // CURVE_BINS for i in range(CURVE_BINS + 1)]
        assert bounds[0] == 0 and bounds[-1] == n, f"{n} bars: bins do not cover the movement"
        widths: list[int] = [hi - lo for lo, hi in zip(bounds, bounds[1:])]
        assert all(w >= 1 for w in widths), f"{n} bars: an empty bin {widths}"
        assert sum(widths) == n, f"{n} bars: bins overlap or gap {widths}"


def check_the_shortest_admissible_movement_fills_every_bin() -> None:
    """The bin count IS the admission floor, so the shortest movement in the population yields
    exactly one bar per bin. This is what makes `CURVE_BINS` a derived number rather than a new
    one -- if it ever exceeds the floor, short movements start contributing empty bins."""
    ratios: list[float] = [i / 10 for i in range(1, CURVE_BINS + 1)]
    curve: tuple[float, ...] = density_curve(ratios)
    assert curve == tuple(round(r, 4) for r in ratios)


def check_a_movement_below_the_floor_is_refused() -> None:
    """THE REJECTION FIXTURE. Too few bars to fill the bins must THROW, never pad or smooth --
    padding would author a density the movement does not state, which is the whole defect class
    this mine exists to remove."""
    with pytest.raises(AssertionError, match="two-voice bars"):
        density_curve([0.5] * (CURVE_BINS - 1))


# ---------------------------------------------------------------------------
# The LOADER: the artefact and its reader go strict together
# ---------------------------------------------------------------------------


def _table_text(*rows: str) -> str:
    """A minimal but valid artefact around the given density rows."""
    body = "\n".join(f"  - {r}" for r in rows)
    return (
        "meta:\n"
        "  corpus: {\"schema\": \"canonical\", \"db_label\": \"canonical.db\", "
        "\"derivations\": [\"load@2.0.0@2026-08-03T17:58:17\"]}\n"
        f"density_population:\n{body}\n"
        "metre_profiles:\n"
        "  '4/4': {slots: 16, bars: 200, rates: [" + ", ".join(["0.5"] * 16) + "]}\n"
        "currency_profiles:\n"
        "  '8th':\n"
        "    '4/4': {slots: 16, bars: 120, rates: [" + ", ".join(["0.4"] * 16) + "]}\n"
    )


def _row(cat: str, ordinal: int, curve: str) -> str:
    return (f"{{catalog_number: '{cat}', ordinal: {ordinal}, title: 'T', metre: '4/4', "
            f"bars: 30, density: 0.6, equal_rate: 0.1, curve: {curve}}}")


def _load(text: str, tmp_path):
    from planner.peer_rhythm_table import load_peer_rhythm_table
    p = tmp_path / "peer_rhythm.yaml"
    p.write_text(text, encoding="utf-8")
    ruled = tmp_path / "peer_rhythm_refusals.yaml"
    ruled.write_text("refusals: []\n", encoding="utf-8")
    return load_peer_rhythm_table(path=p, refusals=ruled)


def _population(curve: str) -> list[str]:
    """Enough rows from enough catalogues to clear the population floors."""
    return [_row(str(1000 + i), 1, curve) for i in range(40)]


def check_loader_carries_the_curve(tmp_path) -> None:
    table = _load(_table_text(*_population("[0.5, 0.5, 1.0, 1.0]")), tmp_path)
    assert table.densities[0].curve == (0.5, 0.5, 1.0, 1.0)


def check_loader_refuses_a_missing_curve(tmp_path) -> None:
    """REJECTION FIXTURE. A row written by a pre-curve mine must THROW, not read as
    'no shape' -- that would hand the planner a stationary population while claiming
    it had measured trajectories."""
    rows = [r.replace(", curve: [0.5, 0.5]", "") for r in _population("[0.5, 0.5]")]
    with pytest.raises(AssertionError, match="curve must be a non-empty list"):
        _load(_table_text(*rows), tmp_path)


def check_loader_refuses_a_curve_out_of_range(tmp_path) -> None:
    """REJECTION FIXTURE. A ratio above 1 is not a peer:figure ratio."""
    with pytest.raises(AssertionError, match=r"curve\[1\]"):
        _load(_table_text(*_population("[0.5, 1.7]")), tmp_path)


def check_loader_refuses_mixed_curve_widths(tmp_path) -> None:
    """REJECTION FIXTURE. Two bin resolutions in one file means two different mines wrote
    it; truncating to the shorter would silently discard measured shape."""
    rows = _population("[0.5, 0.5, 0.5, 0.5]")
    rows[3] = _row("2000", 1, "[0.5, 0.5]")
    with pytest.raises(AssertionError, match="disagree on curve width"):
        _load(_table_text(*rows), tmp_path)


# ---------------------------------------------------------------------------
# The RISING sub-population the planner draws its trajectory from
# ---------------------------------------------------------------------------


def check_rising_shapes_keeps_risers_and_drops_the_rest(tmp_path) -> None:
    """The class test is a DIRECTION comparison of the curve's two halves -- no tuned cutoff.
    A faller and a flat movement are both out; only the riser is drawn from."""
    rows = _population("[0.2, 0.2, 0.2, 0.2, 0.8, 0.8, 0.8, 0.8]")      # rising
    rows.append(_row("3001", 1, "[0.8, 0.8, 0.8, 0.8, 0.2, 0.2, 0.2, 0.2]"))  # falling
    rows.append(_row("3002", 1, "[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]"))  # flat
    table = _load(_table_text(*rows), tmp_path)
    shapes = table.rising_shapes()
    assert len(shapes) == 40, "a faller or a flat movement leaked into the rising class"
    assert all(statistics.mean(s[4:]) > statistics.mean(s[:4]) for s in shapes)


def check_a_shape_is_normalised_to_a_pure_multiplier(tmp_path) -> None:
    """A shape carries TRAJECTORY without LEVEL: dividing by its own median makes it average
    ~1, so it composes with the separately-drawn density tilt instead of fighting it. Two
    movements with the same shape at different levels must yield the identical multiplier."""
    quiet = _load(_table_text(*_population("[0.1, 0.1, 0.1, 0.1, 0.4, 0.4, 0.4, 0.4]")),
                  tmp_path).rising_shapes()[0]
    loud = _load(_table_text(*_population("[0.2, 0.2, 0.2, 0.2, 0.8, 0.8, 0.8, 0.8]")),
                 tmp_path).rising_shapes()[0]
    assert quiet == loud, "the shape still carries the source movement's level"
    assert round(statistics.median(quiet), 6) == 1.0


def check_a_flat_only_population_is_refused(tmp_path) -> None:
    """REJECTION FIXTURE. If nothing rises there is no trajectory to draw, and the fix is to
    re-mine -- never to widen the class until it fills, which would quietly reintroduce the
    falling and flat movements the pin exists to exclude."""
    table = _load(_table_text(*_population("[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]")), tmp_path)
    with pytest.raises(AssertionError, match="rising peer-density shape"):
        table.rising_shapes()
