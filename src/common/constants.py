from fractions import Fraction
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent.parent

# ---------------------------------------------------------------------------
# Piece-level checker (docs/Tier4_Specs/piece_checker.md)
# ---------------------------------------------------------------------------

# Semitone interval classes (mod 12) consonant between two voices.
# The fourth (5) is dissonant in two-voice texture, matching the
# degree-class standard the generators enforce (CONSONANT_INTERVAL_CLASSES
# in subject_generator/sg_constants.py), not the looser exordium ear tool.
PIECE_CONSONANT_SEMITONE_CLASSES: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})

# Perfect interval classes for the parallel-perfects check (D013).
PIECE_PERFECT_SEMITONE_CLASSES: frozenset[int] = frozenset({0, 7})

# Maximum melodic step in semitones (R015 "by step" = major second or less).
PIECE_STEP_MAX_SEMITONES: int = 2

# Minimum duration (whole-note units) for a note to count as a structural
# vertical under R015. A note briefer than an eighth that merely sounds on a
# strong beat is melodic figuration (a passing/turn semiquaver brushing the
# beat), not a harmonic member: it is inaudible as a vertical and must not be
# flagged as an unprepared dissonance. A dissonance is assessed only when BOTH
# sounding notes carry at least this much weight.
PIECE_VERTICAL_MIN_DURATION: Fraction = Fraction(1, 8)

# Spacing ceiling between adjacent voices, in semitones. Two and a
# half octaves: keyboard two-voice writing exceeds two octaves
# transiently, but past this the texture decouples into independent
# monodies (cf. entry_planner S11 at the register level).
PIECE_MAX_SPACING_SEMITONES: int = 30

# Fault vocabulary emitted by check_piece.
PIECE_FAULT_KINDS: frozenset[str] = frozenset({
    "parallel_perfect",       # D013
    "unprepared_dissonance",  # R015
    "range",                  # voice outside instrument range
    "spacing",                # adjacent voices wider than the ceiling
    "section_boundary",       # R016
    "unwarranted_chromatic",  # L007/L010 as amended (OD-1/B2)
    "cross_relation",         # R014 class 4 (v1_3_plan item 6)
    "voice_crossing",         # L004, persistent, outside exemptions
    "exposed_second",         # #0062: weak-beat vertical 2nd, a voice leap-isolated
})

# D012 severity tiers (v1_3_plan item 10, ruled 2026-06-11): the
# criterion-2 gate counts ERRORS only; warnings stay on the
# dashboard. unprepared_dissonance is contextual — an error inside a
# cadence's bars (dissonance preparation is REQUIRED at authentic
# cadences), a warning elsewhere (never apply Fux-strict rules
# uniformly across all phrase positions).
PIECE_FAULT_SEVERITIES: frozenset[str] = frozenset({"error", "warning"})
PIECE_ERROR_KINDS: frozenset[str] = frozenset({
    "parallel_perfect",
    "range",
    "section_boundary",
    "unwarranted_chromatic",
})
PIECE_WARNING_KINDS: frozenset[str] = frozenset({
    "spacing",
    "cross_relation",   # R014 class 4 (v1_3_plan item 6)
    "voice_crossing",   # L004 outside intentional contexts (item 7)
    "exposed_second",   # #0062: never a gate — informs and steers the generators
})

# Voice crossing is a fault only when PERSISTENT: voice 0 sounding
# below voice 1 for at least this fraction of a bar (a passing moment
# of crossing is ordinary two-voice writing).
VOICE_CROSSING_MIN_BAR_FRACTION: Fraction = Fraction(1, 2)

# Bounded coupling for pl-anchored octave assignment (item 7, OD-4):
# a vertical anchor target may pull a voice's opening pitch at most
# this far beyond its own register edges — the relationship holds
# WITHIN the voice's territory instead of overriding it (#0015).
PL_ANCHOR_REGISTER_MARGIN_SEMITONES: int = 7

# Rounding grid for .note CSV offsets (4 decimal places).
NOTE_CSV_DECIMALS: int = 4

# General MIDI program stamped on every channel (v1_2_plan OD-2:
# instrument designation is score notation, S001-compatible). GM
# instrument 7 = harpsichord; program_change values are 0-based.
MIDI_PROGRAM_HARPSICHORD: int = 6

# ---------------------------------------------------------------------------
# HarmonicGrid (v1_2_plan Phase H; docs/Tier4_Specs/harmonic_grid.md)
# ---------------------------------------------------------------------------

HARMONIC_FUNCTIONS: frozenset[str] = frozenset({"T", "PD", "D"})

# Dominant preparation (Phase H item 4): bars of D-prolongation taken
# from episode-owned bars immediately before a full cadence. The final
# close gets the 2-bar prep (V/V then V pedal); intermediate full
# cadences get 1 bar of V.
DOMINANT_PREP_BARS_FINAL: int = 2
DOMINANT_PREP_BARS_INTERMEDIATE: int = 1

# ---------------------------------------------------------------------------
# Seed-aware form (v1_3_plan items 1-2, OD-1 tier 1 / OD-2)
# ---------------------------------------------------------------------------

# Interior cadence budget divisor: max(1, total_bars // this).
# v1_5 OD-B (operator-ruled, fifth-listening input "too many
# cadences"): 14, i.e. 2 interior closes for the 30-33 bar range
# (was 10 -> 3); the lowest-tension arrivals demote to passing
# modulations first.
CADENCE_BUDGET_BARS_PER: int = 14

# Maximum cumulative sequential drift of an episode, in diatonic
# steps: |transposition_interval| * (repetitions - 1) never exceeds
# this. Bach sequences run 2-4 statements and then change fabric;
# the bars beyond the cap are filled by the directed free tail.
# (v1_5 N4: uncapped drift on the longer post-demotion spans dove a
# fifth past the instrument's bottom key.)
EPISODE_DRIFT_CAP_DIATONIC: int = 4

# Tier-2 seed knobs (OD-1: wired but FROZEN at defaults; flip to True
# to audition in the lab — each draw appears in the L1 SeedForm trace
# line when live).
SEED_FORM_VARIES_VOICE_ORDER: bool = False
SEED_FORM_VARIES_EXORDIUM: bool = False

# Salts keeping the planner's independent draws decorrelated from the
# brief resolver's (which uses seed and seed+1) and from each other.
SEED_FORM_BARS_SALT: int = 101
SEED_FORM_JITTER_SALT: int = 211
SEED_FORM_TIER2_SALT: int = 307
SEED_FORM_JOURNEY_SALT: int = 2

# Default concert-pitch range used when no per-voice ranges are given
# (harpsichord sounding range, data/instruments/harpsichord.yaml).
PIECE_DEFAULT_RANGE: tuple[int, int] = (29, 89)

PIECE_VALID_METRE_DENOMINATORS: frozenset[int] = frozenset({2, 4, 8})

# ---------------------------------------------------------------------------
# Cadence renderer (docs/Tier4_Specs/cadence_renderer.md)
# ---------------------------------------------------------------------------

# The cadence stamp formula table (moved here from formal_planner for
# the N6 seam contract: the entry gate renders adjacent cadences ahead).
CADENCE_TEMPLATES_PATH: Path = _ROOT / "data" / "cadences" / "templates.yaml"

# CadenceSpec.cadence_type -> template name in data/cadences/templates.yaml.
# IAC and DC stamp the PAC formula with a pitch adjustment (soprano to
# the mediant / bass to the submediant respectively).
CADENCE_TEMPLATE_FOR_TYPE: dict[str, str] = {
    "PAC": "cadenza_composta",
    "IAC": "cadenza_composta",
    "DC":  "cadenza_composta",
    "HC":  "half_cadence",
}

CADENCE_TYPES: frozenset[str] = frozenset({"PAC", "IAC", "DC", "HC"})
CADENCE_SUSPENSION_TYPES: frozenset[str] = frozenset({"4-3", "7-6", "9-8"})

# Cadence templates whose FIRST bar already opens on the pre-dominant
# (bass degree 4), so they supply their own approach to the dominant.
# Stamping a dominant prep in front of one of these produces the
# V -> IV (or V/V -> IV) retrogression (#0053): the prep deflates into
# the cadence's own pre-dominant. _apply_dominant_prep must NOT stamp a
# prep before a self-prepared cadence. cadenza_trillata opens on the
# tonic then holds the dominant (degree 1 -> 5), so it is NOT
# self-prepared and DOES take the prep (its #0022-tuned shape is
# unaffected). A new template that opens on its pre-dominant must be
# added here so the generator inherits the guard without edits (A001).
CADENCE_TEMPLATES_SELF_PREPARED: frozenset[str] = frozenset({
    "cadenza_composta", "cadenza_doppia",
})

# ---------------------------------------------------------------------------
# Evaluation scorer (v1_plan ruling 7 — dashboard, not gate)
# ---------------------------------------------------------------------------

# Krumhansl-Kessler key profiles (probe-tone ratings), index = pitch
# class relative to the tonic.
KRUMHANSL_MAJOR: tuple[float, ...] = (
    6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88,
)
KRUMHANSL_MINOR: tuple[float, ...] = (
    6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17,
)

# Tension thresholds for PAC template selection (v1.1 item 3c): a
# high-tension intermediate PAC stamps the suspension-laden
# cadenza_doppia; a hot final close stamps the brilliant
# cadenza_trillata. Below the thresholds the plain composta stands.
CADENCE_DOPPIA_MIN_TENSION: float = 0.70
CADENCE_TRILLATA_MIN_TENSION: float = 0.40

# Harmonic-interval quality by semitone class: imperfect consonances
# carry the texture (1.0), perfect consonances are stable but empty
# (0.7), everything else is dissonant (0.0). Strong beats weigh double.
HARMONIC_QUALITY_BY_CLASS: dict[int, float] = {
    0: 0.7, 3: 1.0, 4: 1.0, 7: 0.7, 8: 1.0, 9: 1.0,
}
HARMONIC_STRONG_BEAT_WEIGHT: float = 2.0

# Huron-style smoothness: a melodic move of <= 2 semitones is a step.
SMOOTHNESS_STEP_SEMITONES: int = 2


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
HUMANISATION_DEFAULT_INTENSITY: float = 0.35

# The default performance profile: humanisation is the standard renderer,
# applied to every composed .mid unless a caller opts out (the .note
# artifact and the checker/scorer always see the mechanical notes).
HUMANISATION_DEFAULT_PROFILE: str = "harpsichord/baroque"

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

# Articulation: a note shorter than this (whole notes) is "fast"; the
# fixed gate adjustments for leaps, peaks, and resolutions.
HUMANISATION_FAST_NOTE_WHOLE: float = 0.125
HUMANISATION_LEAP_GATE: float = 0.95
HUMANISATION_PEAK_MIN_GATE: float = 0.95
HUMANISATION_RESOLUTION_MIN_GATE: float = 0.92

# Notes inégales: the ratio must lie strictly inside this open band to be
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
# free tail is a passing transition into the next section, NOT a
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

# ---------------------------------------------------------------------------
# Figuration model — the prelude (docs/Tier3_Design/prelude_probe.md)
# ---------------------------------------------------------------------------

# Probe-1 harmonic spine (§4.4, the fairness fix). A figuration bar's chord
# is drawn from this fixed cadential skeleton, cycled across each span and
# indexed by the bar's position within the span. Goal-directed functional
# The through-composed harmonic engine (progression_planner.py): the prelude
# spine is a DESCENDING CIRCLE OF FIFTHS from the tonic — the canonical
# prelude backbone (WTC model). One full cycle of seven root degrees, each a
# fifth below the last (I IV vii iii vi ii V); the eighth step returns to I.
# This replaces the old (1, 4, 5, 1) bar-loop placeholder, whose four-chord
# ostinato the operator's ear read as "a series of arpeggios, not a prelude"
# (2026-06-22): a loop is not a progression. progression_planner anchors the
# walk on the tonic at both ends so the sequence resolves home before the
# cadence stamp takes over (no V -> IV retrogression into a self-prepared
# cadence's pre-dominant, #0053). Degrees are diatonic in the span's local
# key; chord quality per mode is assigned downstream by _resolve.
DESCENDING_FIFTHS_DEGREE_CYCLE: tuple[int, ...] = (1, 4, 7, 3, 6, 2, 5)

# The broken-chord subdivision: a steady stream of these note values fills
# each figuration bar (an eighth-note moto in 4/4 — flowing figuration, not a
# subject). Whole-note units. Used by the chromatic family (Probe 2) and the
# uniform fallback; the arpeggio family's bar rhythm is FIGURATION_FIGURE_RHYTHM.
FIGURATION_FIGURE_NOTE_VALUE: Fraction = Fraction(1, 8)

# --- prelude_full.md S1/S3: the figure breathes, and changes per section ---
# The arpeggio family's bar rhythms: a VOCABULARY of broken-chord figures in
# MIXED note values, not one uniform pattern. The operator's ear (2026-06-22):
# 6 bars of one rhythm is "just right", 11 bars drags, and the SAME rhythm
# resuming after every cadence — "I was begging for a different rhythm after
# each cadence". So the renderer assigns a different rhythm per section
# (FIGURATION_PHRASE_BARS) keyed off the span index, cycling this vocabulary.
#
# Each entry is (tone_role, duration): tone_role indexes the bar's voiced
# chord-tone stack [anchor, mid, peak] (role 0/1/2). PEAK is the emergent
# melody the renderer threads stepwise across bars. EVERY pattern OPENS on the
# peak (a bright downbeat) and CLOSES on role 0 (the low anchor — re-chosen at
# render time as a chord tone IMPERFECT above the bass), so the bar boundary
# and the span->cadence seam can never be a parallel PERFECT. Durations are
# whole-note units summing to one 4/4 bar; scaled to the bar length.
FIGURATION_FIGURE_RHYTHMS: tuple[tuple[tuple[int, Fraction], ...], ...] = (
    # "flowing" — quavers + semiquavers, a rocking broken chord
    (
        (2, Fraction(1, 8)), (0, Fraction(1, 16)), (1, Fraction(1, 16)),
        (2, Fraction(1, 8)), (1, Fraction(1, 16)), (0, Fraction(1, 16)),
        (0, Fraction(1, 16)), (1, Fraction(1, 16)),
        (2, Fraction(1, 16)), (1, Fraction(1, 16)),
        (2, Fraction(1, 8)), (0, Fraction(1, 8)),
    ),
    # "running" — even semiquavers, a driving moto perpetuo
    (
        (2, Fraction(1, 16)), (1, Fraction(1, 16)), (0, Fraction(1, 16)), (1, Fraction(1, 16)),
        (2, Fraction(1, 16)), (1, Fraction(1, 16)), (0, Fraction(1, 16)), (1, Fraction(1, 16)),
        (2, Fraction(1, 16)), (1, Fraction(1, 16)), (0, Fraction(1, 16)), (1, Fraction(1, 16)),
        (2, Fraction(1, 16)), (1, Fraction(1, 16)), (2, Fraction(1, 16)), (0, Fraction(1, 16)),
    ),
    # "dotted" — dotted-quaver + semiquaver, a lilting gallop
    (
        (2, Fraction(3, 16)), (1, Fraction(1, 16)), (2, Fraction(3, 16)), (1, Fraction(1, 16)),
        (0, Fraction(3, 16)), (1, Fraction(1, 16)), (2, Fraction(3, 16)), (0, Fraction(1, 16)),
    ),
    # "broad" — crotchets + quavers, a calmer, song-like section
    (
        (2, Fraction(1, 4)), (1, Fraction(1, 8)), (0, Fraction(1, 8)),
        (2, Fraction(1, 8)), (1, Fraction(1, 8)), (0, Fraction(1, 4)),
    ),
    # "patter" — a semiquaver flurry that settles into quavers
    (
        (2, Fraction(1, 16)), (1, Fraction(1, 16)), (2, Fraction(1, 16)), (0, Fraction(1, 16)),
        (2, Fraction(1, 8)), (1, Fraction(1, 8)), (2, Fraction(1, 8)), (0, Fraction(1, 8)),
        (2, Fraction(1, 8)), (0, Fraction(1, 8)),
    ),
    # "sigh" — a held melody note in the middle of the bar, lyrical
    (
        (2, Fraction(1, 8)), (1, Fraction(1, 8)), (2, Fraction(1, 4)),
        (1, Fraction(1, 8)), (0, Fraction(1, 8)), (2, Fraction(1, 8)), (0, Fraction(1, 8)),
    ),
    # "rocking" — an even quaver oscillation, peak against the low anchor
    (
        (2, Fraction(1, 8)), (0, Fraction(1, 8)), (1, Fraction(1, 8)), (0, Fraction(1, 8)),
        (2, Fraction(1, 8)), (0, Fraction(1, 8)), (1, Fraction(1, 8)), (0, Fraction(1, 8)),
    ),
    # "snap" — a Lombard short-long (semiquaver on the beat, dotted after)
    (
        (2, Fraction(1, 16)), (0, Fraction(3, 16)), (2, Fraction(1, 16)), (1, Fraction(3, 16)),
        (2, Fraction(1, 16)), (1, Fraction(3, 16)), (2, Fraction(1, 16)), (0, Fraction(3, 16)),
    ),
)

# A section holds one figure rhythm for at most this many bars: a short span
# (the operator's "6 bars, just right") stays one rhythm; a long span (the "11
# bars, nodding off") changes partway. Sections consume rhythms from a
# strictly-increasing cursor so NO rhythm repeats within a piece (operator,
# 2026-06-22) — hence a different rhythm after each cadence, and the vocabulary
# above must hold at least as many patterns as a piece has sections.
FIGURATION_PHRASE_BARS: int = 6

# prelude_full.md S3 (bass redesigned 2026-06-22): the bass is a MELODIC
# WALKING LINE whose RHYTHM varies fast<->slow, driven by HARMONY and CONTOUR
# — NOT a blocky per-section pace ramp (semibreve->minim->crotchet, operator
# "totally wrong: 6 semibreves, a dozen minims, a raft of crotchets") and NOT a
# density-cell heuristic (both rejected). Per bar the bass walks the crotchet
# grid (the accepted S3c melodic pitch logic, _walking_bass); then its rhythm
# is voiced FROM THE LINE ITSELF:
#   - a bar on a DRIVING function (a dominant / pre-dominant, or the last bar
#     before a cadence) RUNS: each crotchet that steps a THIRD to the next is
#     bridged by a passing quaver, so the bar flows in running eighths (a real
#     running passage, the drive through harmonic tension);
#   - a bar on a stable (tonic) function BREATHES: crotchets, and any pitch the
#     line would merely REPEAT is held as one SUSTAINED note (the old quaver-
#     walk stall becomes a breath, never a re-articulation).
# So sustained notes and running passages alternate as the harmony does
# (musically motivated), never a uniform moto and never a section ramp.
FIGURATION_BASS_BEAT_VALUE: Fraction = Fraction(1, 4)   # the walking grid (crotchet)
FIGURATION_BASS_RUN_VALUE: Fraction = Fraction(1, 8)    # the running subdivision (quaver)

# The harmonic functions whose bars RUN; every other bar breathes. The last bar
# before a cadence always runs (the drive to the cadence) whatever its function.
# A static per-piece choice replayed in the executor (A005), never RNG.
FIGURATION_BASS_DRIVE_FUNCTIONS: frozenset[str] = frozenset({"D", "PD"})

# The bar's voiced chord tones, as diatonic offsets above the upper base
# (root, 3rd, 5th, octave, 10th). The emergent-melody PEAK is chosen from the
# upper members (indices 2..4: 5th, octave, 10th) nearest the previous bar's
# peak. The figure's closing/low anchor is the lowest of these tones that is
# IMPERFECT above the bar's bass (computed at render time, since the S2 bass is
# inverted), and the mid is the highest chord tone between the anchor and the
# peak. Capped at the 10th so the figure top stays within
# PIECE_MAX_SPACING_SEMITONES of the bass.
FIGURATION_CHORD_TONE_LADDER: tuple[int, ...] = (0, 2, 4, 7, 9)
FIGURATION_MELODY_PEAK_INDICES: tuple[int, ...] = (2, 3, 4)

# prelude_full.md S2: the bass is a voice-led LINE, not a re-rooted root. Per
# bar the bass takes the chord ROOT or its 3RD (these diatonic offsets above
# the chord root), in any octave, nearest the previous bass note, so it steps
# instead of leaping with the harmony (the alternating root/first-inversion
# sequence bass). The 5th-in-bass (a 6-4 chord) is excluded — it is an
# unstable, special-function sonority, not a free passing bass. The root is
# preferred by FIGURATION_BASS_ROOT_BIAS so the harmony keeps its foundation
# and only inverts to avoid a leap. The figure's closing tone is re-chosen as
# the lowest chord tone IMPERFECT above whatever bass results, so the
# imperfect-endpoint parallel invariant holds for an inverted bass too.
FIGURATION_BASS_INVERSION_OFFSETS: tuple[int, ...] = (0, 2)
FIGURATION_BASS_ROOT_BIAS: int = 3

# Probe-2 figure families (prelude_probe.md §5, the #0070 idiom test). The
# deterministic lock knob `figure_family` (brief/genre field, A005: a static
# per-piece choice replayed in the executor, never RNG in realisation) selects
# which family the figuration renderer realises.
VALID_FIGURE_FAMILIES: frozenset[str] = frozenset({"arpeggio", "chromatic"})
FIGURE_FAMILY_DEFAULT: str = "arpeggio"

# Imitative-model knob vocabularies (the subject/answer geometry the
# imitative composition_model validates from the genre YAML). Kept here per
# the constants law so the imitative strategy and the shared brief_resolver
# read one definition without an import cycle.
VALID_STRETTO: frozenset[str] = frozenset(
    {"none", "optional", "expected", "required"})
VALID_CODETTA: frozenset[str] = frozenset({"none", "optional", "required"})
VALID_ARCHETYPES: frozenset[str] = frozenset(
    {"scalar", "triadic", "chromatic", "compound", "sequence"})
VALID_INVERSION_STEPS: frozenset[int] = frozenset({7, 9, 11})
VALID_ANSWER_INTERVALS: frozenset[int] = frozenset({5, 8})

# L021 advisory warnings the imitative model emits at brief-resolution time
# when the requested subject/stretto geometry is known to over-constrain.
STRETTO_SEQUENCE_WARNING: str = (
    "stretto=required with archetype=sequence: span limit 5st will reject all "
    "sequence heads; consider archetype=scalar or stretto=expected"
)
TRIPLE_INVERSION_WARNING: str = (
    "inversion_distances=[9,11] with stretto=required: combined consonance "
    "check is highly restrictive; expect frequent relaxation"
)

# The chromatic family (§5.2: a REAL chromatic exemplar, not scalar-vs-triadic):
# each strong/landing eighth is a chord tone, each weak eighth is the chromatic
# LOWER NEIGHBOUR of the next chord tone (a semitone below it), resolving up by
# step. Pattern over 8 eighths as (chord-tone diatonic offset above the root,
# is_neighbour): the neighbour of a tone T sounds T-1 semitone. Opens and ends
# on the third (chord tone) so bar seams stay consonant and diatonic.
FIGURATION_CHROMATIC_PATTERN: tuple[tuple[int, bool], ...] = (
    (2, False),  # third  (chord tone, downbeat)
    (4, True),   # fifth-1 (chromatic lower neighbour, weak)
    (4, False),  # fifth  (chord tone, resolution)
    (7, True),   # octave-1 (chromatic lower neighbour, weak)
    (7, False),  # octave (chord tone, beat 3)
    (4, True),   # fifth-1 (chromatic lower neighbour, weak)
    (4, False),  # fifth  (chord tone)
    (2, False),  # third  (chord tone, bar-end landing)
)

# A figural chromatic tone (passing/neighbour) is licit without a harmonic-grid
# warrant only when it is brief — a sustained chromatic note is a harmonic
# member and must be warranted. Whole-note units (an eighth qualifies; a
# half note does not). Amended L010.
FIGURAL_CHROMATIC_MAX_DURATION: Fraction = Fraction(1, 4)

# Register targets (MIDI) for placing each voice's chord root per bar. The
# upper (figuring) voice arpeggiates above; the lower holds the supporting
# bass below (PD-6 figure-over-bass texture). The octave is chosen nearest
# these targets and clamped to the instrument so the whole arpeggio stays on
# the keyboard (deterministic, A005). The gap keeps the upper arpeggio's apex
# within the spacing ceiling of the bass.
FIGURATION_UPPER_TARGET_MIDI: int = 64   # ~E4
FIGURATION_LOWER_TARGET_MIDI: int = 52   # ~E3
