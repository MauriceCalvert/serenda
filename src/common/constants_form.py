"""HarmonicGrid and seed-aware-form constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
HarmonicGrid function set and dominant-prep bars (v1_2_plan Phase H), and the
seed-aware form knobs, salts, and melody-core head vocabulary (v1_3_plan).
"""
import os
from pathlib import Path

from common.constants_root import _ROOT

# ---------------------------------------------------------------------------
# HarmonicGrid (v1_2_plan Phase H; docs/Tier4_Specs/harmonic_grid.md)
# ---------------------------------------------------------------------------

# The function a key's own tonic chord carries on the grid (data/harmony/functions.yaml): one home for its readers.
HARMONIC_FUNCTION_TONIC: str = "T"
HARMONIC_FUNCTIONS: frozenset[str] = frozenset({HARMONIC_FUNCTION_TONIC, "PD", "D"})

# Dominant preparation (Phase H item 4): bars of D-prolongation taken
# from episode-owned bars immediately before a full cadence. The final
# close gets the 2-bar prep (V/V then V pedal); intermediate full
# cadences get 1 bar of V.
DOMINANT_PREP_BARS_FINAL: int = 2
DOMINANT_PREP_BARS_INTERMEDIATE: int = 1

# The SEAM GRADES (fingerprints W3, fingerprints_w3_seams.md S2.1): how the bar before an interior
# key arrival approaches it. `light` = the elided V/incoming on the last outgoing half (the pivot
# as it stood before W3); `approach` = V of the incoming key's dominant, then V/incoming, over the
# outgoing bar's two halves; `dwell` = V/incoming held across the whole outgoing bar, the elided
# half-cadence feel; `deceptive` = the arrival itself turned aside. Drawn per seam from a slice's
# mined interior-cadence table (planner.seam_grade_draw); the ORDER is the draw's iteration order,
# so a re-mine that reorders tied counts cannot change a draw.
SEAM_GRADES: tuple[str, ...] = ("light", "approach", "dwell", "deceptive")

# Minimum renderable episode length, in bars. With harmonic_rhythm=bar a 1-bar
# episode has a single grid slot = one knot, but the episode joint-solver needs
# >= 2 knots (two points to interpolate the directed line between), so the
# shortest episode that renders is two bars. It is a RENDERER FEASIBILITY BOUND and
# nothing else: the development's entry spacing is drawn from the corpus (W1's
# development_links), and this is only the floor every drawn link and every drawn panel
# span is restricted to, and the journey-split (which must not cut a gap below it) is
# held to -- a shared floor, one source. A drawn value under it is outside the population
# at that subject and is left out, never raised onto it (W1 layout settle): the old
# max(floor, ...) turned the below-floor third of the link draws into exactly the floor
# period. It was also the retired entry-density grid's period, which is exactly what
# made that grid a clock.
MIN_EPISODE_BARS: int = 2

# The search cap of the form's conditioned draws: the development's walk (planner.development_draw) and the key
# journey's arrival redraw (planner.key_planner_arrival_jitter, toccata_implement.md S4g.2). A design bound, not a
# musical number. Five conditions are imposed on each development draw; the exchange one alone is met by about half
# of all walks on the promoted inventions grammar (2.88 per walk at 45 target bars against a duetto's 3), so a
# generous cap makes a refusal a real impossibility rather than an unlucky seed. The attempt count is traced
# (`L1 Development: attempts=`), and in the layout settle's paper model raising the cap to 256 rescued none of the
# settle's refusals: every one is geometric.
WALK_ATTEMPTS_MAX: int = 64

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
# this, and neither does a same-key D.sequence panel's per-unit step
# over its units (the step draw is conditioned on it, W6 section 3.1). Bach sequences run 2-4 statements and then change fabric;
# the bars beyond the cap are filled by the directed free tail.
# (v1_5 N4: uncapped drift on the longer post-demotion spans dove a
# fifth past the instrument's bottom key.)
EPISODE_DRIFT_CAP_DIATONIC: int = 4

# Tier-2 seed knob (OD-1: wired but FROZEN at its default; flip to True
# to audition in the lab -- the draw appears in the L1 SeedForm trace
# line when live). Its sibling, the entry voice-order draw, was deleted
# at the parts core's K10 (nvoice_parts.md S10.6 item 124): the imitative
# exposition's order is the formation's lead cycle (common.imitative_parts).
SEED_FORM_VARIES_EXORDIUM: bool = False
# The weave realises a three-line complex (the subject, CS1 and CS2): `composition_model.woven.is_woven`
# weaves a pair carrying that many lines, and the DCP draw's arch gate (`subject_source_dcp_select`) keys on
# a frame manifest's own line count against it (nvoice_parts.md S10.6 item 124; the parts core's K10).
WEAVE_LINE_COUNT: int = 3

# The melody-core, fortspinnung-treatment and circle-of-fifths gates stood here:
# three env-gated periodic surfaces, all defaulting OFF. Their engines were deleted
# under vm_implementation.md D3 -- no genre selected any of them -- so PeriodicModel
# now has one body path, render_gait (A001, D016).

# Melody-core head vocabulary: the MINED per-composer gesture pools the melody
# core opens phrases from (src/corpus/vocab/<composer>_gestures.yaml), replacing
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
MELODY_HEAD_VOCAB_DIR: Path = _ROOT / "src" / "corpus" / "vocab"

# Salts keeping the planner's independent draws decorrelated from the
# brief resolver's (which uses seed and seed+1) and from each other.
#
# ONE STREAM PER AXIS, and the rule bites WITHIN a piece: two axes sharing a salt draw
# from the identical sequence, so a single piece's two decisions move together. That is
# audible. A TIER2 salt was once shared by the exordium choice and the entry voice
# order -- inert only because both sat behind frozen-False flags -- so the exordium got
# its own (operator ruling 2026-08-05); the voice-order draw and its salt were deleted
# at the parts core's K10 (nvoice_parts.md S10.6 item 124).
#
# ACROSS pieces the salts alias and that is fine, so do not re-derive the alarm: a
# collision needs seed1 + salt1 == seed2 + salt2, so if the salts are equal the seeds
# are too (the same piece), and every possible collision is therefore between two
# DIFFERENT axes in two DIFFERENT pieces. Two consumers read one sequence completely
# differently -- one draws a bar count, the other picks a key -- so nothing is audible
# in either piece. Salt magnitude and primality are irrelevant to this: aliasing is
# equality of sums, not a shared factor. (Primality is the right tool for MODULUS
# resonance -- see CARRIER_SWAP_COPRIME_BARS -- and does nothing here.)
SEED_FORM_BARS_SALT: int = 101
SEED_FORM_JITTER_SALT: int = 211
SEED_FORM_EXORDIUM_SALT: int = 313   # its own stream, never shared with another axis
SEED_FORM_JOURNEY_SALT: int = 2
SEED_HANDOFF_MARK_SALT: int = 797  # the hand-off mark draw (T1d.2e, planner.handoff_mark_draw): its own stream -- clear of
#   every derived per-part salt (PER_PART_SALT_BASES + 2*voice; 773 was SEED_PART_HOME_SALT 769 + 2*2, part 2's home stream)
SEED_FORM_LEAD_SALT: int = 409  # the Form's lead-rotation draw: woven (Phase 4), imitative (T1b), spun (KB3.2)
SEED_RESTATEMENT_SALT: int = 863  # the woven middle statements' variations (planner.entry_variation): its own stream
SEED_EPISODE_VARIATION_SALT: int = 877  # the walked episodes' material, laps and return (planner.episode_variation)
SEED_ENTRY_PAIR_SALT: int = 881  # the middle entries paired in their key (planner.entry_pairs)
SEED_LINK_VARIATION_SALT: int = 883  # the capriccio body's links varied and broken (planner.sequence_link_variation)
SEED_KEY_ARRIVAL_SALT: int = 887  # the arrivals moved back into the episode before them (planner.key_arrivals)

# The interval classes above a home tonic, named as degrees: the binary plan's medial relations (scarlatti_genre.md
# S2.6; mined by analysis.binary_journey, drawn by planner.binary_plan). Upper case a major key, all lower case minor.
DEGREE_NAMES_BY_SEMITONE: tuple[str, ...] = (
    "I", "bII", "II", "bIII", "III", "IV", "#IV", "V", "bVI", "VI", "bVII", "VII")
# The medials of a first half that ends in its home key: on the dominant (a half close) or on the tonic.
BINARY_MEDIAL_HALF: str = "half"
BINARY_MEDIAL_HOME: str = "home"
# How a bar's right-hand figure stands to the bar before (scarlatti_genre.md S2.7; mined by analysis.keyboard_texture,
# read by planner.figure_plan_load): the four tiers that RESTATE it, closest first, then the two that do not.
FIGURE_RESTATED_TIERS: tuple[str, ...] = ("exact", "transposed", "diatonic", "contour")
FIGURE_TIERS: tuple[str, ...] = (*FIGURE_RESTATED_TIERS, "rhythm", "new")
SEED_FORM_METRE_SALT: int = 421  # the composing-metre draw: the seed picks a metre from the
                                 # genre's available mined metres (brief_resolver_metre). Distinct
                                 # from every other stream read against one seed, per the note above.
SEED_SUBJECT_LENGTH_SALT: int = 443  # the imitative subject-length draw (brief_resolver_subject_length, #0468)
SEED_EPISODE_HARMONY_SALT: int = 433  # the per-episode half-bar root-motion walk (moving-bass
                                      # progression). Salted further by the episode's gap index so
                                      # each episode of one piece draws an independent sequence.
                                      # KNOWN OVERLAP, left as is (fingerprints charter 5.1 item
                                      # 21, 2026-09-24): 433 + index meets the subject-length
                                      # salt at index 10 (and FORM_WALK/LINK/PILE/EPISODE_SEQUENCE/
                                      # FORM_SPAN at 24/28/30/34/46), so a piece with 11+ episodes
                                      # correlates those draws; re-salting would re-roll every
                                      # approved episode. New per-episode salts clear this window.
# The imitative DEVELOPMENT's four form draws (fingerprints W1): which devices the development
# walks, how long each trade link runs, how many entries the far-point pile stacks, and how many
# bars each walked panel's span sounds. Four streams, never one, so the walk's shape, the links'
# lengths and the panels' spans cannot correlate.
SEED_FORM_WALK_SALT: int = 457
SEED_FORM_LINK_SALT: int = 461
SEED_FORM_PILE_SALT: int = 463
# The development's panel-span draw (W1 layout settle); 469 reserved W6, 733 W3.
SEED_FORM_SPAN_SALT: int = 479
# A same-key D.sequence panel's per-unit step draw (W6 section 3.1), one stream per episode
# (salted further by the episode's index), apart from its model's root walk (433).
SEED_EPISODE_SEQUENCE_SALT: int = 467
# A woven episode's drawn sequence STEP (planner.episode_sequence_draw, 2026-10-03): one stream for the piece's episodes
# in order (each draw excludes the step before it), clear of every other form and episode salt.
SEED_EPISODE_TYPE_SALT: int = 857

# The four journey STATIONS, the closed set S0's key-journey measure reports against
# (`analysis.form.journey_stations`) and the planner reads off its own planned journey
# (`planner.development_stations`). `middle` is the residue, so every bar of every movement gets a
# station. Homed here, not in the analysis package, because the planner may not import `analysis`
# (A009) and one closed set may not have two homes (A007). Named JOURNEY_ because
# `analysis.harmony.journey_mine.STATIONS` is a DIFFERENT closed set (the harmonic functions).
JOURNEY_STATIONS: tuple[str, ...] = ("exposition", "middle", "far_point", "return")

# The answer's per-note diatonic transposition (counterpoint.answer): a fifth up (the real answer, and a tonal
# answer's tonic-region notes) or a fourth up (a tonal answer's dominant-region head notes), and the exact semitones
# each sounds (counterpoint.answer_transposition, #0436: Bach's answer is an exact transposition).
ANSWER_FIFTH_STEP: int = 4
ANSWER_FOURTH_STEP: int = 3
ANSWER_STEP_SEMITONES: dict[int, int] = {ANSWER_FIFTH_STEP: 7, ANSWER_FOURTH_STEP: 5}

# The answer KINDS. Two are DERIVED from the subject's own notes by `counterpoint.answer.
# derive_answer_type` -- "tonal" when the head holds a structural dominant, else "real" -- and that
# deriver is the single authority for the real/tonal decision. "octave" is NOT derivable and the
# deriver never returns it: it is set by construction on the two paths whose answer line is the
# subject's own (`subject_source_dcp.pair_from_subject` for the SOLO/canon rung,
# `counterpoint.inversion_counter._certified` for a throwaway invertibility probe).
#
# This is a DIFFERENT decision from `VALID_ANSWER_INTERVALS` (constants_figuration): the interval is
# a GENRE declaration made before any subject exists (where the second voice enters), while the kind
# is a property of the subject's notes (whether its head bends). They are two grains and the
# precedence between them is ruled at `planner.harmonic_planner`: an entry is a tonally-stable
# object, keyed by its own `local_key` for its whole span, and the journey's modulation waits for
# the following span boundary. Do not fold them together.
ANSWER_TYPES: frozenset[str] = frozenset({"tonal", "real", "octave"})


# The fewest notes a subject ZONE must hold, in EACH voice, for the episode planner to cut a
# viable paired skeleton from it (`episode.episode_planner_zone._zone_viable`). One note is a
# pitch, not a material: an episode is transposed repetitions of a skeleton, so a one-note zone
# hands every repetition the same note and the whole developmental vocabulary collapses to one
# object -- the poverty #0496 measures as "distinct materials = 1".
#
# Named here because TWO layers read it and A007 forbids them disagreeing: the episode planner,
# which judges a realised subject+CS PAIR, and subject CONSTRUCTION
# (`counterpoint.gesture_legal.zones_developable`), which judges a subject before any CS exists
# and can therefore only check the subject half. Two is a floor, not a target -- the smallest span
# over which a figure has a direction to invert, sequence or fragment.
MIN_ZONE_SKELETON_NOTES: int = 2
