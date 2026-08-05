"""Choose the home key, exordium, key journey, archetype, and anacrusis.

Extracted verbatim from brief_resolver.resolve (M008 size split): Step 3 (home
key + key paths), the exordium, Step 4 (archetype), the anacrusis, and the
model's brief-time warnings. brief_resolver re-imports resolve_journey.
"""

import random
from dataclasses import dataclass
from fractions import Fraction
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
    archetype_pinned: bool
    anacrusis: Fraction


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
        home_key = random.Random(seed).choice(key_set)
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
    # The exordium recipe is the imitative exposition realiser; a prelude
    # opens cold on figuration (no exposition), so its recipe is never
    # loaded. The model decides (genre_pluralism.md section 11).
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
) -> tuple[str, bool]:
    """Pin the archetype (explicit) or seed-draw it from the model's bias."""
    # Step 4 -- Choose archetype (the subject's interval idiom; inert on the
    # figuration path, where archetype_bias defaulted to ["scalar"]).
    # archetype_pinned (#0101): the kopfmotiv archetype steer fires only on an
    # EXPLICIT pin (A005). A seed draw from archetype_bias is NOT a pin, so a
    # corpus piece (which never carries `archetype` in its brief) leaves the
    # steer dormant and stays byte-identical.
    archetype_pinned: bool = "archetype" in brief
    if archetype_pinned:
        archetype = brief["archetype"]
        if archetype not in VALID_ARCHETYPES:
            raise ValueError(f"archetype {archetype!r} not in VALID_ARCHETYPES")
    else:
        archetype = random.Random(seed + 1).choice(archetype_bias)
    return archetype, archetype_pinned


def _resolve_anacrusis(*, merged: dict, metre: list) -> Fraction:
    """Resolve the entrance-breath anacrusis, clamped to one beat."""
    # Anacrusis (v1.2 Phase R item 6): the entrance breath. Data from
    # genre (brief override allowed); zero = downbeat entrances.
    anacrusis: Fraction = Fraction(str(merged.get("anacrusis", "0")))
    assert anacrusis >= 0, f"anacrusis must be >= 0, got {anacrusis}"
    beat_unit: Fraction = Fraction(1, int(metre[1]))
    assert anacrusis <= beat_unit, (
        f"anacrusis {anacrusis} exceeds one beat ({beat_unit}); an "
        f"entrance delayed past its beat is a placement error, not a "
        f"breath"
    )
    return anacrusis


def resolve_journey(
    *,
    merged: dict,
    brief: dict,
    model: CompositionModel,
    metre: list,
    mode: str,
    key_set: list,
    knobs: ModelKnobs,
    subject_modulates: bool,
) -> JourneyResolution:
    """Resolve Step 3 (keys), the exordium, Step 4 (archetype), and the anacrusis."""
    # Step 3 -- Choose home_key and build subject_key_path.
    seed = int(brief.get("seed", DEFAULT_SEED))
    home_key, mode = _resolve_home_key(
        brief=brief, seed=seed, mode=mode, key_set=key_set,
    )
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
    archetype, archetype_pinned = _resolve_archetype(
        brief=brief, seed=seed, archetype_bias=knobs.archetype_bias,
    )
    anacrusis = _resolve_anacrusis(merged=merged, metre=metre)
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
        archetype_pinned=archetype_pinned,
        anacrusis=anacrusis,
    )
