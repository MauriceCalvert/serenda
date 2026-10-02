"""Tests for the stretto delay candidate set (#0050).

The render-level grid search in entry_planner._best_candidate_for_treatment
picks the stretto delay whose realised entry adds the fewest faults; this
module pins the candidate set that search ranges over -- canonical first,
real-overlap only.
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

from common.constants import STRETTO_MIN_OVERLAP_FRACTION
from common.testing.dto_builders import a_pair
from planner.entry_planner import (
    _stretto_delay_candidates,
    certified_stretto_delays,
    stretto_viable,
    treatment_for,
)
from planner.entry_planner_spans import _on_structural_arrival
from planner.exhibition_ledger import build_ledger
from tests.genre_fixture import pile_entries_max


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


class CheckCertifiedStretto:
    """A DCP pair leaves the scalar stretto_offset unset and carries the sweep's
    certified viable offsets instead; those must make stretto viable and seed the
    delay grid, best first (quality, then overlap)."""

    def check_viable_from_certified_list_when_scalar_absent(self) -> None:
        pair = dataclasses.replace(
            a_pair(), stretto_offset=None,
            stretto_offsets=((Fraction(3, 16), 0.81, 0.91),),
        )
        assert stretto_viable(pair)

    def check_not_viable_without_scalar_or_certified_list(self) -> None:
        assert not stretto_viable(a_pair())  # scalar None, list ()

    def check_certified_delays_ranked_by_quality_then_overlap(self) -> None:
        pair = dataclasses.replace(a_pair(), stretto_offsets=(
            (Fraction(1, 4), 0.60, 0.70),
            (Fraction(3, 16), 0.81, 0.91),   # highest quality -> first
            (Fraction(1, 8), 0.90, 0.70),    # ties quality with 1/4, wider overlap
        ))
        assert certified_stretto_delays(pair) == [
            Fraction(3, 16), Fraction(1, 8), Fraction(1, 4),
        ]

    def check_no_certified_delays_without_a_list(self) -> None:
        assert certified_stretto_delays(a_pair()) == []

    def check_pile_entry_exhibits_the_next_mirror_stretto(self) -> None:
        """The far-point pile takes the ledger's pile combinations, in build order."""
        pair = dataclasses.replace(
            a_pair(), stretto_offset=None,
            stretto_offsets=((Fraction(3, 16), 0.81, 0.91), (Fraction(1, 4), 0.60, 0.70)),
        )
        ledger = build_ledger(pair=pair, schedule=None, stretto="required",
            pile_entries_max=pile_entries_max())
        treatment, combination = treatment_for(
            span="development", cause="pile", ledger=ledger, station="far_point_pile",
            on_structural_arrival=False,
        )
        # The best ON-BEAT offset (1/4; 3/16 overhangs off the beat) is reserved for the peroration
        # (ruling 2026-10-02); the pile takes the other.
        assert treatment == "stretto" and combination is not None
        assert combination.offset == Fraction(3, 16)

    def check_arrival_entry_never_takes_a_stretto(self) -> None:
        """A stretto states the subject in BOTH voices, so it has no independent bass to plant a
        structural arrival's chord root: the pile entry that lands on one states plainly."""
        pair = dataclasses.replace(
            a_pair(), stretto_offset=None,
            stretto_offsets=((Fraction(3, 16), 0.81, 0.91), (Fraction(1, 4), 0.60, 0.70)),
        )
        ledger = build_ledger(pair=pair, schedule=None, stretto="required",
            pile_entries_max=pile_entries_max())
        assert treatment_for(
            span="development", cause="pile", ledger=ledger, station="far_point_pile",
            on_structural_arrival=True,
        ) == ("statement", None)

    def check_peroration_takes_the_best_on_beat_self_offset(self) -> None:
        """The peroration is the piece's last word, so it takes the best certified offset -- ranked by
        (quality, overlap), which `certified_stretto_delays` already orders -- among those whose
        overhang lands on a beat (ruling 2026-10-02): 3/16 ranks first but overhangs off the beat."""
        pair = dataclasses.replace(
            a_pair(), stretto_offset=None,
            stretto_offsets=((Fraction(1, 4), 0.60, 0.70), (Fraction(3, 16), 0.81, 0.91)),
        )
        ledger = build_ledger(pair=pair, schedule=None, stretto="required",
            pile_entries_max=pile_entries_max())
        treatment, combination = treatment_for(
            span="peroration", cause="peroration", ledger=ledger, station="peroration",
            on_structural_arrival=False,
        )
        assert treatment == "stretto" and combination is not None
        assert combination.offset == Fraction(1, 4)

    def check_a_pair_without_a_stretto_exhibits_none(self) -> None:
        """`stretto_viable` is False: the ledger holds no self stretto and every station that
        would take one states plainly. The inversion is a separate capability."""
        ledger = build_ledger(pair=a_pair(), schedule=None, stretto="required",
            pile_entries_max=pile_entries_max())
        assert all(c.kind != "stretto" for c in ledger.combinations)
        assert treatment_for(
            span="peroration", cause="peroration", ledger=ledger, station="peroration",
            on_structural_arrival=False,
        ) == ("statement", None)


class CheckStructuralArrivalPredicate:
    """A structural arrival is a key-area start or a cadence bar (the checker's
    arrival set). An entry covering one must not deploy stretto."""

    _JOURNEY: list[tuple[int, str]] = [(1, "C"), (12, "Am"), (21, "Dm"), (30, "C")]

    def check_key_area_start_is_an_arrival(self) -> None:
        assert _on_structural_arrival(
            bar=21, entry_bars=1, key_journey=self._JOURNEY, cadence_bars=set(),
        )

    def check_interior_bar_is_not_an_arrival(self) -> None:
        assert not _on_structural_arrival(
            bar=24, entry_bars=1, key_journey=self._JOURNEY, cadence_bars=set(),
        )

    def check_cadence_bar_is_an_arrival(self) -> None:
        assert _on_structural_arrival(
            bar=34, entry_bars=1, key_journey=self._JOURNEY, cadence_bars={34, 35},
        )

    def check_multibar_entry_covering_an_arrival(self) -> None:
        # A 2-bar entry starting at bar 20 spans bar 21, the Dm key-arrival.
        assert _on_structural_arrival(
            bar=20, entry_bars=2, key_journey=self._JOURNEY, cadence_bars=set(),
        )
