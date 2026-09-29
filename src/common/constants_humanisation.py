"""Humanisation-layer and episode-solver constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
deterministic humanisation performance layer (docs/Tier5_Guides/humanisation.md)
plus the tempo vocabulary, and the episode joint-solve / diminution-tiling /
stretto-delay knobs that followed it (#0042, #0050, #0054, #0057).
"""
from fractions import Fraction
from pathlib import Path

from common.constants_root import _ROOT

# ---------------------------------------------------------------------------
# Humanisation performance layer (docs/Tier5_Guides/humanisation.md)
#
# A deterministic expressive-performance pass that runs AFTER composition
# (checker/scorer see the mechanical notes) and shapes only the rendered
# MIDI: micro-timing, velocity, and articulation. The principal tunables
# live in data/humanisation/*.yaml (A003 rules-as-data); these are the
# fixed coefficients of the ported andante models. No RNG (A005): the
# stochastic-drift and touch-variation models were deliberately dropped.
# ---------------------------------------------------------------------------

# Timing is quantised to the MIDI tick grid so onsets stay exact Fractions
# (= TICKS_PER_WHOLE in the writer). Sub-tick precision is inaudible.
HUMANISATION_TICKS_PER_WHOLE: int = 1920

# Global expressive intensity in [0, 1]: a single dial that scales every
# timing shift and every dynamic deviation away from the mechanical
# value. 1.0 is the raw model output (blatant); the default is restrained
# so the shaping reads as a performer breathing, not a special effect.
HUMANISATION_DEFAULT_INTENSITY: float = 0.4

# Default playback tempo (quarter-note beats per minute) when neither the
# genre nor the caller specifies one. A genre may set its own characteristic
# tempo (e.g. a dance), exactly as it sets humanisation_intensity. It is also
# the bpm an UNMARKED affect (tempo_term is None, e.g. an urtext invention)
# falls back to, so an unmarked piece still plays at a playable speed even
# though no tempo word is printed (finding #0065).
DEFAULT_TEMPO_BPM: int = 96

# The tempo WORDS an affect may carry as its tempo *character* (ResolvedBrief.tempo_term, finding
# #0065) and the speed each means: one data file, read through planner.tempo_terms. Its keys ARE the
# closed set of valid words -- brief_resolver validates affect, genre and brief against them. The
# frozenset that stood here, kept in sync with the planner's code table by hand, is gone (2026-09-17).
# ``None`` is not a word: it is the first-class "leave the score unmarked" case, handled outside it.
TEMPO_TERMS_PATH: Path = _ROOT / "data" / "rhetoric" / "tempo_terms.yaml"

# The default performance STYLE (`data/humanisation/styles/<style>.yaml`): humanisation is the standard
# renderer, applied to every composed .mid unless a caller opts out (the .note artifact and the
# checker/scorer always see the mechanical notes). Only the style is the caller's: the INSTRUMENT a part
# is humanised as is its binding row's `profile:` (a consort's, or the default binding's in
# data/formations/_defaults.yaml; nvoice_parts.md S9.3, the parts core's K9b), so no instrument is named here.
HUMANISATION_DEFAULT_STYLE: str = "baroque"

# The humanisation INSTRUMENT profiles, one `<stem>.yaml` each: what a binding row's `profile:` names.
HUMANISATION_PROFILES_DIR: Path = _ROOT / "data" / "humanisation" / "instruments"

# Whole-note units per second scale with tempo: one whole note spans
# 240/bpm seconds, so seconds * bpm / 240 = whole notes. The models emit
# offsets in seconds; this converts them to the onset's whole-note units.
HUMANISATION_SECONDS_PER_WHOLE_NUMERATOR: float = 240.0

# A melodic move of <= this many semitones is "stepwise" (leaps exceed it).
HUMANISATION_STEP_SEMITONES: int = 2

# Metric analysis: weight assigned to grid positions absent from the
# metric_weights.yaml table (a faint off-grid subdivision), and the
# tolerance for matching a position to a grid point.
HUMANISATION_DEFAULT_METRIC_WEIGHT: float = 0.15
HUMANISATION_GRID_EPSILON: float = 0.001

# Agogic accent (ms). Downbeat/peak/syncopation come from the profile;
# these are the fixed extras: a small lean on melodic peaks and arrivals
# after a leap, and the half-window that counts as "at the phrase peak".
HUMANISATION_AGOGIC_MELODIC_EMPHASIS_MS: float = 5.0
HUMANISATION_PHRASE_PEAK_BAND: float = 0.05

# Melodic lead (ms / fractions). Extra lead announcing a phrase start,
# the phrase-start band, and the reduction in fast passages.
HUMANISATION_PHRASE_START_BAND: float = 0.1
HUMANISATION_PHRASE_START_EXTRA_LEAD_MS: float = 5.0
HUMANISATION_FAST_SUBDIVISION: int = 8
HUMANISATION_FAST_LEAD_FACTOR: float = 0.5

# Motor model (ms). Cost of large reaches and the rush on fast repeats.
HUMANISATION_MOTOR_OCTAVE_SEMITONES: int = 12
HUMANISATION_MOTOR_TWO_OCTAVE_SEMITONES: int = 24
HUMANISATION_MOTOR_TWO_OCTAVE_EXTRA_MS: float = 15.0
HUMANISATION_MOTOR_REPEAT_RUSH_MS: float = 5.0

# Phrase dynamics envelope: bell-curve floor -> peak -> end multipliers.
HUMANISATION_ENVELOPE_FLOOR: float = 0.85
HUMANISATION_ENVELOPE_RISE: float = 0.30
HUMANISATION_ENVELOPE_PEAK: float = 1.15
HUMANISATION_ENVELOPE_FALL: float = 0.40

# Harmonic-tension dynamics: interval-class -> tension (0 consonant ..
# 1 harsh), the thresholds that count as audible/dissonant, the velocity
# release on a resolution, the boost on a prepared dissonance, and the
# window in which a preceding note can prepare a dissonance.
HUMANISATION_INTERVAL_TENSION: dict[int, float] = {
    0: 0.0, 1: 0.9, 2: 0.7, 3: 0.2, 4: 0.2, 5: 0.15,
    6: 0.85, 7: 0.0, 8: 0.2, 9: 0.2, 10: 0.7, 11: 0.8,
}
HUMANISATION_UNKNOWN_INTERVAL_TENSION: float = 0.5
HUMANISATION_TENSION_AUDIBLE: float = 0.3
HUMANISATION_TENSION_DISSONANT: float = 0.5
HUMANISATION_RESOLUTION_VELOCITY_DROP: int = 8
HUMANISATION_PREPARED_VELOCITY_BOOST: int = 4
HUMANISATION_PREPARATION_WINDOW_WHOLE: float = 0.5

# Contour dynamics: pitch-height reference and the span over which the
# configured contour range is reached (two octaves).
HUMANISATION_CONTOUR_REFERENCE_PITCH: int = 60
HUMANISATION_CONTOUR_SPAN_SEMITONES: int = 24

# The abstract articulation labels the performance chooses per note (`humanisation.articulation.
# articulation_label`), which an instrument mix fills and a keyswitch map arms:
#   legato     a connected, singing line (the melody);
#   tenuto     a note held to its full length (peaks, cadential arrivals sing);
#   staccato   a short, detached note (fast passage-work);
#   non_legato the default, lightly-detached touch.
# Here, not in the articulation module, because three layers read it: the label chooser, the
# instrument mix (`mix.instrument_mix`) and the per-note record the render carries
# (`humanisation.target.NoteArticulation`) -- constants at minimal scope by reach.
ARTICULATION_LABELS: frozenset[str] = frozenset(
    {"legato", "tenuto", "staccato", "non_legato"})

# Articulation: a note shorter than this (whole notes) is "fast"; the
# fixed gate adjustments for leaps, peaks, and resolutions.
HUMANISATION_FAST_NOTE_WHOLE: float = 0.125
HUMANISATION_LEAP_GATE: float = 0.95
HUMANISATION_PEAK_MIN_GATE: float = 0.95
HUMANISATION_RESOLUTION_MIN_GATE: float = 0.92

# Notes inegales: the ratio must lie strictly inside this open band to be
# applied (<= min disables it; > max is rejected as implausible).
HUMANISATION_INEGALES_MIN_RATIO: float = 1.0
HUMANISATION_INEGALES_MAX_RATIO: float = 3.0

# General onset/duration floors (whole notes).
HUMANISATION_MIN_DURATION_WHOLE: float = 0.01
HUMANISATION_CONSECUTIVE_EPSILON_WHOLE: float = 0.01

# Episode joint pair solve -- soft interior knots (#0054 / #0057). A
# repetition pins every skeleton note as a knot, so a parallel or strong-beat
# dissonance baked into the transposed subject+CS material has no solver
# freedom to escape. The follower's INTERIOR knots are allowed to deviate up
# to EPISODE_SOFT_KNOT_WINDOW diatonic steps from the skeleton pitch, paying
# EPISODE_SOFT_KNOT_PULL per step, so the skeleton stays exact wherever
# counterpoint permits and yields the minimal step only where a hard rule
# (parallel / unprepared strong dissonance) forces it. The pull dominates the
# ordinary soft costs (step/contour/spacing are O(1-30)) so a clean knot never
# drifts to shave a soft point; it is finite so a hard veto always overrides.
EPISODE_SOFT_KNOT_WINDOW: int = 2
EPISODE_SOFT_KNOT_PULL: float = 100.0

# Diminution-figure gap TILING (#0042). A single figure shapes a knot
# gap only when its length equals the gap exactly (figure_select); the
# longest figure in the vocabulary is FIGURE_MAX_LEN positions, so a
# gap longer than that -- the episode's directed free tail is one huge
# two-knot gap -- matches nothing and is left as a bare crotchet
# skeleton. Such a gap is instead TILED: split into segments of about
# FIGURE_TILE_SEG_POSITIONS grid positions each, with interior segment
# boundaries placed on chord tones (soft figure targets, NOT hard
# solver knots, so feasibility is unchanged), and every segment shaped
# by the ordinary per-gap selection. FIGURE_TILE_MIN_GAP is the
# smallest gap worth tiling (two length-3 segments sharing one
# boundary); FIGURE_TILE_SNAP_MAX bounds the diatonic search for a
# chord tone near a boundary's interpolated pitch level.
FIGURE_MAX_LEN: int = 8
FIGURE_TILE_SEG_POSITIONS: int = 5
FIGURE_TILE_MIN_GAP: int = 5
FIGURE_TILE_SNAP_MAX: int = 4

# Episode free-tail figure cadence-gate window (#0042). The directed
# free tail is a passing transition into the next span, NOT a
# cadential close (a real cadence is rendered separately by the cadence
# renderer). The old hardcoded 0.8-1.0 window placed the WHOLE tail in
# the figure cadence zone, gating out every non-cadential diminution
# and leaving the tail a bare skeleton. Treating the tail as its own
# phrase (0.0-1.0) lets its body carry the ordinary figuration while
# the gate still protects the final approach into the seam.
TAIL_FIGURE_PHRASE_START: float = 0.0
TAIL_FIGURE_PHRASE_END: float = 1.0

# Stretto delay re-selection (#0050). When the canonical kopfmotiv-length
# stretto delay would land a subject-vs-subject unprepared strong-beat
# dissonance (or parallel), the entry planner's realised-fault grid
# (entry_planner._stretto_delay_candidates / _best_candidate_for_treatment)
# searches alternative delays -- but only ones that keep a REAL stretto:
# the follower must overlap the leader for at least this fraction of the
# subject span, else the "stretto" degenerates into a near-sequential
# entry and the device is lost. If no clean delay clears this floor, the
# canonical delay stands and the clang remains a D012 warning (better a
# real stretto with a mild, cadence-scoped warning than a hollow one).
STRETTO_MIN_OVERLAP_FRACTION: Fraction = Fraction(1, 2)
