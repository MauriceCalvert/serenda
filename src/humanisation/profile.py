"""Humanisation profiles: instrument + style parameter sets, loaded from
data/humanisation/*.yaml.

A profile is a merge of an instrument file (e.g. harpsichord.yaml) and a
style file (e.g. baroque.yaml); style values override the instrument
where both specify a key. External YAML is treated as faulty until
proven otherwise: every field falls back to a defined default, and the
merged result is validated for internal consistency before use.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from common.constants import _ROOT

_DATA_DIR: Path = _ROOT / "data" / "humanisation"


@dataclass(frozen=True)
class TimingProfile:
    melodic_lead_ms: float        # melody arrives early (subtracted)
    agogic_downbeat_ms: float     # downbeat delay
    agogic_peak_ms: float         # phrase-peak delay
    agogic_syncopation_ms: float  # syncopation anticipation (negative)
    rubato_max_accel: float       # max tempo multiplier (unused: see note)
    rubato_max_decel: float       # min tempo multiplier at the cadence
    rubato_peak_position: float   # phrase position of peak tempo
    rubato_cadence_start: float   # phrase position the ritardando begins
    motor_interval_coef: float    # ms per semitone beyond an octave
    # Retained from the source schema but not yet consumed: the O-U drift
    # model is unbuilt, not illegal. Per the 2026-06-22 operator ruling A005
    # bounds the engraved music, not the humanisation performance pass, so a
    # true render-time RNG is permitted here; see plan item C3. Kept so the
    # profile YAML round-trips and the drift model can be wired later without
    # a schema change.
    stochastic_sigma: float
    stochastic_theta: float


@dataclass(frozen=True)
class DynamicsProfile:
    velocity_min: int
    velocity_max: int
    phrase_envelope_strength: float
    phrase_peak_position: float
    metric_weight_range: int
    harmonic_tension_boost: int
    contour_range: int
    voice_balance_melody: int
    voice_balance_thematic: int
    # Retained but not yet consumed (touch model unbuilt; permitted under the
    # 2026-06-22 ruling — see stochastic_* above and plan item C3).
    touch_variation: int


@dataclass(frozen=True)
class ArticulationProfile:
    default_gate: float
    legato_gate: float
    staccato_gate: float
    phrase_end_gate: float
    fast_passage_gate: float
    notes_inegales_ratio: float
    notes_inegales_threshold: float
    # Weak-beat lift: how strongly a note's gate shortens as its metric weight
    # falls (0 = every note detaches identically — uniform, plodding; higher =
    # weak beats lift while strong beats stay full, the dance's bounce).
    metric_articulation: float = 0.0
    # Melodic legato: the melody voice's gate is multiplied by this, so the tune
    # connects and SINGS (warmth) while the accompaniment stays light and crisp.
    # 1.0 = the melody is articulated like everything else (no singing line).
    melody_legato: float = 1.0


@dataclass(frozen=True)
class HumanisationProfile:
    name: str
    timing: TimingProfile
    dynamics: DynamicsProfile
    articulation: ArticulationProfile
    enabled_models: tuple[str, ...]

    def __post_init__(self) -> None:
        d: DynamicsProfile = self.dynamics
        assert 1 <= d.velocity_min <= d.velocity_max <= 127, (
            f"profile {self.name!r}: velocity range "
            f"[{d.velocity_min}, {d.velocity_max}] must satisfy "
            f"1 <= min <= max <= 127; fix data/humanisation"
        )
        a: ArticulationProfile = self.articulation
        assert a.default_gate > 0.0, (
            f"profile {self.name!r}: default_gate {a.default_gate} must be "
            f"> 0; fix the instrument/style YAML"
        )


_DEFAULT_TIMING = TimingProfile(
    melodic_lead_ms=20.0,
    agogic_downbeat_ms=15.0,
    agogic_peak_ms=25.0,
    agogic_syncopation_ms=-20.0,
    rubato_max_accel=1.08,
    rubato_max_decel=0.85,
    rubato_peak_position=0.4,
    rubato_cadence_start=0.85,
    motor_interval_coef=8.0,
    stochastic_sigma=0.008,
    stochastic_theta=0.3,
)

_DEFAULT_DYNAMICS = DynamicsProfile(
    velocity_min=40,
    velocity_max=110,
    phrase_envelope_strength=1.0,
    phrase_peak_position=0.4,
    metric_weight_range=8,
    harmonic_tension_boost=12,
    contour_range=10,
    voice_balance_melody=8,
    voice_balance_thematic=5,
    touch_variation=4,
)

_DEFAULT_ARTICULATION = ArticulationProfile(
    default_gate=0.92,
    legato_gate=1.05,
    staccato_gate=0.60,
    phrase_end_gate=0.85,
    fast_passage_gate=0.88,
    notes_inegales_ratio=0.0,
    notes_inegales_threshold=0.125,
)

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


def _section(merged: dict[str, Any], name: str) -> dict[str, Any]:
    section: Any = merged.get(name, {})
    assert isinstance(section, dict), (
        f"humanisation profile: section {name!r} must be a mapping, got "
        f"{type(section).__name__}"
    )
    return section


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

    A missing file contributes nothing (its keys fall back to defaults);
    at least one of the two must exist, or the call fails loudly rather
    than silently humanising with pure defaults under a misleading name.
    """
    instrument_path: Path = _DATA_DIR / "instruments" / f"{instrument}.yaml"
    style_path: Path = _DATA_DIR / "styles" / f"{style}.yaml"
    instrument_data: dict[str, Any] = _load_yaml(instrument_path)
    style_data: dict[str, Any] = _load_yaml(style_path)
    assert instrument_data or style_data, (
        f"no humanisation profile found: neither {instrument_path} nor "
        f"{style_path} exists"
    )

    merged: dict[str, Any] = _merge(instrument_data, style_data)
    return HumanisationProfile(
        name=f"{instrument}_{style}",
        timing=_timing(_section(merged, "timing")),
        dynamics=_dynamics(_section(merged, "dynamics")),
        articulation=_articulation(_section(merged, "articulation")),
        enabled_models=_enabled(merged),
    )
