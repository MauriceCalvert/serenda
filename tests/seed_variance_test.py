"""Seed-variance fix -- falsifiable tests (seed_must_vary_everything, 2026-07-20).

Every seed must recompose all musical content; the figure-shape / pattern tables the
figuration families draw from ship with the guards that REJECT a malformed entry
(E007), and the variety draw is proven to differ by seed. The figure_variant-0 and
empty-register defaults are proven byte-identical to the pre-variety constants, so a
genre that does not opt in is unchanged.
"""

from fractions import Fraction

import pytest

from common.constants import (
    FIGURATION_CHORD_TONE_LADDER,
    FIGURATION_CHROMATIC_PATTERN,
    FIGURATION_FIGURE_ROLE_WAVE,
    FIGURATION_FIGURE_SHAPES,
    FIGURATION_MELODY_PEAK_INDICES,
    FIGURATION_MELODY_TROUGH_INDICES,
)
from figuration.figuration_chromatic import (
    _CHROMATIC_PATTERNS,
    assert_chromatic_pattern_valid,
)
from figuration.figuration_scalar import _SCALAR_PATTERNS, assert_scalar_pattern_valid


class CheckVariantZeroIsHistorical:
    """figure_variant 0 selects the pre-variety shape verbatim, so a genre that does
    not opt into seed variety is byte-identical to the historical engine."""

    def check_arpeggio_shape_0_matches_the_old_constants(self) -> None:
        shape = FIGURATION_FIGURE_SHAPES[0]
        assert shape.ladder == FIGURATION_CHORD_TONE_LADDER
        assert shape.peak_indices == FIGURATION_MELODY_PEAK_INDICES
        assert shape.trough_indices == FIGURATION_MELODY_TROUGH_INDICES
        assert shape.wave == FIGURATION_FIGURE_ROLE_WAVE

    def check_chromatic_pattern_0_matches_the_old_constant(self) -> None:
        assert _CHROMATIC_PATTERNS[0] == FIGURATION_CHROMATIC_PATTERN

    def check_scalar_pattern_0_is_the_classic_arch(self) -> None:
        assert _SCALAR_PATTERNS[0] == (0, 1, 2, 3, 4, 3, 2, 1)


class CheckFigureShapeContract:
    """Every arpeggio shape stays within the ladder/wave/peak contract."""

    def check_every_shape_is_within_contract(self) -> None:
        for shape in FIGURATION_FIGURE_SHAPES:
            assert shape.ladder and shape.ladder[0] == 0 and max(shape.ladder) <= 9
            assert shape.wave and all(role in (0, 1, 2) for role in shape.wave)
            assert all(0 <= i < len(shape.ladder) for i in shape.peak_indices)
            assert all(0 <= i < len(shape.ladder) for i in shape.trough_indices)


class CheckScalarPatternGuard:
    """The scalar guard accepts the shipped repertoire and REJECTS a malformed
    figure (E007: a validator that never fails proves nothing)."""

    def check_accepts_every_shipped_pattern(self) -> None:
        for pat in _SCALAR_PATTERNS:
            assert_scalar_pattern_valid(pat)   # must not raise

    def check_rejects_non_chord_tone_on_a_strong_index(self) -> None:
        # offset 1 (a 2nd) on index 0 -- a dissonance on the beat over the held root.
        with pytest.raises(AssertionError):
            assert_scalar_pattern_valid((1, 2, 4, 3, 2, 1, 0, 1))

    def check_rejects_a_root_or_fifth_ending(self) -> None:
        # ends on offset 4 (the 5th) -- a perfect with the bass root at the bar-line.
        with pytest.raises(AssertionError):
            assert_scalar_pattern_valid((0, 1, 2, 3, 4, 3, 2, 4))


class CheckChromaticPatternGuard:
    """The chromatic guard accepts the shipped repertoire and REJECTS a malformed
    figure (bad endpoint, non-resolving neighbour, non-chord-tone landing)."""

    def check_accepts_every_shipped_pattern(self) -> None:
        for pat in _CHROMATIC_PATTERNS:
            assert_chromatic_pattern_valid(pat)   # must not raise

    def check_rejects_a_neighbour_that_does_not_resolve_up(self) -> None:
        # the neighbour at index 1 (offset 4) does NOT match the next landing (offset 7),
        # so it would not resolve up by a semitone to a chord tone (L010).
        bad = ((2, False), (4, True), (7, False), (2, False))
        with pytest.raises(AssertionError):
            assert_chromatic_pattern_valid(bad)

    def check_rejects_a_perfect_endpoint(self) -> None:
        # ends on offset 7 (the octave) -- a perfect with the bass root at the bar seam.
        bad = ((2, False), (4, True), (4, False), (7, False))
        with pytest.raises(AssertionError):
            assert_chromatic_pattern_valid(bad)


class CheckVarietyDrawDiffersBySeed:
    """draw_figuration_variety yields a different (cycle, figure_variant, register)
    for different seeds -- the planner-side variety stream is live (A005)."""

    def _variety(self, seed: int):
        import random

        from common.testing.dto_builders import a_scoring
        from planner.figuration_variety import draw_figuration_variety

        rng = random.Random(seed)
        return draw_figuration_variety(
            content_rng=rng, scoring=a_scoring(), lead_voice=0, total_bars=24,
        )

    def check_two_seeds_draw_a_different_identity(self) -> None:
        a = self._variety(1000)
        b = self._variety(2000)
        assert (a.cycle, a.figure_variant, a.contour_carrier.register_targets) != (
            b.cycle, b.figure_variant, b.contour_carrier.register_targets
        )

    def check_register_targets_span_the_whole_piece(self) -> None:
        v = self._variety(1000)
        assert len(v.contour_carrier.register_targets) == 24
