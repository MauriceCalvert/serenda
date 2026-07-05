"""Pool-building stages of search_kopfmotiv (M008 split of kopfmotiv.py).

Each helper is a cohesive phase lifted verbatim from the original monolithic
search_kopfmotiv: the diatonic enumeration, the curated-gesture admission, the
pinned-sequence construction and the score-distribution diagnostic. The facade
kopfmotiv.search_kopfmotiv orchestrates them; behaviour is unchanged.
"""

import dataclasses as _dc
import itertools
import logging
from fractions import Fraction

from common.domain import ResolvedBrief
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv_evaluate import _evaluate_candidate
from subject_generator.kopfmotiv_filters import (
    _passes_interest_filters,
    _passes_legality_filters,
)
from subject_generator.kopfmotiv_sequence import _sequence_seeds
from theory.gestures import mode_congruence


_logger: logging.Logger = logging.getLogger(__name__)


def _enumerate_candidates(
    *,
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rhythm_patterns: list[list[Fraction]],
    valid_intervals: list[int],
    note_counts: set[int],
    span_limit: int,
) -> list[KopfmotivCandidate]:
    """Enumerate signed-interval heads; return the legal, scored candidates."""
    all_candidates: list[KopfmotivCandidate] = []

    for n_notes in sorted(note_counts):
        patterns_for_n: list[list[Fraction]] = [
            p for p in rhythm_patterns if len(p) == n_notes
        ]
        n_intervals: int = n_notes - 1

        for interval_seq in itertools.product(valid_intervals, repeat=n_intervals):
            # Derive degrees from intervals.
            degrees: list[int] = [brief.opening_degree]
            for iv in interval_seq:
                degrees.append(((degrees[-1] - 1 + iv) % 7) + 1)
            deg_tuple: tuple[int, ...] = tuple(degrees)

            # Derive pitch levels (cumulative sum of intervals).
            pls: list[int] = [0]
            for iv in interval_seq:
                pls.append(pls[-1] + iv)
            pl_tuple: tuple[int, ...] = tuple(pls)

            if not _passes_legality_filters(degrees=deg_tuple, brief=brief):
                continue
            # The interest heuristics run on enumerated candidates only.
            if not _passes_interest_filters(
                degrees=deg_tuple,
                pitch_levels=pl_tuple,
            ):
                continue
            for pat in patterns_for_n:
                candidate: KopfmotivCandidate | None = _evaluate_candidate(
                    degrees=deg_tuple,
                    pitch_levels=pl_tuple,
                    brief=brief,
                    harmonic_slots=harmonic_slots,
                    pattern=pat,
                    span_limit=span_limit,
                )
                if candidate is not None:
                    all_candidates.append(candidate)
    return all_candidates


def _admit_gesture_seeds(
    *,
    gesture_seeds: list | None,
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    span_limit: int,
    gesture_bias: float,
) -> tuple[list[KopfmotivCandidate], dict[str, float]]:
    """Admit curated gesture seeds past the e/f/g gates; steer-not-dictate.

    Returns the admitted candidates (each carrying gesture_bias and the
    gesture name) and the name -> affect/mode congruence map. No seeds
    yields ([], {}) -- the original no-op path."""
    all_candidates: list[KopfmotivCandidate] = []
    congruence_by_name: dict[str, float] = {}
    if not gesture_seeds:
        return all_candidates, congruence_by_name
    admitted: dict[str, int] = {}
    for seed in gesture_seeds:
        degrees = [brief.opening_degree]
        for iv in seed.intervals:
            degrees.append(((degrees[-1] - 1 + iv) % 7) + 1)
        pls = [0]
        for iv in seed.intervals:
            pls.append(pls[-1] + iv)
        candidate = _evaluate_candidate(
            degrees=tuple(degrees),
            pitch_levels=tuple(pls),
            brief=brief,
            harmonic_slots=harmonic_slots,
            pattern=list(seed.durations),
            span_limit=span_limit,
        )
        if candidate is None:
            continue
        all_candidates.append(_dc.replace(
            candidate,
            score=candidate.score + gesture_bias,
            gesture=seed.name,
        ))
        congruence_by_name[seed.name] = mode_congruence(
            brief.mode, seed.minor_affinity,
        )
        admitted[seed.name] = admitted.get(seed.name, 0) + 1
    _logger.debug(
        "gesture seeds admitted (post e/f/g legality): %s",
        sorted(admitted.items()),
    )
    return all_candidates, congruence_by_name


def _admit_sequence_seeds(
    *,
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rhythm_patterns: list[list[Fraction]],
    span_limit: int,
) -> list[KopfmotivCandidate]:
    """Construct pinned `sequence` heads; return those passing e/f/g."""
    all_candidates: list[KopfmotivCandidate] = []
    if not (brief.archetype_pinned and brief.archetype == "sequence"):
        return all_candidates
    for seq in _sequence_seeds(brief=brief, rhythm_patterns=rhythm_patterns):
        degrees = [brief.opening_degree]
        for iv in seq:
            degrees.append(((degrees[-1] - 1 + iv) % 7) + 1)
        pls = [0]
        for iv in seq:
            pls.append(pls[-1] + iv)
        for pat in rhythm_patterns:
            if len(pat) != len(pls):
                continue
            seq_candidate: KopfmotivCandidate | None = _evaluate_candidate(
                degrees=tuple(degrees),
                pitch_levels=tuple(pls),
                brief=brief,
                harmonic_slots=harmonic_slots,
                pattern=pat,
                span_limit=span_limit,
            )
            if seq_candidate is not None:
                all_candidates.append(seq_candidate)
    return all_candidates
