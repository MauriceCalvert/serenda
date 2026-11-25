"""Choose the home key, exordium, key journey, and archetype.

Extracted verbatim from brief_resolver.resolve (M008 size split): Step 3 (home
key + key paths), the exordium, Step 4 (archetype), and the model's brief-time
warnings. brief_resolver re-imports resolve_journey.
"""

import random
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from planner import key_journey_resolver
from composition_model.base import CompositionModel, ModelKnobs
from common.constants import (
    _ROOT,
    SEED_FORM_EXORDIUM_SALT,
    SEED_FORM_VARIES_EXORDIUM,
    VALID_ANSWER_INTERVALS,
    VALID_ARCHETYPES,
)

DEFAULT_SEED: int = 42
EXORDIA_DIR: Path = _ROOT / "data" / "exordia"


@dataclass(frozen=True)
class JourneyResolution:
    """The journey-derived values resolve threads into the ResolvedBrief."""

    seed: int
    home_key: str
    mode: str
    answer_interval: int
    exordium_name: str
    subject_key_path: list
    answer_key_path: list | None
    archetype: str


def home_key_order(*, seed: int, key_set: list[str]) -> Iterator[str]:
    """Draw the affect's keys in seeded order, without revisiting one already drawn."""
    rng = random.Random(seed)
    remaining = list(key_set)
    while remaining:
        key = rng.choice(remaining)
        yield key
        remaining = [candidate for candidate in remaining if candidate != key]


def _resolve_home_key(
    *, brief: dict, seed: int, mode: str, key_set: list,
) -> tuple[str, str]:
    """Resolve the home key (a forced key carries its own mode) and final mode."""
    # Phase 3.1 (composer_gesture_steering.md): a forced home_key carries its
    # OWN mode (a trailing 'm' = minor; no note name ends in 'm'). Resolve mode
    # from it so forcing the opposite mode actually drives the whole chain --
    # the key journey (below), the cadence labels, and the affect/mode gesture
    # steer -- instead of the 'm' being silently dropped and the affect's mode
    # winning. 'auto' (or an omitted home_key) keeps the affect's mode and
    # picks a key from its key_set (which already encodes that mode).
    forced_key = brief.get("home_key")
    if forced_key is not None and forced_key != "auto":
        home_key = forced_key
        mode = "minor" if home_key.strip().endswith("m") else "major"
    else:
        home_key = next(home_key_order(seed=seed, key_set=key_set))
    return home_key, mode


def _resolve_exordium(
    *, merged: dict, brief: dict, seed: int, model: CompositionModel,
) -> str:
    """Resolve the exordium recipe name and prepare it via the model."""
    exordium_name: str = str(merged.get("exordium", "standard_exposition"))
    if SEED_FORM_VARIES_EXORDIUM and "exordium" not in brief:
        # Tier-2 seed knob (OD-1: wired but frozen at default False).
        available: list[str] = sorted(
            p.stem for p in EXORDIA_DIR.glob("*.yaml")
        )
        exordium_name = random.Random(
            seed + SEED_FORM_EXORDIUM_SALT,
        ).choice(available)
    # The exordium recipe is the imitative exposition realiser; only the imitative
    # model loads it. Every other model (the canon Forms, periodic, device_schedule,
    # prelude_arch) opens without an exposition, so its recipe is never loaded. The
    # model decides (registry dispatch, composition_model/_readme.md).
    model.prepare_exordium(exordium_name=exordium_name, exordia_dir=EXORDIA_DIR)
    return exordium_name


def _build_key_paths(
    *,
    merged: dict,
    brief: dict,
    model: CompositionModel,
    mode: str,
    home_key: str,
    answer_interval: int,
    seed: int,
    subject_modulates: bool,
) -> tuple[list, list | None]:
    """Build the subject key path (and the reversed answer path when modulating)."""
    mode_key: str = "major" if mode == "major" else "minor"
    tonic: str = "I" if mode == "major" else "i"
    dominant_label: str = "V" if mode == "major" else "v"

    if "key_journey" in brief:
        # An explicit brief route overrides every model's default plan.
        journey_labels = brief["key_journey"]
    else:
        # Each Form-axis grammar travels its own key journey (the imitative
        # exposition+development route, the figuration tonic-framed arc).
        journey_labels = model.journey_labels(
            merged=merged,
            mode_key=mode_key,
            tonic=tonic,
            dominant_label=dominant_label,
            answer_interval=answer_interval,
            seed=seed,
            scope=merged["scope"],
        )

    subject_key_path = key_journey_resolver.resolve_journey(
        home_key=home_key,
        journey=journey_labels,
    )

    if subject_modulates:
        reversed_labels = list(reversed(journey_labels))
        answer_key_path = key_journey_resolver.resolve_journey(
            home_key=home_key,
            journey=reversed_labels,
        )
    else:
        answer_key_path = None
    return subject_key_path, answer_key_path


def _resolve_archetype(
    *, brief: dict, seed: int, archetype_bias: list,
) -> str:
    """Pin the archetype (explicit) or seed-draw it from the model's bias."""
    # Step 4 -- Choose archetype (the subject's interval idiom; inert on the
    # figuration path, where archetype_bias defaulted to ["scalar"]).
    if "archetype" not in brief:
        return random.Random(seed + 1).choice(archetype_bias)
    archetype: str = brief["archetype"]
    if archetype not in VALID_ARCHETYPES:
        raise ValueError(f"archetype {archetype!r} not in VALID_ARCHETYPES")
    return archetype


def resolve_journey(
    *,
    merged: dict,
    brief: dict,
    model: CompositionModel,
    mode: str,
    key_set: list,
    knobs: ModelKnobs,
    subject_modulates: bool,
) -> JourneyResolution:
    """Resolve Step 3 (keys), the exordium, and Step 4 (archetype)."""
    # Step 3 -- Choose home_key and build subject_key_path.
    seed = int(brief.get("seed", DEFAULT_SEED))
    required_mode = model.required_home_mode
    if required_mode is not None:
        mode = required_mode
        suffix = "m" if mode == "minor" else ""
        key_set = [key.removesuffix("m") + suffix for key in key_set]
    fixed_key = merged.get("fixed_home_key")
    if fixed_key is not None:
        assert brief.get("home_key") in (None, "auto", fixed_key), f"This preset requires {fixed_key} as its home key"
        brief = {**brief, "home_key": fixed_key}
    home_key, mode = _resolve_home_key(
        brief=brief, seed=seed, mode=mode, key_set=key_set,
    )
    assert required_mode is None or mode == required_mode, (
        f"{brief.get('genre', model.name)} requires a {required_mode} home key; got {home_key!r}")
    answer_interval: int = int(merged.get("answer_interval", 5))
    assert answer_interval in VALID_ANSWER_INTERVALS, (
        f"answer_interval must be in {VALID_ANSWER_INTERVALS}, got {answer_interval}"
    )
    exordium_name = _resolve_exordium(
        merged=merged, brief=brief, seed=seed, model=model,
    )
    subject_key_path, answer_key_path = _build_key_paths(
        merged=merged,
        brief=brief,
        model=model,
        mode=mode,
        home_key=home_key,
        answer_interval=answer_interval,
        seed=seed,
        subject_modulates=subject_modulates,
    )
    archetype = _resolve_archetype(
        brief=brief, seed=seed, archetype_bias=knobs.archetype_bias,
    )
    # L021 warnings (before building ResolvedBrief): the model emits any
    # brief-time advisories that speak to its own geometry (imitative
    # stretto/inversion; the figuration model has none).
    model.emit_warnings(merged=merged, stretto=knobs.stretto, archetype=archetype)
    return JourneyResolution(
        seed=seed,
        home_key=home_key,
        mode=mode,
        answer_interval=answer_interval,
        exordium_name=exordium_name,
        subject_key_path=subject_key_path,
        answer_key_path=answer_key_path,
        archetype=archetype,
    )
