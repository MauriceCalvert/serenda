"""Frozen schema and default instances for humanisation profiles.

The four profile dataclasses (timing, dynamics, articulation, and the
composite HumanisationProfile) plus their default instances, split out of
humanisation.profile for M008. The loader and load_profile in the facade
build these from merged YAML; this module owns only the schema and its
defaults, and is re-exported from humanisation.profile so importers are
unchanged.
"""
from dataclasses import dataclass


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
    # 2026-06-22 ruling -- see stochastic_* above and plan item C3).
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
    # falls (0 = every note detaches identically -- uniform, plodding; higher =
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
