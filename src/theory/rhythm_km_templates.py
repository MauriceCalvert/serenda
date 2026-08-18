"""Curated kopfmotiv rhythm templates + the KM pattern selector. The templates
are a rhythmic CHARACTER catalogue (km_rhythm_templates.yaml), keyed by
archetype; enumeration is deliberately NOT used here (it drowns distinctive
patterns). Split out of the former rhythm_enum.py toward the M008 <=80-SLOC aim.

A head's rhythm is a metre-agnostic PROPORTION (a ratio vector); the authored
templates are one grid instantiation of it. The selector is STARVATION-GATED
(gigue_0136_closure.md S1.4): where the authored catalogue admits >=1 template for
the metre it returns exactly those (byte-identical to the former behaviour); only
where the whole set is empty (e.g. a running head in 6/8) does it down-scale each
ratio onto the metre's grid -- so one `running` character serves 4/4 AND 6/8 with no
per-metre catalogue, while every genre that generates a subject today is unchanged.
"""

import logging
from fractions import Fraction
from pathlib import Path

import yaml

from theory.rhythm_km_ratio import (
    _dedup_in_order,
    _instantiate_on_grid,
    _ratio_of,
)
from theory.sg_constants import (
    KM_MAX_NOTES_OFFSET,
    KM_MIN_NOTES,
    SLOTS_PER_WHOLE_NOTE,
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


def km_template_catalogue() -> dict[str, list[list[Fraction]]]:
    """The curated kopfmotiv rhythm catalogue, whole (archetype -> patterns).

    The public read for consumers that select on their OWN admission rule rather
    than the subject zone geometry below -- the counterpoint head pool draws
    ABSTRACT head rhythms from this catalogue (metre-free: a pattern is admitted
    on its durations alone). Returns the cached parse; callers must not mutate."""
    return _load_km_templates()


def km_zone_admits(
    durations: list[Fraction] | tuple[Fraction, ...],
    *,
    min_zone: Fraction,
    km_dur_cap: Fraction,
    km_min: int,
    km_max: int,
    min_duration: Fraction,
) -> bool:
    """THE single kopfmotiv zone/note-count/min-duration predicate: a head rhythm is
    admissible iff its total lies in [min_zone, km_dur_cap], its note-count in
    [km_min, km_max], and no note is shorter than min_duration.

    Both the curated-template selector below and the mined head-gesture path
    (theory.gestures_seed_build.gesture_seeds) call this, so the two consumers cannot
    drift (A007). The gesture path draws one rng per ADMITTED gesture, so this
    predicate's verdict is load-bearing for the deterministic seed stream -- it must
    stay a byte-exact function of its inputs (no rounding of durations)."""
    pat_dur: Fraction = sum(durations, Fraction(0))
    if pat_dur < min_zone or pat_dur > km_dur_cap:
        return False
    if not km_min <= len(durations) <= km_max:
        return False
    if any(d < min_duration for d in durations):
        return False
    return True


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
    """Return kopfmotiv rhythm patterns for one archetype at this metre/length.

    Templates are rhythmic CHARACTERS from km_rhythm_templates.yaml. Zone geometry:
    every zone (fortspinnung/kopfmotiv/kadenz) >= 1/3 bar, so min_zone = bl/3 and
    km_dur_cap = (total_dur - min_zone)/2.

    STARVATION-GATED metre-relative selection: return the templates whose authored
    durations already fit this metre's zone band (byte-identical to the former
    behaviour); ONLY when that set is empty, down-scale each ratio onto the metre's
    1/SLOTS grid (largest fitting instantiation) -- so a `running` head, whose authored
    templates all sum to 3/4 and overflow a 6/8 subject's 5/8 cap, still yields
    metre-native 6/8 heads instead of the former hard assert. A metre for which no
    ratio fits the grid at all throws loudly (L021: never round, never borrow).

    ``speed`` (operator 2026-07-13): the required note length. When set (e.g. 1/16),
    the head must MOVE at that speed -- short running runs of that note value are
    generated on demand (the prelude spun cell), bypassing both the curated templates
    and the metre-relative down-scaling. None keeps the selection above.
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

    curated: list[list[Fraction]] = _load_km_templates().get(rhythmic_archetype, [])

    # Pass 1 -- authored scale (byte-identical to the former filter). Where the
    # catalogue already serves this metre, nothing changes.
    authored: list[list[Fraction]] = _dedup_in_order([
        pat for pat in curated
        if km_zone_admits(
            pat, min_zone=min_zone, km_dur_cap=km_dur_cap,
            km_min=km_min, km_max=km_max, min_duration=min_duration,
        )
    ])
    if authored:
        _logger.debug(
            "km curated templates for %s: %d accepted (authored scale)",
            rhythmic_archetype, len(authored),
        )
        return authored

    # Pass 2 -- the metre had no authored head; down-scale each ratio onto the grid.
    scaled: list[list[Fraction]] = _dedup_in_order([
        inst for pat in curated
        if (inst := _instantiate_on_grid(
            _ratio_of(pat), min_zone=min_zone, km_dur_cap=km_dur_cap,
            km_min=km_min, km_max=km_max, min_duration=min_duration,
        )) is not None
    ])
    # Belt-and-suspenders: every emitted duration must be a VALID_DURATIONS member
    # (frac_to_tick only asserts a 1/SLOTS multiple, which is weaker).
    for pat in scaled:
        for d in pat:
            assert d in VALID_DURATIONS, (
                f"metre-relative km instantiation emitted {d} not in VALID_DURATIONS "
                f"(archetype {rhythmic_archetype!r}); grid instantiation is broken"
            )
    _logger.debug(
        "km metre-relative instantiation for %s: %d accepted (cap %s)",
        rhythmic_archetype, len(scaled), km_dur_cap,
    )
    assert scaled, (
        f"No km rhythm for archetype {rhythmic_archetype!r} at this metre: the "
        f"authored templates all overflow km_dur_cap={km_dur_cap} and no ratio "
        f"down-scales onto the 1/{SLOTS_PER_WHOLE_NOTE} grid within "
        f"[{min_zone}, {km_dur_cap}] at {km_min}-{km_max} notes. Author a "
        f"shorter-ratio template for this character."
    )
    return scaled
