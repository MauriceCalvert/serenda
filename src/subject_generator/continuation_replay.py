"""Phase 3 helpers: the per-km / per-split rhythm shuffles and the sequential replay.

The rng shuffles here run in the exact order the original single-function generator
used; the parallel solve (``_solve_split``) touches no rng, and the yields happen in
``_replay_split`` last -- so the rng sequence and the yield order are byte-identical.
"""

import random
from collections.abc import Iterator
from fractions import Fraction

from common.domain import ContinuationCandidate, ResolvedBrief
from theory.sg_constants import (FORT_MIN_NOTES, KAD_MIN_NOTES,
                                 MAX_FORT_ORDERINGS)
from subject_generator.objective import KopfmotivCandidate
from theory.rhythm_enumerate import enumerate_rhythm_patterns
from subject_generator.solver import ObjectiveWeights
from subject_generator.continuation_rhythm_splits import (
    _enumerate_fort_kad_splits,
    _extract_km_intervals,
)
from subject_generator.continuation_split_solve import (
    _MAX_KAD_ATTEMPTS,
    _solve_split,
)

# Slots of the mutable stats accumulator threaded through the search.
STAT_FORT_INFEASIBLE: int = 0
STAT_KAD_INFEASIBLE: int = 1
STAT_YIELDED: int = 2


def _search_km(
    km: KopfmotivCandidate,
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rng: random.Random,
    objective_weights: ObjectiveWeights,
    closing_degrees: frozenset[int],
    max_leap_diatonic: int,
    max_span_diatonic: int,
    total_dur: Fraction,
    bl: Fraction,
    per_stratum: int,
    seen_degree_seqs: set[tuple[int, ...]],
    stats: list[int],
) -> Iterator[ContinuationCandidate]:
    """Yield the continuations seeded by one kopfmotiv candidate, split by split."""
    km_dur: Fraction = sum(km.durations, Fraction(0))
    remainder: Fraction = total_dur - km_dur
    assert remainder > Fraction(0), (
        f"KM duration {km_dur} exceeds total {total_dur}"
    )
    # Pitch levels from interval-based enumeration (no wrapping).
    km_pls: list[int] = list(km.pitch_levels)
    km_min_pl: int = min(km_pls)
    km_max_pl: int = max(km_pls)
    km_final_pl: int = km_pls[-1]
    # Enumerate fort + kad rhythm splits for this km's remainder.
    fort_kad_splits: list[tuple[Fraction, Fraction]] = _enumerate_fort_kad_splits(
        remainder=remainder,
        km_dur=km_dur,
        bl=bl,
    )
    rng.shuffle(fort_kad_splits)
    for fort_dur, kad_dur in fort_kad_splits:
        yield from _search_split(
            km=km, brief=brief, harmonic_slots=harmonic_slots, rng=rng,
            objective_weights=objective_weights, closing_degrees=closing_degrees,
            max_leap_diatonic=max_leap_diatonic, max_span_diatonic=max_span_diatonic,
            bl=bl, per_stratum=per_stratum, seen_degree_seqs=seen_degree_seqs,
            stats=stats, km_dur=km_dur, fort_dur=fort_dur, kad_dur=kad_dur,
            km_pls=km_pls, km_min_pl=km_min_pl, km_max_pl=km_max_pl,
            km_final_pl=km_final_pl,
        )


def _search_split(
    km: KopfmotivCandidate,
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rng: random.Random,
    objective_weights: ObjectiveWeights,
    closing_degrees: frozenset[int],
    max_leap_diatonic: int,
    max_span_diatonic: int,
    bl: Fraction,
    per_stratum: int,
    seen_degree_seqs: set[tuple[int, ...]],
    stats: list[int],
    km_dur: Fraction,
    fort_dur: Fraction,
    kad_dur: Fraction,
    km_pls: list[int],
    km_min_pl: int,
    km_max_pl: int,
    km_final_pl: int,
) -> Iterator[ContinuationCandidate]:
    """Enumerate + shuffle the rhythms of one split, solve, then replay the yields."""
    fort_onset: Fraction = km_dur
    fort_rhythms: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=fort_dur,
        metre=brief.metre,
        zone_onset=fort_onset,
        zone="fortspinnung",
        notes_per_bar=brief.notes_per_bar,
        bl=bl,
        max_orderings=MAX_FORT_ORDERINGS,
        min_notes=FORT_MIN_NOTES,
    )
    rng.shuffle(fort_rhythms)
    kad_onset: Fraction = km_dur + fort_dur
    kad_rhythms: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=kad_dur,
        metre=brief.metre,
        zone_onset=kad_onset,
        zone="kadenz",
        notes_per_bar=brief.notes_per_bar,
        bl=bl,
        min_notes=KAD_MIN_NOTES,
    )
    rng.shuffle(kad_rhythms)
    km_intervals: tuple[int, ...] = _extract_km_intervals(
        degrees=km.degrees,
    )
    fort_solutions, kad_solutions, kad_pos = _solve_split(
        fort_rhythms=fort_rhythms,
        kad_rhythms=kad_rhythms,
        brief=brief,
        harmonic_slots=harmonic_slots,
        objective_weights=objective_weights,
        closing_degrees=closing_degrees,
        fort_onset=fort_onset,
        kad_onset=kad_onset,
        km_intervals=km_intervals,
        preceding_degree=km.degrees[-1],
        max_leap_diatonic=max_leap_diatonic,
        max_span_diatonic=max_span_diatonic,
        km_final_pl=km_final_pl,
        km_min_pl=km_min_pl,
        km_max_pl=km_max_pl,
    )
    yield from _replay_split(
        km=km, per_stratum=per_stratum, seen_degree_seqs=seen_degree_seqs,
        stats=stats, km_pls=km_pls, fort_rhythms=fort_rhythms,
        kad_rhythms=kad_rhythms, fort_solutions=fort_solutions,
        kad_solutions=kad_solutions, kad_pos=kad_pos,
    )


def _replay_split(
    km: KopfmotivCandidate,
    per_stratum: int,
    seen_degree_seqs: set[tuple[int, ...]],
    stats: list[int],
    km_pls: list[int],
    fort_rhythms: list[list[Fraction]],
    kad_rhythms: list[list[Fraction]],
    fort_solutions: list[tuple[list[int], list[int]] | None],
    kad_solutions: list[tuple[list[int], list[int]] | None],
    kad_pos: dict[tuple[int, int], int],
) -> Iterator[ContinuationCandidate]:
    """Sequential replay: yields happen in the exact order the serial nest used."""
    stratum_count: int = 0
    for fi, fort_rhythm in enumerate(fort_rhythms):
        if stratum_count >= per_stratum:
            break
        fort_solution: tuple[list[int], list[int]] | None = fort_solutions[fi]
        if fort_solution is None:
            stats[STAT_FORT_INFEASIBLE] += 1
            continue
        fort_result, fort_pls = fort_solution
        kad_attempts: int = 0
        for ki, kad_rhythm in enumerate(kad_rhythms):
            if kad_attempts >= _MAX_KAD_ATTEMPTS:
                break
            kad_attempts += 1
            kad_solution: tuple[list[int], list[int]] | None = (
                kad_solutions[kad_pos[(fi, ki)]]
                if (fi, ki) in kad_pos else None
            )
            if kad_solution is None:
                stats[STAT_KAD_INFEASIBLE] += 1
                continue
            kad_result, kad_pls = kad_solution
            deg_seq: tuple[int, ...] = (
                tuple(km.degrees) + tuple(fort_result) + tuple(kad_result)
            )
            # Reject cross-zone oscillation: d[k] == d[k+2] anywhere
            if any(d1 == d2 for d1, d2 in zip(deg_seq, deg_seq[2:])):
                continue
            if deg_seq in seen_degree_seqs:
                continue
            seen_degree_seqs.add(deg_seq)
            stats[STAT_YIELDED] += 1
            yield ContinuationCandidate(
                km_degrees=km.degrees,
                km_durations=km.durations,
                km_stretto_offset=km.stretto_offset,
                fort_degrees=fort_result,
                kad_degrees=kad_result,
                fort_rhythm=fort_rhythm,
                kad_rhythm=kad_rhythm,
                km_score=km.score,
                pitch_levels=km_pls + fort_pls + kad_pls,
                gesture=km.gesture,
            )
            stratum_count += 1
