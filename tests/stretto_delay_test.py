"""Tests for the stretto delay candidate set (#0050).

The render-level grid search in entry_planner._best_candidate_for_treatment
picks the stretto delay whose realised entry adds the fewest faults; this
module pins the candidate set that search ranges over -- canonical first,
real-overlap only.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import STRETTO_MIN_OVERLAP_FRACTION
from planner.entry_planner import _stretto_delay_candidates


METRE: tuple[int, int] = (4, 4)


def _three_bar_subject() -> list[Fraction]:
    # Span 3 whole notes; canonical kopfmotiv-length delay 3/4.
    return [Fraction(1, 4)] * 12


class CheckStrettoDelayCandidates:
    def check_canonical_is_tried_first(self) -> None:
        cands = _stretto_delay_candidates(
            canonical=Fraction(3, 4),
            subject_durations=_three_bar_subject(), metre=METRE,
        )
        assert cands[0] == Fraction(3, 4), cands

    def check_hollow_delays_are_excluded(self) -> None:
        # Span 3 -> max offset = 3 * (1 - 1/2) = 3/2. A delay of 7/4 would
        # leave only a 5/4 overlap (< half the subject): a near-sequential
        # entry, not a stretto. It must NOT appear, at any canonical.
        span: Fraction = sum(_three_bar_subject(), Fraction(0))
        max_off: Fraction = span * (Fraction(1) - STRETTO_MIN_OVERLAP_FRACTION)
        assert max_off == Fraction(3, 2)
        cands = _stretto_delay_candidates(
            canonical=Fraction(3, 4),
            subject_durations=_three_bar_subject(), metre=METRE,
        )
        assert Fraction(7, 4) not in cands, cands
        assert all(o <= max_off for o in cands if o is not None), cands
        assert all(o > Fraction(0) for o in cands if o is not None), cands

    def check_alternatives_ordered_by_nearness(self) -> None:
        cands = _stretto_delay_candidates(
            canonical=Fraction(3, 4),
            subject_durations=_three_bar_subject(), metre=METRE,
        )
        # Canonical, then beat-aligned offsets in (0, 3/2] by |o - 3/4|,
        # ties to the smaller (tighter) offset.
        assert cands == [
            Fraction(3, 4), Fraction(1, 2), Fraction(1),
            Fraction(1, 4), Fraction(5, 4), Fraction(3, 2),
        ], cands

    def check_canonical_never_duplicated(self) -> None:
        cands = _stretto_delay_candidates(
            canonical=Fraction(1, 2),
            subject_durations=_three_bar_subject(), metre=METRE,
        )
        assert cands[0] == Fraction(1, 2)
        assert cands.count(Fraction(1, 2)) == 1, cands

    def check_is_deterministic(self) -> None:
        runs = [
            _stretto_delay_candidates(
                canonical=Fraction(3, 4),
                subject_durations=_three_bar_subject(), metre=METRE,
            )
            for _ in range(3)
        ]
        assert runs[0] == runs[1] == runs[2]
