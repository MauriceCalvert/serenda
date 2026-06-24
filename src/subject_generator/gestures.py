"""Head-gesture instantiation for the kopfmotiv search (Phase S S1).

The dormant data/subject_gestures/head_gestures.yaml vocabulary — 23
curated openings that couple SHAPE to RHYTHM — becomes candidate seeds
for the v8 kopfmotiv search (v1_5 OD-A, route (c) stage S1,
docs/Tier3_Design/subject_gestures.md). Each gesture compatible with
the brief's metre is instantiated into concrete (interval-tuple,
rhythm) seeds; search_kopfmotiv then runs every seed through ALL
existing gates and scoring unchanged (D010: gestures that violate the
hard gates simply fall out of the pool; the v8 enumeration remains
the floor).

Wire-but-zeroed (ruling 3): this module is only invoked when
GESTURE_POOL_BIAS is non-zero, so at the default 0 the generator's
output — including its rng stream — is byte-identical v8.
"""

from __future__ import annotations

import itertools
import logging
import os
import random
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.domain import ResolvedBrief
from subject_generator.sg_constants import (
    KM_GESTURE_MAX_INSTANTIATIONS,
    KM_LEAP_FLOOR_DIATONIC,
    KM_MAX_NOTES_OFFSET,
    KM_MIN_NOTES,
    VALID_DURATIONS,
)

__all__ = [
    "GestureSeed",
    "gesture_seeds",
    "load_head_gestures",
    "mode_congruence",
]


_logger: logging.Logger = logging.getLogger(__name__)

_GESTURES_PATH: Path = Path(
    os.environ.get("SERENDA_HEAD_GESTURES")
    or (Path(__file__).resolve().parents[2]
        / "data" / "subject_gestures" / "head_gestures.yaml")
)

# Interval-type vocabulary (head_gestures.yaml header). `direction` is
# +1 (ascending) or -1 (descending); each type maps to the signed
# diatonic intervals it may realise. leap spans 3..max valid kopfmotiv
# interval (KM_LEAP_FLOOR_DIATONIC + 1, the same ceiling the v8
# enumeration uses), `back` is gap-fill contrary to the direction.
_INTERVAL_TYPES: frozenset[str] = frozenset(
    {"step", "skip", "leap", "back", "hold"}
)

# The cadence templates' dotted-half precedent (L006 exception): the
# gesture vocabulary uses it for the compound openings.
_GESTURE_VALID_DURATIONS: frozenset[Fraction] = (
    VALID_DURATIONS | {Fraction(3, 4)}
)

# Minimum duration admitted into kopfmotiv rhythms (mirrors
# enumerate_km_rhythm_patterns' default).
_KM_MIN_DURATION: Fraction = Fraction(1, 16)

_gestures_cache: dict[str, dict] | None = None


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


def _minor_affinity(gesture: dict) -> float | None:
    """Fraction of a mined gesture's occurrences in minor keys, or None when
    the entry carries no habitat (the hand-authored vocabulary). Defensive:
    the habitat is external (mined-pool) YAML."""
    provenance = gesture.get("provenance")
    if not isinstance(provenance, dict):
        return None
    habitat = provenance.get("habitat")
    if not isinstance(habitat, dict):
        return None
    distribution = habitat.get("mode_distribution")
    if not isinstance(distribution, dict):
        return None
    minor = distribution.get("minor", 0)
    major = distribution.get("major", 0)
    assert (
        isinstance(minor, int) and isinstance(major, int)
        and minor >= 0 and major >= 0
    ), (
        f"mode_distribution must be non-negative ints, got {distribution!r} "
        f"-- fix the mined pool, do not coerce"
    )
    total = minor + major
    if total == 0:
        return None
    return minor / total


def mode_congruence(piece_mode: str, minor_affinity: float | None) -> float:
    """Congruence in [0, 1] between the piece's resolved mode and a gesture's
    mined mode habitat. Returns 0.0 (no steer) when the gesture carries no
    habitat -- the steer only biases gestures whose provenance says where they
    live. A minor-habitat gesture scores high in a minor piece, low in a major
    one. It re-ranks; it never gates (steer-not-dictate, L003)."""
    if minor_affinity is None:
        return 0.0
    assert piece_mode in ("major", "minor"), f"unexpected piece mode {piece_mode!r}"
    return minor_affinity if piece_mode == "minor" else 1.0 - minor_affinity


def load_head_gestures() -> dict[str, dict]:
    """Load and validate the gesture table (defensive: external YAML)."""
    global _gestures_cache
    if _gestures_cache is not None:
        return _gestures_cache
    assert _GESTURES_PATH.exists(), (
        f"head_gestures.yaml not found: {_GESTURES_PATH} — the Phase S "
        f"gesture vocabulary is data; restore the file"
    )
    with _GESTURES_PATH.open(encoding="ascii") as fh:
        raw: object = yaml.safe_load(fh)
    assert isinstance(raw, dict) and raw, (
        f"{_GESTURES_PATH} must be a non-empty mapping of gestures"
    )
    out: dict[str, dict] = {}
    for name, g in raw.items():
        assert isinstance(g, dict), f"gesture {name!r} must be a mapping"
        types: object = g.get("interval_types")
        assert isinstance(types, list) and types, (
            f"gesture {name!r}: interval_types must be a non-empty list"
        )
        assert all(t in _INTERVAL_TYPES for t in types), (
            f"gesture {name!r}: unknown interval type in {types}; "
            f"expected {sorted(_INTERVAL_TYPES)}"
        )
        rhythm_raw: object = g.get("rhythm")
        assert isinstance(rhythm_raw, list) and rhythm_raw, (
            f"gesture {name!r}: rhythm must be a non-empty list"
        )
        assert len(rhythm_raw) == len(types) + 1, (
            f"gesture {name!r}: rhythm has {len(rhythm_raw)} entries for "
            f"{len(types)} intervals (need len(intervals) + 1 notes)"
        )
        durations: tuple[Fraction, ...] = tuple(
            Fraction(d) for d in rhythm_raw
        )
        for d in durations:
            assert d in _GESTURE_VALID_DURATIONS, (
                f"gesture {name!r}: duration {d} not a valid note value "
                f"(L006; dotted half is the only exception)"
            )
        metre_filter: object = g.get("metre_filter")
        assert metre_filter is None or (
            isinstance(metre_filter, list)
            and all(isinstance(m, str) for m in metre_filter)
        ), f"gesture {name!r}: metre_filter must be a list of strings"
        direction: object = g.get("force_direction")
        assert direction in (None, "ascending", "descending"), (
            f"gesture {name!r}: force_direction {direction!r} invalid"
        )
        out[name] = {
            "interval_types": tuple(types),
            "durations": durations,
            "metre_filter": (
                tuple(metre_filter) if metre_filter is not None else None
            ),
            "force_direction": direction,
            "archetype": str(g.get("archetype", "")),
            "minor_affinity": _minor_affinity(g),
        }
    _gestures_cache = out
    return out


def _interval_choices(
    interval_type: str,
    direction: int,
) -> tuple[int, ...]:
    """The signed diatonic intervals one type may realise (yaml header
    rules). Enumerated, not drawn — the per-gesture cap keeps the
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


def gesture_seeds(
    brief: ResolvedBrief,
    total_dur: Fraction,
    length_bars: int,
    bl: Fraction,
    rng: random.Random,
) -> list[GestureSeed]:
    """Instantiate every brief-compatible head gesture into concrete
    kopfmotiv seeds.

    Filters mirror enumerate_km_rhythm_patterns exactly — a gesture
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
        pat_dur: Fraction = sum(durations, Fraction(0))
        if pat_dur < min_zone or pat_dur > km_dur_cap:
            continue
        if not km_min <= len(durations) <= km_max:
            continue
        if any(d < _KM_MIN_DURATION for d in durations):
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
        count: int = 0
        for combo in itertools.product(*per_type):
            if count >= KM_GESTURE_MAX_INSTANTIATIONS:
                _logger.debug(
                    "gesture %s: instantiation cap %d reached",
                    name, KM_GESTURE_MAX_INSTANTIATIONS,
                )
                break
            seeds.append(GestureSeed(
                name=name,
                intervals=tuple(combo),
                durations=durations,
                minor_affinity=g["minor_affinity"],
            ))
            count += 1
    _logger.debug(
        "gesture seeds for %s in %s: %d from %d gestures",
        brief.affect, metre_key, len(seeds),
        len({s.name for s in seeds}),
    )
    return seeds
