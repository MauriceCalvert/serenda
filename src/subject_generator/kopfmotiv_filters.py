"""Degree/pitch-level admission gates for the Kopfmotiv enumerator.

The legality group (opening degree, max-leap ceiling) and the interest group
(no-repeat, tonic cap, characteristic leap) run on every enumerated candidate
before the rhythm-dependent e/f/g gates in kopfmotiv_evaluate. Split out of
kopfmotiv.py for M008; behaviour unchanged.
"""

from common.domain import ResolvedBrief
from theory.harmony import semitones
from theory.sg_constants import (
    KM_LEAP_FLOOR_DIATONIC,
    KM_TONIC_MAX_COUNT,
)


def _passes_legality_filters(
    degrees: tuple[int, ...],
    brief: ResolvedBrief,
) -> bool:
    """Legality group (always applied to every candidate).

    Structural / physical gates that no candidate may waive:
      - opening degree from the brief
      - max-leap ceiling (instrument physical limit)

    The remaining legality gates -- strong-beat chord membership (e),
    inversion consonance (f), stretto compatibility (g), answer
    derivation -- live in _evaluate_candidate and likewise apply to every
    candidate. Taste preferences (span, direction change, closing chord
    tone) are scored by _score_melodic_quality, not gated here.
    """
    if degrees[0] != brief.opening_degree:
        return False
    if not _check_max_leap(degrees=degrees, brief=brief):
        return False
    return True


def _passes_interest_filters(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    min_characteristic_leaps: int,
) -> bool:
    """Interest group: memorability heuristics for the ENUMERATED pool.

    Three gates keyed by symbolic name (L002): no_repeat (no consecutive
    repeated degrees), tonic_cap (tonic must not dominate the kopfmotiv),
    characteristic_leap (at least one distinctive realised leap). These
    are tuned for machine-enumerated candidates, where a repeated note or
    an all-stepwise opening usually signals a dull candidate. They run on
    enumerated candidates only (#0027): a curated gesture is pre-judged
    interesting by curation, so the affect allow-list -- not these
    heuristics -- decides whether it is admitted.

    ``min_characteristic_leaps`` is STATED by the caller rather than read from
    the tunable, because "a head must leap" is a fugal-SUBJECT premise, not a
    universal one: BWV 863's mined motion-prelude figure spans no interval wider
    than a third, so this gate refuses a real Bach figure outright. The subject
    contract passes the tunable (byte-identical); the figure contract passes 0,
    which makes the predicate vacuous and admits a stepwise cell.
    """
    for i in range(len(degrees) - 1):
        if degrees[i] == degrees[i + 1]:
            return False
    tonic_count: int = sum(1 for d in degrees if d == 1)
    if tonic_count > KM_TONIC_MAX_COUNT:
        return False
    if not _has_characteristic_leap(
        pitch_levels=pitch_levels, minimum=min_characteristic_leaps,
    ):
        return False
    return True


def _check_max_leap(
    degrees: tuple[int, ...],
    brief: ResolvedBrief,
) -> bool:
    """Return True if no interval exceeds the instrument's max leap."""
    n: int = len(degrees)
    if n < 2:
        return True

    ceiling: int = brief.interval_vocabulary.max_leap_semitones

    for i in range(n - 1):
        st_a: int = semitones(degree=degrees[i], mode=brief.mode)
        st_b: int = semitones(degree=degrees[i + 1], mode=brief.mode)
        if abs(st_b - st_a) > ceiling:
            return False

    return True


def _has_characteristic_leap(
    pitch_levels: tuple[int, ...],
    minimum: int,
) -> bool:
    """Return True if at least *minimum* realised intervals are leaps.

    Pitch levels are the canonical representation -- no wrapping. A *minimum* of
    0 is vacuously true: the caller requires no leap (the figure contract).
    """
    count: int = 0

    for i in range(len(pitch_levels) - 1):
        if abs(pitch_levels[i + 1] - pitch_levels[i]) >= KM_LEAP_FLOOR_DIATONIC:
            count += 1

    return count >= minimum
