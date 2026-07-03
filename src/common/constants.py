import os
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
# dashboard. unprepared_dissonance is contextual -- an error inside a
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
    "exposed_second",   # #0062: never a gate -- informs and steers the generators
})

# Voice crossing is a fault only when PERSISTENT: voice 0 sounding
# below voice 1 for at least this fraction of a bar (a passing moment
# of crossing is ordinary two-voice writing).
VOICE_CROSSING_MIN_BAR_FRACTION: Fraction = Fraction(1, 2)

# Bounded coupling for pl-anchored octave assignment (item 7, OD-4):
# a vertical anchor target may pull a voice's opening pitch at most
# this far beyond its own register edges -- the relationship holds
# WITHIN the voice's territory instead of overriding it (#0015).
PL_ANCHOR_REGISTER_MARGIN_SEMITONES: int = 7

# Rounding grid for .note CSV offsets (4 decimal places).
NOTE_CSV_DECIMALS: int = 4

# General MIDI program stamped on every channel (v1_2_plan OD-2:
# instrument designation is score notation, S001-compatible). GM
# instrument 7 = harpsichord; program_change values are 0-based.
MIDI_PROGRAM_HARPSICHORD: int = 6

# The maximum value of a 7-bit MIDI data byte (velocity, CC value, note number).
# Normative and shared by the render layer (target descriptors, the control-curve
# realisation, the CC/keyswitch emitter), so it lives here rather than being
# re-stated per module (A007 / tiered-constants ruling).
MIDI_DATA_MAX: int = 127

# ---------------------------------------------------------------------------
# Render mix (docs/Tier4_Specs/render_mix.md) -- the bounds shared by the
# instrument-mix / ensemble loaders AND the lead-timeline resolver, so they
# live here rather than in one module (tiered-constants ruling: a value reached
# by two sites is hoisted to the narrowest scope covering both; loader + resolver
# = common). A fill above 2.0 is an authoring slip, not a 3x overlap; the dB and
# trim bounds keep a faulty ensemble descriptor from driving the duck off a cliff.
MAX_FILL: float = 2.0           # played-length / inter-onset ceiling (a real rest != fill 0)
DUCK_DB_MIN: float = -24.0      # the deepest a duck level ride may pull a voice
LEAD_DB_MAX: float = 6.0        # the highest a lead level may sit
MAX_TRIM: int = 32              # the largest duck attack-bite velocity trim
MAX_RAMP_MS: float = 2000.0     # the longest lead<->duck handoff ramp (ms, tempo-indep)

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
# to audition in the lab -- each draw appears in the L1 SeedForm trace
# line when live).
SEED_FORM_VARIES_VOICE_ORDER: bool = False
SEED_FORM_VARIES_EXORDIUM: bool = False

# Melody-core gate (melody_design.md section 5): when True the periodic model
# renders its soprano with the new goal-directed, head-seeded melody core; when
# False (the default) it runs the legacy gait_renderer, so every genre stays
# byte-identical (the minuet_C_42 byte-identity guard pins the OFF path). The
# env override flips it ON for a lab audition WITHOUT editing the committed
# default -- the design's "flip to True to audition in the lab" -- matching the
# SERENDA_* knob convention; absent the env var the default is False.
PERIODIC_USE_MELODY_CORE: bool = os.environ.get("SERENDA_PERIODIC_MELODY_CORE") == "1"

# Fortspinnung-treatment gate (component_refactor_plan.md Part B, I1): when True
# the periodic model develops its material by REUSING the freed soft-cost
# CounterpointSolver + episode machinery -- it replaces the binary second-half
# body span with a spun-out development episode (a motivic cell sequenced through
# the harmonic grid), rather than restating a fresh gait tune. Fortspinnung is a
# SURFACE relation, not a composition_model (genre_pluralism.md S6): the binary
# spine and its I->V || V->I time-governor are untouched; only the second half's
# surface changes. When False (the default) the periodic path is byte-identical
# (the minuet_C_42 byte-identity guard pins the OFF path -- no extra content_rng
# draw, no episode). Part B is ear-gated, not guard-gated: the env override flips
# it ON for a lab audition WITHOUT editing the committed default, matching the
# SERENDA_* knob convention; absent the env var the default is False.
PERIODIC_USE_FORTSPINNUNG: bool = (
    os.environ.get("SERENDA_PERIODIC_FORTSPINNUNG") == "1"
)

# Melody-core head vocabulary: the MINED per-composer gesture pools the melody
# core opens phrases from (gestures/vocab/<composer>_gestures.yaml), replacing
# the retired hand-authored head_gestures.yaml on the melody-core path. The pool
# is the union of these composers' files; the draw prefers heads whose mined
# habitat matches the piece mode, and chromatic heads are skipped (the core is
# diatonic-only until chromatic-head support lands). "shared" = the cross-
# composer common idiom; "bach"/"handel" = each composer's distinctive heads.
# A lab audition can override the pool WITHOUT editing the committed default
# (mirroring SERENDA_PERIODIC_MELODY_CORE above, matching the SERENDA_* knob
# convention): SERENDA_MELODY_HEAD_COMPOSERS is a comma-separated composer list,
# e.g. SERENDA_MELODY_HEAD_COMPOSERS=handel or =bach,shared. Each name must own a
# mined vocab file (melody_head asserts existence); absent or empty the env var,
# the committed default pool stands.
MELODY_HEAD_COMPOSERS_DEFAULT: tuple[str, ...] = ("bach", "shared")
MELODY_HEAD_COMPOSERS: tuple[str, ...] = tuple(
    c.strip().lower()
    for c in os.environ.get("SERENDA_MELODY_HEAD_COMPOSERS", "").split(",")
    if c.strip()
) or MELODY_HEAD_COMPOSERS_DEFAULT
MELODY_HEAD_VOCAB_DIR: Path = _ROOT / "gestures" / "vocab"

# Salts keeping the planner's independent draws decorrelated from the
# brief resolver's (which uses seed and seed+1) and from each other.
SEED_FORM_BARS_SALT: int = 101
SEED_FORM_JITTER_SALT: int = 211
SEED_FORM_TIER2_SALT: int = 307
SEED_FORM_JOURNEY_SALT: int = 2
SEED_FORM_LEAD_SALT: int = 409  # the woven lead-rotation draw (Phase 4)

# Default concert-pitch range used when no per-voice ranges are given
# (harpsichord sounding range, data/instruments/harpsichord.yaml).
PIECE_DEFAULT_RANGE: tuple[int, int] = (29, 89)

PIECE_VALID_METRE_DENOMINATORS: frozenset[int] = frozenset({2, 4, 8})

# ---------------------------------------------------------------------------
# Cadence renderer (docs/Tier4_Specs/cadence_renderer.md)
# ---------------------------------------------------------------------------

# The instrument registry (the Forces axis, A003). One YAML per instrument;
# the `forces:` genre surface validates its names against this directory and
# the driver loads each named file when scoring (voice_instrument_model.md S3).
INSTRUMENTS_DIR: Path = _ROOT / "data" / "instruments"
# The named-ensemble bundles (render_mix spec section 2): who-plays-what + the
# render mix. A top-level data dir (not under humanisation/) because an ensemble
# crosses the A005 line -- its instrument binding composes, its mix renders.
ENSEMBLES_DIR: Path = _ROOT / "data" / "ensembles"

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
    "PHRYGIAN": "phrygian_cadence",
}

# PHRYGIAN is the minor iv6 -> V half close (finding #0071): a one-bar open
# cadence whose defining gesture is the bass semitone descent (b)6 -> 5.
CADENCE_TYPES: frozenset[str] = frozenset({"PAC", "IAC", "DC", "HC", "PHRYGIAN"})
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
    "cadenza_composta", "cadenza_doppia", "phrygian_cadence", "cadenza_finale",
    "cadenza_piana", "cadenza_grande",
})

# ---------------------------------------------------------------------------
# Evaluation scorer (v1_plan ruling 7 -- dashboard, not gate)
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

# ---------------------------------------------------------------------------
# Canonical cadence policy (finding #0071; docs/Tier3_Design/cadence_notes.md)
# ---------------------------------------------------------------------------
# The slot/strength/type/tells tables are RULES, so they live in data (A003);
# this file owns only the enumeration names, the file path, the seed salt, and
# the two structure->slot tension thresholds.
CADENCE_POLICY_PATH: Path = _ROOT / "data" / "cadences" / "policy.yaml"

# Structural slots a cadence may fill (cadence_policy / policy.yaml keys).
CADENCE_SLOT_FINAL: str = "final"
CADENCE_SLOT_DOUBLE_BAR: str = "double-bar"
CADENCE_SLOT_SECTION_END: str = "section-end"
CADENCE_SLOT_PHRASE_EXTENSION: str = "phrase-extension"
CADENCE_SLOT_PHRASE_ANTECEDENT: str = "phrase-antecedent"
CADENCE_SLOT_CODA: str = "coda"
CADENCE_SLOTS: frozenset[str] = frozenset({
    CADENCE_SLOT_FINAL, CADENCE_SLOT_DOUBLE_BAR, CADENCE_SLOT_SECTION_END,
    CADENCE_SLOT_PHRASE_EXTENSION, CADENCE_SLOT_PHRASE_ANTECEDENT,
    CADENCE_SLOT_CODA,
})

# Cadence strength: inverse to distance from the end (5 = final stop, 1 = none).
CADENCE_STRENGTH_FINAL: int = 5
CADENCE_STRENGTH_MIN: int = 1
CADENCE_STRENGTH_MAX: int = 5

# Ornament SIGNS a composed note may carry (operator ruling 2026-07-03:
# performance signs are COMPOSED, never invented by the writers; "trills are
# either written out or absent -- if they should be there, it's the planner's
# job"). The cadence renderer realises the cadential-trill TELL as a sign
# exactly when the drawn template does not write the trill out in notes.
ORNAMENT_TRILL: str = "trill"
VALID_ORNAMENTS: frozenset[str] = frozenset({ORNAMENT_TRILL})
# Templates whose figuration already WRITES OUT the cadential trill: signing
# those would sound the trill twice.
TRILL_WRITTEN_OUT_TEMPLATES: frozenset[str] = frozenset({"cadenza_trillata"})

# Period "tells" (ornaments) a cadence may carry.
CADENCE_TELL_SUSPENSION_4_3: str = "suspension-4-3"
CADENCE_TELL_TRILL: str = "cadential-trill"
CADENCE_TELL_HEMIOLA: str = "hemiola"

# structure -> slot tension thresholds (assign_slot). At/above PEAK an interior
# arrival refuses to close (phrase-extension -> deceptive); below OPEN it stays
# open (phrase-antecedent -> half / phrygian); between, it closes authentically
# (section-end -> PAC / IAC). PEAK reuses the historical DC trigger (v1.3 item 9).
CADENCE_PEAK_TENSION: float = 0.75
CADENCE_OPEN_TENSION: float = 0.35

# Salt for the per-cadence variant draw (A005: RNG in the planner). Distinct
# from the form salts so the cadence stream is decorrelated from bars/jitter.
SEED_CADENCE_VARIANT_SALT: int = 419

# Salt for the surface-content variant draw (A005: RNG in the planner) -- the
# stream that varies a model's body surface by seed. Today the periodic model's
# gait melody (a different minuet per seed, same key); decorrelated from the
# form and cadence streams by its own salt.
SEED_CONTENT_VARIANT_SALT: int = 523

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

# Default playback tempo (quarter-note beats per minute) when neither the
# genre nor the caller specifies one. A genre may set its own characteristic
# tempo (e.g. a dance), exactly as it sets humanisation_intensity. It is also
# the bpm an UNMARKED affect (tempo_term is None, e.g. an urtext invention)
# falls back to, so an unmarked piece still plays at a playable speed even
# though no tempo word is printed (finding #0065).
DEFAULT_TEMPO_BPM: int = 96

# The closed set of Italian tempo terms an affect may carry as its tempo
# *character* (ResolvedBrief.tempo_term, finding #0065). Normative and
# cross-module: brief_resolver validates the affect YAML against it (faulty
# external data is rejected at resolve time, not deep in the planner), and the
# planner's term->bpm ladder is keyed by the same words. ``None`` is NOT a
# member -- it is the first-class "leave the score unmarked" case, handled
# outside this set. Keep in sync with planner.tempo._TERM_BASE_BPM.
VALID_TEMPO_TERMS: frozenset[str] = frozenset({
    "Grave", "Largo", "Larghetto", "Adagio", "Andante", "Maestoso",
    "Moderato", "Allegretto", "Allegro", "Vivace", "Presto",
})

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
# Figuration model -- the prelude (docs/Tier3_Design/prelude_probe.md)
# ---------------------------------------------------------------------------

# Probe-1 harmonic spine (S4.4, the fairness fix). A figuration bar's chord
# is drawn from this fixed cadential skeleton, cycled across each span and
# indexed by the bar's position within the span. Goal-directed functional
# The through-composed harmonic engine (progression_planner.py): the prelude
# spine is a DESCENDING CIRCLE OF FIFTHS from the tonic -- the canonical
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

# Minuet harmonic-progression repertoire (M2 follow-up, harmonic-variety lever):
# the periodic model draws ONE of these root-degree cycles per piece (A005,
# planner-seeded) so two minuets in the same key differ in HARMONY, not only in
# the melodic surface. Each is fitted to the span length and tonic-resolved at
# the close by plan_figuration_progression (penultimate V, final I), so every
# variant hands cleanly to the cadence; the differing flavour lives in the
# phrase interior. The first entry is the canonical descending-fifths cycle (the
# pre-variety default). Only cycles that render fault-clean across the key/seed
# sweep belong here -- the repertoire is "progressions the two-part gait realises
# clean", not every conceivable degree string.
GAIT_PROGRESSION_CYCLES: tuple[tuple[int, ...], ...] = (
    (1, 4, 7, 3, 6, 2, 5),  # descending fifths -- the circular, learned default
    (1, 5, 6, 4, 2, 5),     # I V vi IV ii V -- galant, a deceptive lean early
    (1, 2, 3, 4, 5, 6),     # ascending step -- a rising harmonic line
    (1, 4, 1, 4, 2, 5),     # I IV I IV ii V -- subdominant rocking, plagal colour
    (1, 6, 4, 2, 7, 5),     # I vi IV ii vii V -- a softer submediant opening
)

# The broken-chord subdivision: a steady stream of these note values fills
# each figuration bar (an eighth-note moto in 4/4 -- flowing figuration, not a
# subject). Whole-note units. Used by the chromatic family (Probe 2) and the
# uniform fallback; the arpeggio family's bar rhythm is FIGURATION_FIGURE_RHYTHM.
FIGURATION_FIGURE_NOTE_VALUE: Fraction = Fraction(1, 8)

# --- finding #0073: COMPUTED figuration rhythm (retires the rhythm tables) ---
# Both figuration voices' rhythms are COMPUTED per bar from a musical budget and
# realised through rhythm_enum.enumerate_rhythm_patterns (the SAME partition
# engine the subject generator uses -- A002, A007), NOT chosen from a predefined
# bar-pattern table. The retired FIGURATION_FIGURE_RHYTHMS (8 hand-authored
# soprano bar rhythms) and the blocky bass-rhythm constants were a D005
# violation: "compute patterns from budget, don't predefine variants" (operator,
# 2026-06-22/23). See figuration/rhythm_budget.py and finding #0073.
#
# SOPRANO (the LEAD figure): a target note count per bar = density x beats, the
# density rising with the arc toward the span's cadence and thickening on a
# driving harmony. The lead holds its figure across a stretch, so the count
# moves with the arc (slowly) -- one figure per section, denser into the climax.
FIGURATION_SOPRANO_DENSITY_CALM: Fraction = Fraction(2, 1)    # notes/beat, arc trough
FIGURATION_SOPRANO_DENSITY_PEAK: Fraction = Fraction(11, 4)   # notes/beat, arc crest

# BASS (the COMPLEMENT): a note-count band whose centre is the soprano's inverse
# (active where the soprano sustains, sustained where it runs -- req. 3+4 of
# #0073) PLUS the bar's harmonic tension, so the bass rhythm turns over with the
# HARMONY and not only as the soprano's complement -- the finding's "the harmonic
# rhythm sizes the run." Tension sweeps the descending-fifths progression, so a
# held soprano no longer freezes the bass into an unvaried stretch. From the band
# the renderer picks the member most rhythmically COMPLEMENTARY to the realised
# soprano (score_rhythmic_complementarity, a deterministic argmax, A005).
#   bass_centre = round(TOTAL x beats) - soprano_count + tension (+ drive bonus)
FIGURATION_BASS_COMPLEMENT_TOTAL: Fraction = Fraction(13, 4)  # notes/beat, shared budget
FIGURATION_BASS_DRIVE_BONUS: int = 1                         # +notes on a drive bar
FIGURATION_BASS_BAND_RADIUS: int = 0                         # band is centre +/- this

# The driving functions that thicken BOTH budgets (a dominant / pre-dominant);
# the last bar before a cadence also drives (the approach to the close).
FIGURATION_DRIVE_FUNCTIONS: frozenset[str] = frozenset({"D", "PD"})

# Floor note values. The bass floor equals the soprano's fastest value (a
# semiquaver) so on a thinning-soprano bar the bass may briefly OUTRUN it
# (req. 3); the engine never emits a value finer than the floor.
FIGURATION_SOPRANO_MIN_DURATION: Fraction = Fraction(1, 16)
FIGURATION_BASS_MIN_DURATION: Fraction = Fraction(1, 16)

# A figuration validator (checker) rejects an UNVARIED bass: a bar whose attacks
# are all one value (a "bar of nothing but crotchets"), or this many consecutive
# bars sharing one duration multiset (an unvaried stretch). Falsifiable guard
# for #0073 -- the rejected static bass trips it.
FIGURATION_BASS_UNIFORM_MIN_ATTACKS: int = 3     # a bar this dense, all-equal, is uniform
FIGURATION_BASS_MAX_UNVARIED_BARS: int = 2       # > this many identical bars is a stall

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
# When the BASS leads (finding #0072) the figure runs in the LOW register and
# its emergent melody reaches DOWNWARD: the "peak" (the outward, salient extreme
# of the broken chord) is the LOW end of the ladder (root / 3rd / 5th, indices
# 0..2), while the bar-boundary anchor reaches UP toward the slow line above. The
# soprano-leads peak (above) uses FIGURATION_MELODY_PEAK_INDICES.
FIGURATION_MELODY_TROUGH_INDICES: tuple[int, ...] = (0, 1, 2)

# The broken-chord shape the soprano figure traces over the bar's voiced stack
# [anchor(0), mid(1), peak(2)]: a rocking peak-mid-anchor-mid wave cycled across
# however many attacks the computed rhythm gives (finding #0073). The figure is
# forced to OPEN on the peak (a bright downbeat, the emergent melody note threaded
# stepwise across bars) and CLOSE on the anchor (role 0, the chord tone IMPERFECT
# above the bass), so the bar boundary and span->cadence seam can never be a
# parallel PERFECT -- the role assignment, not a hand-authored bar pattern.
FIGURATION_FIGURE_ROLE_WAVE: tuple[int, ...] = (2, 1, 0, 1)

# prelude_full.md S2: the bass is a voice-led LINE, not a re-rooted root. Per
# bar the bass takes the chord ROOT or its 3RD (these diatonic offsets above
# the chord root), in any octave, nearest the previous bass note, so it steps
# instead of leaping with the harmony (the alternating root/first-inversion
# sequence bass). The 5th-in-bass (a 6-4 chord) is excluded -- it is an
# unstable, special-function sonority, not a free passing bass. The root is
# preferred by FIGURATION_BASS_ROOT_BIAS so the harmony keeps its foundation
# and only inverts to avoid a leap. The figure's closing tone is re-chosen as
# the lowest chord tone IMPERFECT above whatever bass results, so the
# imperfect-endpoint parallel invariant holds for an inverted bass too.
FIGURATION_BASS_INVERSION_OFFSETS: tuple[int, ...] = (0, 2)
FIGURATION_BASS_ROOT_BIAS: int = 3

# Probe-2 figure families (prelude_probe.md S5, the #0070 idiom test). The
# deterministic lock knob `figure_family` (brief/genre field, A005: a static
# per-piece choice replayed in the executor, never RNG in realisation) selects
# which family the figuration renderer realises.
VALID_FIGURE_FAMILIES: frozenset[str] = frozenset({"arpeggio", "chromatic"})
FIGURE_FAMILY_DEFAULT: str = "arpeggio"


# Form-axis lead-rotation strategy (voice_instrument_model.md S2, Phase 4):
# which voice carries the lead at each rotating (development/peroration)
# entry, and where primacy hands off. "round_robin" is the historical fixed
# alternation (entry_voice_order cycled by entry index); "woven" draws a
# seed-varied lead order so turn-taking reads as conversation, not a
# metronome. A declarative per-genre knob (A003) drawn in the planner and
# replayed in the executor (A005), defaulting to round_robin so every
# existing genre is byte-identical.
VALID_LEAD_STRATEGIES: frozenset[str] = frozenset({"round_robin", "woven"})
LEAD_STRATEGY_DEFAULT: str = "round_robin"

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

# The chromatic family (S5.2: a REAL chromatic exemplar, not scalar-vs-triadic):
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
# warrant only when it is brief -- a sustained chromatic note is a harmonic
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

# Figure-trading register roles (finding #0072, the BWV 856 model). Which
# REGISTER carries the running figure for one figuration span: "soprano" runs
# the fast figure in the HIGH register over a slow melodic line below (the
# historical default, byte-identical); "bass" runs the figure in the LOW
# register under a slow melodic line above. The figure is always the
# faster-attacking line and the slow line its melodic complement; the renderer
# owns which voice INDEX each maps to and keeps voice 0 above voice 1 (L004).
# Normative closed set, read by the domain (spec validation), the figuration
# renderer/checker, the figuration model and the brief resolver, so it lives
# here per the constants law.
FIGURATION_LEAD_ROLES: frozenset[str] = frozenset({"soprano", "bass"})
FIGURATION_LEAD_ROLE_DEFAULT: str = "soprano"

# Figure-trading opt-in (finding #0072). When False (the default) every span
# leads from the soprano register, so a composed prelude is byte-identical to
# the pre-trade engine; when True the model alternates lead_role across spans
# (the figure passes between the hands). A static per-piece brief/genre flag
# replayed in the executor (A005), never RNG in realisation.
FIGURATION_FIGURE_TRADING_DEFAULT: bool = False

# ---------------------------------------------------------------------------
# Periodic gait surface (the minuet tune + accompaniment, M2 Probe 2b)
# ---------------------------------------------------------------------------
# The dance surface: a singable MELODY (upper voice) over a light supporting
# bass (lower voice), in place of the figure-over-bass. The melody is a
# motif-rhythm walk arching across each phrase; the bass reuses the figuration
# walk machinery at a calmer note budget. All deterministic (A005); the motif
# rhythm is COMPUTED from the partition engine, not predefined (#0073 lesson).
GAIT_MELODY_TARGET_MIDI: int = 67        # ~G4 -- the tune sings above the bass
# Seed-drawn melodic-contour shapes for the melody core: the overall direction a
# phrase traces. Architecture-level variety (the contour must depend on the RNG) so
# two seeds are not both the same rise-fall arch. Realised in melody_skeleton.
GAIT_CONTOURS: tuple[str, ...] = ("arch", "rising", "falling", "valley")
# Seed-drawn register placements (semitones) shifting the global contour trajectory
# within the comfortable band, so two seeds with the same contour still sit at
# different heights. Clamped into the band by plan_register_trajectory.
GAIT_REGISTER_OFFSETS: tuple[int, ...] = (-8, -4, 0, 4, 8)
# The phrase arch -- the melody's per-bar anchor chord tone climbs above its
# register base to a peak near the phrase middle, then falls to the cadence (a
# tune rises and returns, it does not wander). Seed-driven melodic variety (M2
# follow-up): the peak's placement and height are drawn per piece from these
# menus so the tune's contour varies by seed. Every choice is a valid arch by
# construction (peak in the phrase's middle, height within the melody's
# reachable span -- see _MELODY_MAX_OFFSET).
GAIT_PEAK_FRACTION_CHOICES: tuple[Fraction, ...] = (
    Fraction(2, 5), Fraction(1, 2), Fraction(3, 5),
)
GAIT_PEAK_STEPS_CHOICES: tuple[int, ...] = (3, 4, 5)
# The planner draws a motif/cadence rank in [0, this); the renderer takes it
# modulo the live candidate count, so any rank lands on a legal cell. Far larger
# than any metre's candidate count, so the modulo spreads evenly across them.
GAIT_VARIANT_RANK_SPACE: int = 1000
# Rhythmic-architecture variety (M2 follow-up, rhythm lever): the phrase is not
# one cell repeated -- a PRIMARY and a contrasting SECONDARY statement cell are
# arranged across the non-cadence bars by one of these plans (drawn per piece).
# 0 = primary, 1 = secondary, applied modulo the plan length over the bars; the
# final bar is always the settled cadence cell. Both cells attack every strong
# beat, so the bass-consonance invariant is untouched whichever plan is drawn.
# The first plan is all-primary (the single-motif phrase, the pre-variety shape).
GAIT_RHYTHM_PLANS: tuple[tuple[int, ...], ...] = (
    (0,),           # AAAA... -- one recurring motif (coherent, the plain default)
    (0, 0, 1, 0),   # AABA  -- the motif with a contrasting third bar
    (0, 1),         # ABAB  -- alternating statement and answer
    (0, 1, 0, 0),   # ABAA  -- a contrasting second bar, then the motif settles
)
GAIT_MELODY_MIN_DURATION: Fraction = Fraction(1, 8)   # a tune is not faster than 1/8
# Melody-core rhythmic DENSITY (notes per bar) drawn per piece, so two seeds differ
# sparse-vs-busy (a flowing legato minuet vs a running one) -- a real surface
# difference, not 3-vs-4. The core uses its own WIDER cell-count range than the
# legacy gait (which keeps GAIT_MOTIF_COUNT_RANGE so the OFF corpus is unchanged);
# the drawn density picks cells with that note count.
GAIT_MELODY_CORE_COUNT_RANGE: tuple[int, int] = (2, 6)
GAIT_DENSITY_CHOICES: tuple[int, ...] = (2, 3, 4, 6)
# The motif: the recurring rhythmic cell that makes the melody a tune (one cell
# per piece, restated every statement bar; a cadence bar lengthens its close).
# A count window, not a fixed pattern -- the cell is chosen from the engine.
GAIT_MOTIF_COUNT_RANGE: tuple[int, int] = (3, 4)
# The light minuet bass: far calmer than the prelude's running walk (a dance
# accompaniment supports, it does not chatter). Notes per bar, clamped to fit.
GAIT_BASS_NOTE_RANGE: tuple[int, int] = (1, 3)

# ---------------------------------------------------------------------------
# Variation / ground surface (the chaconne, M3)
# ---------------------------------------------------------------------------
# genre_pluralism.md S4/S9: the most engine-native model. A fixed harmonic
# GROUND recurs every cycle while the upper voice is freshly composed and
# progressively animated -- the terraced chaconne build. The ground IS the
# harmonic grid; the recurrence is of a substrate, not of notes, so A004 is
# untouched (GP-4: a ground is composed, not a repeat sign).
#
# The ground: a closed four-bar minor progression i - iv - V - i, one root
# degree per bar. CLOSED (it returns to the tonic each cycle) so the final
# cycle's V -> i becomes the piece's final PAC, and the bar that hands off to
# the cadence is the subdominant (a pre-dominant) -- the approach never
# retrogresses (#0053).
GROUND_DEGREES: tuple[int, ...] = (1, 4, 5, 1)
# The variation arc: the upper voice's note budget per bar rises across the
# cycles, from a sparse statement to a running surface (the chaconne's
# cumulative animation). COMPUTED from the cycle index (D005), not tabled, and
# genre-owned -- the build is intrinsic to the form, not borrowed from the
# affect's tension curve. The minimum attacks the two strong beats of the
# triple bar (a fresh chord tone on each, so the vertical over the held ground
# bass stays consonant); the maximum is a running eighth-note surface in 3/4.
GROUND_VARIATION_DENSITY_RANGE: tuple[int, int] = (2, 6)
# The variation surface is no faster than an eighth note (a tune, not a tremolo).
GROUND_MELODY_MIN_DURATION: Fraction = Fraction(1, 8)
# The variation melody's phrase arch -- a FIXED shape per cycle (the chaconne's
# variety is the density build + the occasional bass walk, not a seed-varying
# contour, so the arch peak is pinned, not drawn from the gait's menus). Peak
# near the cycle middle, climbing a fourth-ish above the register base.
GROUND_MELODY_PEAK_FRACTION: Fraction = Fraction(1, 2)
GROUND_MELODY_ARCH_PEAK_STEPS: int = 4

# Three-voice texture (three_voice_texture.md T1b sub-step 3). An interior
# (middle) voice carries no skeleton line -- it is a computed free line layered
# against the frozen outer pair (D005). It still needs a pl-zero anchor for the
# layering solve; it is anchored on the tonic (degree 1) inside its own
# register, and its per-repetition opening/closing knots return to that anchor.
MIDDLE_VOICE_ANCHOR_DEGREE: int = 1

# ---------------------------------------------------------------------------
# Notation output (docs/Tier4_Specs/notation_output.md)
#
# The staff-layout resolver's register constants. MIDDLE_C is the grand-staff
# register divide (notation_output.md section 3.1); it is NOT the humanisation
# contour reference above (same value, different meaning, different owner).
# The eye-sized constants (hysteresis / dwell / ledger / slope) are calibrated
# against rendered output and pinned by a calibration test (section 12
# deferral); they are normative for BOTH backends, so they live here (L002).
# ---------------------------------------------------------------------------

MIDDLE_C: int = 60

# The composer credit printed under the title of every engraved page
# (operator ruling 2026-07-03): the monogram plus the composition date,
# "AMC yy/mm/dd". The date is injected at the IO edge (engrave_score), so
# the functional core stays pure (A008).
NOTATION_COMPOSER: str = "AMC"

# The page text face, BOTH backends (operator ruling 2026-07-03: no bold
# Times-ish titling -- Optima at normal weight). The exact installed family
# name; Pango/fontconfig and MuseScore resolve it by this string.
NOTATION_TEXT_FONT: str = "Optima nova LT Pro Light"

# Publication-notation opt-in (notation_output.md): when True, compose() also
# engraves .musicxml + .ly beside the .note/.mid. Default off so the corpus
# paths and the byte-identity guard are untouched; the env override flips it
# ON for a run WITHOUT editing the committed default, matching the SERENDA_*
# knob convention (cf. PERIODIC_USE_MELODY_CORE above).
NOTATION_OUTPUT: bool = os.environ.get("SERENDA_NOTATION") == "1"

# Durations permitted in a cadence stamp on top of VALID_DURATIONS: the
# cadential broadening of the final tonic to a full bar -- a dotted minim
# (3/4 triple bar) or a semibreve (4/4). L006's VALID_DURATIONS is the
# composition grid; these are the cadence-only broadenings (cadenza_composta,
# cadenza_grande, cadenza_finale land the tonic on a full bar). Hoisted here
# from cadence_renderer (L002 minimal-scope-by-reach): the notation layer's
# composed-duration universe and the cadence renderer's stamp gate share one
# definition (A007).
CADENCE_BROADENING_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(3, 4), Fraction(1),
})

# Dead-band half-width (semitones) around the split point: a note this close
# to the divide stays on its current staff (ledger lines do the work) so a
# line brushing middle C never flickers between staves.
NOTATION_SPLIT_HYSTERESIS: int = 4

# Minimum sustained excursion (whole-note units) on the far side of the
# dead-band before a staff/clef migration commits. Half a whole note = a
# half-bar in 4/4: a passing figure stays home, a sustained run migrates.
NOTATION_MIN_DWELL: Fraction = Fraction(1, 2)

# Ledger-line count that forces a migration regardless of dwell: a short run
# piling past this many ledger lines reads worse than a staff change.
NOTATION_LEDGER_LIMIT: int = 3

# The dwell trigger fires only for a PASSAGE: at least this many firmly-far
# notes in the run (operator, 2026-07-03: a single sustained note a step past
# the divide is ledger-line writing -- a clef event for ONE note is the
# horrible switch). Depth still escapes via NOTATION_LEDGER_LIMIT.
NOTATION_MIN_RUN_NOTES: int = 3

# Beam-slope quantum (staff spaces): slopes snap to multiples of this and are
# capped at NOTATION_SLOPE_CAP staff spaces total, so a run climbing an
# octave never drags one steep beam with it.
NOTATION_SLOPE_QUANTUM: Fraction = Fraction(1, 2)
NOTATION_SLOPE_CAP: Fraction = Fraction(2, 1)
