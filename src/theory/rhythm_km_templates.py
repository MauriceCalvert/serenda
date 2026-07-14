"""Curated kopfmotiv rhythm templates + the KM pattern selector. The templates
are a rhythmic CHARACTER catalogue (km_rhythm_templates.yaml), keyed by
archetype; enumeration is deliberately NOT used here (it drowns distinctive
patterns). Split out of the former rhythm_enum.py toward the M008 <=80-SLOC aim.
"""

import logging
from fractions import Fraction
from pathlib import Path

import yaml

from theory.sg_constants import (
    KM_MAX_NOTES_OFFSET,
    KM_MIN_NOTES,
    VALID_DURATIONS,
)
from common.constants import _ROOT

_logger: logging.Logger = logging.getLogger(__name__)

_KM_TEMPLATES_PATH: Path = _ROOT / "data" / "rhetoric" / "km_rhythm_templates.yaml"
_km_templates_cache: dict[str, list[list[Fraction]]] | None = None


def _load_km_templates() -> dict[str, list[list[Fraction]]]:
    """Load and cache curated kopfmotiv rhythm templates from YAML."""
    global _km_templates_cache
    if _km_templates_cache is not None:
        return _km_templates_cache

    assert _KM_TEMPLATES_PATH.exists(), (
        f"km_rhythm_templates.yaml not found at {_KM_TEMPLATES_PATH}"
    )
    with open(_KM_TEMPLATES_PATH, encoding="utf-8") as fh:
        raw: dict[str, list[list[str]]] = yaml.safe_load(fh)

    assert isinstance(raw, dict), (
        f"km_rhythm_templates.yaml must be a dict, got {type(raw).__name__}"
    )
    result: dict[str, list[list[Fraction]]] = {}
    for archetype, patterns in raw.items():
        assert isinstance(patterns, list), (
            f"km_rhythm_templates[{archetype!r}] must be a list"
        )
        parsed: list[list[Fraction]] = []
        for pat in patterns:
            assert isinstance(pat, list), (
                f"Each pattern in {archetype!r} must be a list of duration strings"
            )
            fracs: list[Fraction] = [Fraction(d) for d in pat]
            for f in fracs:
                assert f in VALID_DURATIONS, (
                    f"Duration {f} in {archetype!r} template not in VALID_DURATIONS"
                )
            parsed.append(fracs)
        result[archetype] = parsed
    _km_templates_cache = result
    return result


def _running_patterns_at_speed(
    *, speed: Fraction, km_min: int, km_max: int, km_dur_cap: Fraction,
) -> list[list[Fraction]]:
    """Short RUNNING kopfmotiv rhythms on demand at the requested note length.

    A uniform run of ``speed``-length notes, from km_min to km_max notes, capped at
    the zone duration -- a SHORT fast cell (a 4-note run of 16ths is a quarter-bar),
    which is what a spun prelude needs (tiled per bar it becomes a running figure).
    The ``speed`` floor deliberately RELAXES the >=1/3-bar zone minimum, which a
    curated head honours but a short moto cell cannot (operator 2026-07-13)."""
    out: list[list[Fraction]] = [
        [speed] * n for n in range(km_min, km_max + 1) if speed * n <= km_dur_cap
    ]
    assert out, (
        f"no running KM at speed {speed} fits {km_min}-{km_max} notes within "
        f"cap {km_dur_cap}; widen km_max or the zone cap")
    return out


def enumerate_km_rhythm_patterns(
    total_dur: Fraction,
    length_bars: int,
    bl: Fraction,
    rhythmic_archetype: str = "running",
    min_duration: Fraction = Fraction(1, 16),
    speed: "Fraction | None" = None,
) -> list[list[Fraction]]:
    """Return kopfmotiv rhythm patterns from curated templates only.

    Templates are loaded from km_rhythm_templates.yaml, keyed by
    rhythmic_archetype.  Each template defines a rhythmic CHARACTER --
    enumeration is not used because it produces anonymous patterns that
    drown out distinctive ones in scoring.

    Zone duration constraints: dur(fort) >= dur(km) >= dur(kad), and every
    zone >= 1/3 bar. This gives km_dur_cap = (total - min_zone) / 2.

    ``speed`` (operator 2026-07-13): the required note length. When set (e.g. 1/16),
    the head must MOVE at that speed -- short running runs of that note value are
    generated on demand (bypassing the curated head templates), so a prelude cell
    spins fast. None keeps the curated-template behaviour byte-identical.
    """
    km_min: int = KM_MIN_NOTES
    km_max: int = length_bars + KM_MAX_NOTES_OFFSET

    min_zone: Fraction = bl / 3
    km_dur_cap: Fraction = (total_dur - min_zone) / 2
    assert km_dur_cap >= min_zone, (
        f"Subject too short for 3 zones: total_dur={total_dur}, "
        f"min_zone={min_zone}, km_dur_cap={km_dur_cap}"
    )
    if speed is not None:
        return _running_patterns_at_speed(
            speed=speed, km_min=km_min, km_max=km_max, km_dur_cap=km_dur_cap)

    seen: set[tuple[Fraction, ...]] = set()
    result: list[list[Fraction]] = []

    templates: dict[str, list[list[Fraction]]] = _load_km_templates()
    curated: list[list[Fraction]] = templates.get(rhythmic_archetype, [])
    for pat in curated:
        pat_dur: Fraction = sum(pat, Fraction(0))
        if pat_dur < min_zone or pat_dur > km_dur_cap:
            continue
        n_notes: int = len(pat)
        if n_notes < km_min or n_notes > km_max:
            continue
        if any(d < min_duration for d in pat):
            continue
        key: tuple[Fraction, ...] = tuple(pat)
        if key not in seen:
            seen.add(key)
            result.append(pat)

    _logger.debug(
        "km curated templates for %s: %d accepted", rhythmic_archetype, len(result),
    )
    assert len(result) > 0, (
        f"No curated km rhythm templates accepted for archetype "
        f"{rhythmic_archetype!r} (km_dur_cap={km_dur_cap}, "
        f"km_notes=[{km_min},{km_max}]). Add templates to "
        f"km_rhythm_templates.yaml."
    )

    return result
