"""Isolation test for the FigureSource port (Phase 3).

Drives `figure_targets_for_voice` with a `FakeFigureSource` holding a KNOWN
tiny table and asserts selection drew from it, plus the falsifiable reject: an
empty injected table leaves the gap untouched even though the real YAML
vocabulary would fill it -- proof the injected source, not the module cache, is
the table provider.
"""
from fractions import Fraction

from common.testing.dto_builders import a_grid
from common.testing.service_builders import a_figure
from common.testing.service_fakes import FakeFigureSource
from episode.figure_select import figure_targets_for_voice
from episode.rhythm_transform import TransformedGrid
from episode.solver_types import EpisodeKnot

_Q: Fraction = Fraction(1, 4)


def _grid_of(n: int) -> TransformedGrid:
    """A flat n-position grid, one crotchet per position from onset 0. The
    knot_mask marks the two endpoints (its value is irrelevant to
    figure_targets_for_voice, which reads only `positions`; it must merely
    match `positions` in length for the DTO invariant)."""
    positions: tuple[tuple[Fraction, Fraction], ...] = tuple(
        (Fraction(i, 4), _Q) for i in range(n)
    )
    mask: tuple[bool, ...] = tuple(i in (0, n - 1) for i in range(n))
    return TransformedGrid(
        positions=positions, knot_mask=mask, transform_name="original",
    )


def _knots_spanning(n: int) -> list[EpisodeKnot]:
    """A departure knot at position 0 (pl 0) and an arrival at the last
    position (pl +2), so the gap begs a span-2 figure of length n."""
    return [
        EpisodeKnot(onset=Fraction(0, 4), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(n - 1, 4), degree=3, pitch_level=2),
    ]


def check_selection_uses_injected_melodic_table() -> None:
    # Known table: exactly one span-2 figure of length 3 (a step-fill).
    fig = a_figure(name="fake_fill", degrees=(0, 1, 2), max_density="medium")
    src = FakeFigureSource(melodic={2: (fig,)})
    grid: TransformedGrid = _grid_of(3)
    knots: list[EpisodeKnot] = _knots_spanning(3)

    targets, names, _contours, _anti = figure_targets_for_voice(
        knots=knots, grid=grid, harmonic_grid=a_grid(), frame_key="C",
        mode="major", density_pref="medium", phrase_start=0.0, phrase_end=1.0,
        cadence_onset=1.0, bass=False, figures=src,
    )

    # It drew from the INJECTED table: the fake's figure name, and the interior
    # target is the fake figure's middle degree (pl_a + 1 == 1).
    assert names == ["fake_fill"], f"names {names}"
    assert targets[1] == 1, f"interior target {targets[1]!r}"
    # The port was consulted, the module cache was not reached blindly.
    assert src.melodic_calls == 1, f"melodic_figures calls {src.melodic_calls}"


def check_empty_injected_table_leaves_gap_untouched() -> None:
    # FALSIFIABLE REJECT: an EMPTY melodic table. The real YAML vocabulary holds
    # span-2 length-3 figures, so if selection ignored `figures` and reached the
    # module loaders this gap WOULD be shaped and this assert would fail. An
    # empty source must leave every interior target None.
    src = FakeFigureSource(melodic={})
    grid: TransformedGrid = _grid_of(3)
    knots: list[EpisodeKnot] = _knots_spanning(3)

    targets, names, _contours, _anti = figure_targets_for_voice(
        knots=knots, grid=grid, harmonic_grid=a_grid(), frame_key="C",
        mode="major", density_pref="medium", phrase_start=0.0, phrase_end=1.0,
        cadence_onset=1.0, bass=False, figures=src,
    )

    assert names == [], f"no figure should be placed, got {names}"
    assert all(t is None for t in targets), f"gap not untouched: {targets}"
    assert src.melodic_calls == 1, "the injected source must still be consulted"


def check_bass_prefers_injected_bass_table() -> None:
    # Bass voice: the bass table takes precedence. Inject a bass figure the
    # melodic table lacks and assert it was chosen from the bass side.
    bass_fig = a_figure(
        name="fake_bass", degrees=(0, 1, 2), max_density="low",
        durations=(_Q, _Q, _Q),
    )
    src = FakeFigureSource(melodic={}, bass={2: (bass_fig,)})
    grid: TransformedGrid = _grid_of(3)
    knots: list[EpisodeKnot] = _knots_spanning(3)

    _t, names, _c, _a = figure_targets_for_voice(
        knots=knots, grid=grid, harmonic_grid=a_grid(), frame_key="C",
        mode="major", density_pref="low", phrase_start=0.0, phrase_end=1.0,
        cadence_onset=1.0, bass=True, figures=src,
    )

    assert names == ["fake_bass"], f"bass table not preferred: {names}"
    assert src.bass_calls == 1 and src.melodic_calls == 1, (
        f"both tables consulted for bass: {src.bass_calls}/{src.melodic_calls}"
    )
