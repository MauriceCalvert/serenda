"""Head-gesture seed instantiation (theory.gestures split).

The instantiation half of theory.gestures: it turns each brief-compatible
gesture (loaded and validated by theory.gestures_vocab_load) into concrete
(interval-tuple, rhythm) GestureSeeds for the kopfmotiv search. All names
re-export through the theory.gestures facade, so external callers are unchanged.
"""

from __future__ import annotations

import itertools
import logging
import random
from dataclasses import dataclass
from fractions import Fraction

from common.domain import ResolvedBrief
from theory.gestures_vocab_load import load_head_gestures
from theory.rhythm_km_templates import km_zone_admits
from theory.sg_constants import (
    KM_GESTURE_MAX_INSTANTIATIONS,
    KM_LEAP_FLOOR_DIATONIC,
    KM_MAX_NOTES_OFFSET,
    KM_MIN_NOTES,
)

_logger: logging.Logger = logging.getLogger(__name__)

# Minimum duration admitted into kopfmotiv rhythms (the enumerate_km_rhythm_patterns
# default; passed to the SHARED km_zone_admits predicate so the two paths cannot drift).
_KM_MIN_DURATION: Fraction = Fraction(1, 16)


@dataclass(frozen=True)
class GestureSeed:
    """One concrete instantiation of a head gesture: a signed interval
    tuple plus its coupled rhythm, ready for the kopfmotiv gates.

    `minor_affinity` is the fraction of the gesture's MINED occurrences that
    sat in minor-key sources (None for the hand-authored vocabulary, which
    carries no mined habitat). It feeds the affect/mode congruence steer
    (composer_gesture_steering.md 2.3); it never gates."""
    name:           str
    intervals:      tuple[int, ...]
    durations:      tuple[Fraction, ...]
    minor_affinity: float | None = None


def _interval_choices(
    interval_type: str,
    direction: int,
) -> tuple[int, ...]:
    """The signed diatonic intervals one type may realise (yaml header
    rules). Enumerated, not drawn -- the per-gesture cap keeps the
    product bounded and the instantiation deterministic."""
    max_leap: int = KM_LEAP_FLOOR_DIATONIC + 1  # the v8 interval ceiling
    if interval_type == "step":
        return (direction,)
    if interval_type == "skip":
        return (2 * direction,)
    if interval_type == "leap":
        return tuple(
            n * direction for n in range(KM_LEAP_FLOOR_DIATONIC, max_leap + 1)
        )
    if interval_type == "back":
        return (-direction, -2 * direction)
    assert interval_type == "hold", f"unknown interval type {interval_type!r}"
    return (0,)


def _instantiate_gesture(
    name: str,
    per_type: list[tuple[int, ...]],
    durations: tuple[Fraction, ...],
    minor_affinity: float | None,
) -> list[GestureSeed]:
    """Enumerate one gesture's interval combinations into seeds, capped at
    KM_GESTURE_MAX_INSTANTIATIONS (deterministic Cartesian product, same
    order the caller would have appended)."""
    out: list[GestureSeed] = []
    count: int = 0
    for combo in itertools.product(*per_type):
        if count >= KM_GESTURE_MAX_INSTANTIATIONS:
            _logger.debug(
                "gesture %s: instantiation cap %d reached",
                name, KM_GESTURE_MAX_INSTANTIATIONS,
            )
            break
        out.append(GestureSeed(
            name=name,
            intervals=tuple(combo),
            durations=durations,
            minor_affinity=minor_affinity,
        ))
        count += 1
    return out


def gesture_seeds(
    brief: ResolvedBrief,
    total_dur: Fraction,
    length_bars: int,
    bl: Fraction,
    rng: random.Random,
) -> list[GestureSeed]:
    """Instantiate every brief-compatible head gesture into concrete
    kopfmotiv seeds.

    Filters mirror enumerate_km_rhythm_patterns exactly -- a gesture
    rhythm must satisfy the same zone-duration and note-count bounds a
    curated km template must, or the downstream zone machinery would
    assert. Direction comes from force_direction or one draw against
    the affect's ascending_bias (A005: rng in the planner/generator,
    one draw per direction-free gesture, in sorted name order, so the
    stream is deterministic per seed)."""
    min_zone: Fraction = bl / 3
    km_dur_cap: Fraction = (total_dur - min_zone) / 2
    km_min: int = KM_MIN_NOTES
    km_max: int = length_bars + KM_MAX_NOTES_OFFSET
    metre_key: str = f"{brief.metre[0]}/{brief.metre[1]}"

    seeds: list[GestureSeed] = []
    for name in sorted(load_head_gestures()):
        g: dict = load_head_gestures()[name]
        if g["metre_filter"] is not None and metre_key not in g["metre_filter"]:
            continue
        durations: tuple[Fraction, ...] = g["durations"]
        # SHARED predicate (A007): identical zone/note-count/min-duration verdict as
        # the km-template selector, so admit decisions -- and thus the per-admitted
        # rng.random() draw below -- cannot drift from the curated path.
        if not km_zone_admits(
            durations, min_zone=min_zone, km_dur_cap=km_dur_cap,
            km_min=km_min, km_max=km_max, min_duration=_KM_MIN_DURATION,
        ):
            continue
        if g["force_direction"] is not None:
            direction: int = 1 if g["force_direction"] == "ascending" else -1
        else:
            direction = (
                1 if rng.random() < brief.interval_vocabulary.ascending_bias
                else -1
            )
        per_type: list[tuple[int, ...]] = [
            _interval_choices(interval_type=t, direction=direction)
            for t in g["interval_types"]
        ]
        seeds.extend(_instantiate_gesture(
            name=name,
            per_type=per_type,
            durations=durations,
            minor_affinity=g["minor_affinity"],
        ))
    _logger.debug(
        "gesture seeds for %s in %s: %d from %d gestures",
        brief.affect, metre_key, len(seeds),
        len({s.name for s in seeds}),
    )
    return seeds
