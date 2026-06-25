"""Tests for the diminution-figure selection stage (v1_4 Phase F)."""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from episode.episode_solver import EpisodeKnot, solve_episode_voice
from episode.figure_select import (
    figure_targets_for_voice,
    load_bass_figures,
    load_melodic_figures,
)
from episode.rhythm_transform import TransformedGrid


METRE: tuple[int, int] = (4, 4)


def _slot(
    chord_pcs: frozenset[int],
    root_pc: int,
    raised: frozenset[int] = frozenset(),
) -> HarmonicSlot:
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(4), local_key="C", function="T",
        numeral="I", root_pc=root_pc, chord_pcs=chord_pcs,
        raised_natural_pcs=raised, is_dominant_prep=False,
    )


def _grid_of(durs: list[Fraction], knot_mask: list[bool]) -> TransformedGrid:
    positions: list[tuple[Fraction, Fraction]] = []
    onset: Fraction = Fraction(0)
    for d in durs:
        positions.append((onset, d))
        onset += d
    return TransformedGrid(
        positions=tuple(positions), knot_mask=tuple(knot_mask),
        transform_name="test",
    )


class CheckFigureTables:
    def check_melodic_table_loads_all_intervals(self) -> None:
        table = load_melodic_figures()
        # unison + 7 intervals in both directions = 15 deltas
        assert set(table) == set(range(-7, 8))
        for delta, figs in table.items():
            for f in figs:
                assert f.degrees[0] == 0
                assert f.degrees[-1] == delta

    def check_bass_table_keyed_by_actual_span(self) -> None:
        table = load_bass_figures()
        assert table, "bass table empty"
        for delta, figs in table.items():
            for f in figs:
                assert f.degrees[-1] == delta
                assert f.durations is not None
                assert len(f.durations) == len(f.degrees)


class CheckFigureSelection:
    def check_third_gap_gets_scalar_fill(self) -> None:
        # Knots a third apart with one free position between: the
        # length-3 figures for delta -2 compete; filled_third_down
        # (scalar, weight 0.95) wins at medium density.
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 4)] * 3, knot_mask=[True, False, True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=3, pitch_level=2),
            EpisodeKnot(onset=Fraction(1, 2), degree=1, pitch_level=0),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))
        targets, names, _contours, _anti = figure_targets_for_voice(
            knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
            mode="major", density_pref="medium",
            phrase_start=0.0, phrase_end=0.3, cadence_onset=0.65,
            bass=False,
        )
        # The weighted draw picks among the smooth length-3 figures
        # for delta -2; the scalar fill is the only one, so the draw
        # is forced and the interior target is the passing tone.
        assert names == ["filled_third_down"]
        assert targets == [None, 1, None]

    def check_selection_is_deterministic(self) -> None:
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 4)] * 3, knot_mask=[True, False, True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=3, pitch_level=2),
            EpisodeKnot(onset=Fraction(1, 2), degree=1, pitch_level=0),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))
        results = [
            figure_targets_for_voice(
                knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
                mode="major", density_pref="medium",
                phrase_start=0.0, phrase_end=0.3, cadence_onset=0.65,
                bass=False,
            )
            for _ in range(3)
        ]
        assert results[0] == results[1] == results[2]

    def check_rule_of_three_blocks_third_consecutive(self) -> None:
        # A gap with several equal candidates (the two scalar bass
        # fills at eighths): after two consecutive selections of the
        # drawn figure, the third draw must pick the alternative.
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 8)] * 4,
            knot_mask=[True, False, False, True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=4, pitch_level=3),
            EpisodeKnot(onset=Fraction(3, 8), degree=1, pitch_level=0),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))

        def pick(recent: tuple[str, ...]) -> str:
            _t, names, _contours, _anti = figure_targets_for_voice(
                knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
                mode="major", density_pref="medium",
                phrase_start=0.0, phrase_end=0.3, cadence_onset=0.65,
                bass=True, recent=recent,
            )
            assert names, "no figure selected"
            return names[0]

        first: str = pick(recent=())
        third: str = pick(recent=(first, first))
        assert third != first, (
            f"third consecutive statement of {first!r} not blocked"
        )

    def check_forced_repeat_when_pool_is_singleton(self) -> None:
        # delta -2 at gap length 3 has exactly one melodic candidate;
        # a forced repeat beats leaving the gap shapeless.
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 4)] * 3, knot_mask=[True, False, True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=3, pitch_level=2),
            EpisodeKnot(onset=Fraction(1, 2), degree=1, pitch_level=0),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))
        _t, names, _contours, _anti = figure_targets_for_voice(
            knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
            mode="major", density_pref="medium",
            phrase_start=0.0, phrase_end=0.3, cadence_onset=0.65,
            bass=False,
            recent=("filled_third_down", "filled_third_down"),
        )
        assert names == ["filled_third_down"]

    def check_minor_unsafe_figures_excluded_in_minor(self) -> None:
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 4)] * 3, knot_mask=[True, False, True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=3, pitch_level=2),
            EpisodeKnot(onset=Fraction(1, 2), degree=1, pitch_level=0),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({9, 0, 4}), root_pc=9),
        ))
        _targets, names, _contours, _anti = figure_targets_for_voice(
            knots=knots, grid=grid, harmonic_grid=hg, frame_key="Am",
            mode="minor", density_pref="medium",
            phrase_start=0.0, phrase_end=0.3, cadence_onset=0.65,
            bass=False,
        )
        table = load_melodic_figures()
        unsafe: set[str] = {
            f.name for f in table[-2] if not f.minor_safe
        }
        assert not (set(names) & unsafe)

    def check_bass_voice_prefers_duration_matched_bass_figure(self) -> None:
        # Four eighth-note positions spanning a fourth down: the bass
        # scalar-8th figure matches both span and durations exactly
        # and must beat the melodic candidates.
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 8)] * 4,
            knot_mask=[True, False, False, True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=4, pitch_level=3),
            EpisodeKnot(onset=Fraction(3, 8), degree=1, pitch_level=0),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))
        targets, names, _contours, _anti = figure_targets_for_voice(
            knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
            mode="major", density_pref="medium",
            phrase_start=0.0, phrase_end=0.3, cadence_onset=0.65,
            bass=True,
        )
        # Two scalar bass fills carry matching eighth durations; the
        # weighted draw may take either — both walk the same path.
        assert names[0] in {"bass_scalar_down_8th", "bass_scalar_fourth_down"}
        assert targets == [None, 2, 1, None]


class CheckLongGapTiling:
    """#0042: a gap wider than any single figure is tiled into a
    sequence of chord-tone-bounded figures, not left empty."""

    def check_long_gap_is_tiled_not_left_empty(self) -> None:
        # 14 quaver positions spanning a fifth: no figure is 14 long, so
        # the old exact-fit code left the whole span empty. Tiling fills
        # it with several figures and shapes most interior positions.
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 8)] * 14,
            knot_mask=[True] + [False] * 12 + [True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(13, 8), degree=5, pitch_level=4),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))
        targets, names, _contours, _anti = figure_targets_for_voice(
            knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
            mode="major", density_pref="high",
            phrase_start=0.0, phrase_end=0.5, cadence_onset=0.65,
            bass=False,
        )
        assert len(names) >= 2, f"expected several tiles, got {names}"
        assert sum(1 for t in targets if t is not None) >= 4, targets

    def check_tiling_is_deterministic(self) -> None:
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 8)] * 14,
            knot_mask=[True] + [False] * 12 + [True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(13, 8), degree=5, pitch_level=4),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))
        runs = [
            figure_targets_for_voice(
                knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
                mode="major", density_pref="high",
                phrase_start=0.0, phrase_end=0.5, cadence_onset=0.65,
                bass=False,
            )
            for _ in range(3)
        ]
        assert runs[0] == runs[1] == runs[2]

    def check_short_unfillable_gap_is_not_tiled(self) -> None:
        # A 3-position gap spanning a seventh (delta -6) has no length-3
        # melodic figure for that interval (the table jumps 4 -> 7) AND
        # is below the tiling floor (FIGURE_TILE_MIN_GAP = 5): it must
        # stay empty, not tile. The falsifiable floor -- tiling must not
        # fire here.
        grid: TransformedGrid = _grid_of(
            durs=[Fraction(1, 8)] * 3,
            knot_mask=[True, False, True],
        )
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=7),
            EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
        ]
        hg: HarmonicGrid = HarmonicGrid(slots=(
            _slot(chord_pcs=frozenset({0, 4, 7}), root_pc=0),
        ))
        table = load_melodic_figures()
        assert not any(len(f.degrees) == 3 for f in table.get(-6, ())), (
            "fixture invalid: a length-3 seventh figure now exists"
        )
        targets, names, _contours, _anti = figure_targets_for_voice(
            knots=knots, grid=grid, harmonic_grid=hg, frame_key="C",
            mode="major", density_pref="high",
            phrase_start=0.0, phrase_end=0.3, cadence_onset=0.65,
            bass=False,
        )
        assert names == [], names
        assert all(t is None for t in targets), targets


class CheckSolverFollowsFigure:
    def check_free_position_lands_on_figure_target(self) -> None:
        # One free position between knots a third apart; without a
        # figure the cheapest fill is ambiguous, with the target the
        # solver must take the passing tone.
        rhythm: list[tuple[Fraction, Fraction]] = [
            (Fraction(0), Fraction(1, 4)),
            (Fraction(1, 4), Fraction(1, 4)),
            (Fraction(1, 2), Fraction(1, 4)),
        ]
        knots: list[EpisodeKnot] = [
            EpisodeKnot(onset=Fraction(0), degree=3, pitch_level=2),
            EpisodeKnot(onset=Fraction(1, 2), degree=1, pitch_level=0),
        ]
        result = solve_episode_voice(
            rhythm_grid=rhythm, knots=knots, existing_voice=None,
            pl_low=-5, pl_high=7, opening_degree=1,
            metre=METRE, mode="major",
            figure_targets=[None, 1, None],
        )
        assert result is not None
        assert result.pitch_levels == (2, 1, 0)
