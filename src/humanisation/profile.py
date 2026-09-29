"""Humanisation profiles: instrument + style parameter sets, loaded from
data/humanisation/*.yaml.

A profile is a merge of an instrument file (e.g. harpsichord.yaml) and a
style file (e.g. baroque.yaml); style values override the instrument
where both specify a key. External YAML is treated as faulty until
proven otherwise: every shaping field falls back to a defined default, and the
merged result is validated for internal consistency before use. The one key with
no default is the STYLE's `melody:` -- the owner selector of the part that sings
(the parts core's K9b): it lives in the style file only, one for the ensemble, and
is refused when absent there or stated in an instrument file.

Split for M008 into a cohesive sibling, re-exported here so importers are
unchanged:
    - `profile_model` -- the frozen schema dataclasses and their defaults
This module owns the defensive YAML loading and the per-span builders.
"""
from pathlib import Path
from typing import Any

import yaml

from common.constants import _ROOT
from common.constants_texture import OWNER_SELECTORS
from humanisation.profile_model import (  # noqa: F401  (re-exported for callers)
    ArticulationProfile,
    DynamicsProfile,
    HumanisationProfile,
    TimingProfile,
    _DEFAULT_ARTICULATION,
    _DEFAULT_DYNAMICS,
    _DEFAULT_TIMING,
)

_DATA_DIR: Path = _ROOT / "data" / "humanisation"

_VALID_MODELS: frozenset[str] = frozenset({"timing", "dynamics", "articulation"})


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert loaded is None or isinstance(loaded, dict), (
        f"{path}: expected a YAML mapping at the top level, got "
        f"{type(loaded).__name__}"
    )
    return loaded or {}


def _merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Deep-merge override onto base (style over instrument)."""
    result: dict[str, Any] = dict(base)
    for key, value in override.items():
        existing: Any = result.get(key)
        if isinstance(existing, dict) and isinstance(value, dict):
            result[key] = _merge(existing, value)
            continue
        result[key] = value
    return result


def _span(merged: dict[str, Any], name: str) -> dict[str, Any]:
    span: Any = merged.get(name, {})
    assert isinstance(span, dict), (
        f"humanisation profile: span {name!r} must be a mapping, got "
        f"{type(span).__name__}"
    )
    return span


def _timing(data: dict[str, Any]) -> TimingProfile:
    base: TimingProfile = _DEFAULT_TIMING
    return TimingProfile(
        melodic_lead_ms=data.get("melodic_lead_ms", base.melodic_lead_ms),
        agogic_downbeat_ms=data.get("agogic_downbeat_ms", base.agogic_downbeat_ms),
        agogic_peak_ms=data.get("agogic_peak_ms", base.agogic_peak_ms),
        agogic_syncopation_ms=data.get(
            "agogic_syncopation_ms", base.agogic_syncopation_ms),
        rubato_max_accel=data.get("rubato_max_accel", base.rubato_max_accel),
        rubato_max_decel=data.get("rubato_max_decel", base.rubato_max_decel),
        rubato_peak_position=data.get(
            "rubato_peak_position", base.rubato_peak_position),
        rubato_cadence_start=data.get(
            "rubato_cadence_start", base.rubato_cadence_start),
        motor_interval_coef=data.get(
            "motor_interval_coef", base.motor_interval_coef),
        rubato_final_decel=data.get(
            "rubato_final_decel", base.rubato_final_decel),
        rubato_final_window_whole=data.get(
            "rubato_final_window_whole", base.rubato_final_window_whole),
        stochastic_sigma=data.get("stochastic_sigma", base.stochastic_sigma),
        stochastic_theta=data.get("stochastic_theta", base.stochastic_theta),
    )


def _dynamics(data: dict[str, Any]) -> DynamicsProfile:
    base: DynamicsProfile = _DEFAULT_DYNAMICS
    return DynamicsProfile(
        velocity_min=data.get("velocity_min", base.velocity_min),
        velocity_max=data.get("velocity_max", base.velocity_max),
        phrase_envelope_strength=data.get(
            "phrase_envelope_strength", base.phrase_envelope_strength),
        phrase_peak_position=data.get(
            "phrase_peak_position", base.phrase_peak_position),
        metric_weight_range=data.get(
            "metric_weight_range", base.metric_weight_range),
        harmonic_tension_boost=data.get(
            "harmonic_tension_boost", base.harmonic_tension_boost),
        contour_range=data.get("contour_range", base.contour_range),
        voice_balance_melody=data.get(
            "voice_balance_melody", base.voice_balance_melody),
        voice_balance_thematic=data.get(
            "voice_balance_thematic", base.voice_balance_thematic),
        touch_variation=data.get("touch_variation", base.touch_variation),
    )


def _articulation(data: dict[str, Any]) -> ArticulationProfile:
    base: ArticulationProfile = _DEFAULT_ARTICULATION
    return ArticulationProfile(
        default_gate=data.get("default_gate", base.default_gate),
        legato_gate=data.get("legato_gate", base.legato_gate),
        staccato_gate=data.get("staccato_gate", base.staccato_gate),
        phrase_end_gate=data.get("phrase_end_gate", base.phrase_end_gate),
        fast_passage_gate=data.get(
            "fast_passage_gate", base.fast_passage_gate),
        notes_inegales_ratio=data.get(
            "notes_inegales_ratio", base.notes_inegales_ratio),
        notes_inegales_threshold=data.get(
            "notes_inegales_threshold", base.notes_inegales_threshold),
        metric_articulation=data.get(
            "metric_articulation", base.metric_articulation),
        melody_legato=data.get("melody_legato", base.melody_legato),
    )


def _enabled(merged: dict[str, Any]) -> tuple[str, ...]:
    raw: Any = merged.get("enabled_models", list(_VALID_MODELS))
    assert isinstance(raw, list), (
        f"humanisation profile: enabled_models must be a list, got "
        f"{type(raw).__name__}"
    )
    unknown: set[str] = {m for m in raw} - _VALID_MODELS
    assert not unknown, (
        f"humanisation profile: unknown model(s) {sorted(unknown)} in "
        f"enabled_models; valid models are {sorted(_VALID_MODELS)}"
    )
    # Preserve the canonical application order regardless of YAML order.
    return tuple(m for m in ("timing", "dynamics", "articulation") if m in raw)


def load_profile(instrument: str, style: str) -> HumanisationProfile:
    """Load and merge the named instrument and style profiles.

    The STYLE file must exist: it alone states `melody:`, the part that sings
    (the parts core's K9b). A missing INSTRUMENT file contributes nothing (its
    keys fall back to defaults).
    """
    instrument_path: Path = _DATA_DIR / "instruments" / f"{instrument}.yaml"
    style_path: Path = _DATA_DIR / "styles" / f"{style}.yaml"
    assert style_path.is_file(), (
        f"no humanisation style {style!r}: {style_path} does not exist; a style file states `melody:` "
        f"(the part that sings), so it cannot be absent -- name a file in {style_path.parent}")
    instrument_data: dict[str, Any] = _load_yaml(instrument_path)
    style_data: dict[str, Any] = _load_yaml(style_path)

    assert "melody" not in instrument_data, (
        f"{instrument_path}: `melody:` is the STYLE's (one part sings for the whole ensemble, whatever "
        f"instrument each part plays); delete it here and state it in {style_path}")
    assert "melody" in style_data, (
        f"{style_path}: a style must state `melody:`, the owner selector of the part the humaniser treats "
        f"as the melody (one of {sorted(OWNER_SELECTORS)}, resolved on the piece's formation); add it")
    merged: dict[str, Any] = _merge(instrument_data, style_data)
    return HumanisationProfile(
        name=f"{instrument}_{style}",
        timing=_timing(_span(merged, "timing")),
        dynamics=_dynamics(_span(merged, "dynamics")),
        articulation=_articulation(_span(merged, "articulation")),
        enabled_models=_enabled(merged),
        melody=style_data["melody"],
    )
