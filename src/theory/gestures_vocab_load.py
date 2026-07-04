"""Head-gesture vocabulary loading and validation (theory.gestures split).

The YAML load + defensive validation half of theory.gestures: it reads the
dormant data/subject_gestures/head_gestures.yaml table (23 curated openings that
couple SHAPE to RHYTHM) and normalises each entry into the internal gesture dict
the seed builder consumes. All names re-export through the theory.gestures
facade, so external callers are unchanged.
"""

from __future__ import annotations

import logging
import os
from fractions import Fraction
from pathlib import Path

import yaml

from theory.sg_constants import VALID_DURATIONS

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

_gestures_cache: dict[str, dict] | None = None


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


def load_head_gestures() -> dict[str, dict]:
    """Load and validate the gesture table (defensive: external YAML)."""
    global _gestures_cache
    if _gestures_cache is not None:
        return _gestures_cache
    assert _GESTURES_PATH.exists(), (
        f"head_gestures.yaml not found: {_GESTURES_PATH} -- the Phase S "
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
