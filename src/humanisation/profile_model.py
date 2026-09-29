"""Frozen schema and default instances for humanisation profiles.

The four profile dataclasses (timing, dynamics, articulation, and the
composite HumanisationProfile) plus their default instances, split out of
humanisation.profile for M008. The loader and load_profile in the facade
build these from merged YAML; this module owns only the schema and its
defaults, and is re-exported from humanisation.profile so importers are
unchanged.
"""
from dataclasses import dataclass

from common.constants import KEYSWITCH_VELOCITY, MIDI_DATA_MAX, MIN_PLAYED_VELOCITY
from common.constants_texture import OWNER_SELECTORS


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
    # The PIECE-FINAL ritardando (#0207): the closing bars slow markedly, the way a
    # Baroque performer marks the end (measured on BWV846: the last ~5 bars drop from
    # 76 to 40 bpm, ~0.53x). Distinct from -- and much stronger than -- the gentle
    # per-phrase `rubato_max_decel` breath: applied ONCE, over the last
    # `rubato_final_window_whole` whole-notes of the WHOLE piece (absolute, not
    # per-phrase), easing the tempo to `rubato_final_decel` at the final note. Defaulted
    # (last, so the frozen schema's non-default fields keep their order) so an
    # unspecified profile still closes with a ritardando.
    # 0.75 = a 25% slowing at the close: operator-eartuned 2026-08-23 (0.5 read as "too
    # much, halve strength"; 1 - 0.5 = 0.5 slowdown halved to 0.25 -> decel 0.75).
    rubato_final_decel: float = 0.75        # tempo multiplier at the very last note
    rubato_final_window_whole: float = 4.0  # whole-notes over which the final rit ramps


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
    # The MELODY: the owner selector (`constants_texture.OWNER_SELECTORS`) naming the part the analysis treats
    # as the tune (sings legato, leads, is brought forward). The STYLE's `melody:` key, one for the ensemble,
    # resolved on the piece's formation by the caller (`Formation.select`), never a voice number here
    # (docs/Tier3_Design/nvoice_parts.md S8.1, the parts core's K9b).
    melody: str

    def __post_init__(self) -> None:
        assert self.melody in OWNER_SELECTORS, (
            f"profile {self.name!r}: melody {self.melody!r} is not an owner selector "
            f"{sorted(OWNER_SELECTORS)}; the style's `melody:` names the tune's part by selector, "
            f"never by number -- fix data/humanisation/styles/")
        d: DynamicsProfile = self.dynamics
        assert MIN_PLAYED_VELOCITY <= d.velocity_min <= d.velocity_max <= MIDI_DATA_MAX, (
            f"profile {self.name!r}: velocity range "
            f"[{d.velocity_min}, {d.velocity_max}] must satisfy "
            f"{MIN_PLAYED_VELOCITY} <= min <= max <= {MIDI_DATA_MAX} (velocity "
            f"{KEYSWITCH_VELOCITY} is the keyswitch arm's, reserved); fix data/humanisation"
        )
        a: ArticulationProfile = self.articulation
        assert a.default_gate > 0.0, (
            f"profile {self.name!r}: default_gate {a.default_gate} must be "
            f"> 0; fix the instrument/style YAML"
        )
        # The gate's other factors, bounded where they are read from data: the consort render
        # carries the gate's shaping (articulation.gate_shaping), a ratio of two gates, so every
        # factor must keep a gate positive, and each must mean what its name says.
        assert 0.0 <= a.metric_articulation < 1.0, (
            f"profile {self.name!r}: metric_articulation {a.metric_articulation} must lie in [0, 1): "
            f"a weak beat LIFTS by it (never lengthens), and at 1 the weakest beat's gate is zero; fix the "
            f"instrument/style YAML")
        assert 0.0 < a.phrase_end_gate <= 1.0, (
            f"profile {self.name!r}: phrase_end_gate {a.phrase_end_gate} must lie in (0, 1]: a phrase end "
            f"BREATHES (a shorter note), never holds longer; fix the instrument/style YAML")
        assert a.fast_passage_gate > 0.0 and a.melody_legato > 0.0, (
            f"profile {self.name!r}: fast_passage_gate {a.fast_passage_gate} and melody_legato "
            f"{a.melody_legato} must be > 0 (each multiplies or caps the gate); fix the instrument/style YAML")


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
