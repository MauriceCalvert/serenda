"""Figuration-span, gait, ground, and imitative-model constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
figuration-span harmony and figure tunings (written for the prelude figuration
model of prelude_probe.md -- design doc retired at 6d27e2b8, Form excised at T10),
the periodic gait surface (M2), the harmonic ground (written for the excised
variation Form; GROUND_DEGREES survives as the brief's default `ground:`), the
imitative-model knob vocabularies, and the three-voice middle-voice anchor.
Since 2026-09-29 it also holds the subject library's operator-ruled line bounds
(LIBRARY_LINE_RESTRIKE_MAX, SEQUENCE_STATEMENTS_MAX), the spin operation names
(SPIN_OPERATIONS, SPIN_RESTATEMENT_OPERATIONS) and the library's head selections
(LIBRARY_HEAD_SELECTIONS), each with its D018/E007 record at the constant
(subject_quality_first.md).
"""
from fractions import Fraction

# ---------------------------------------------------------------------------
# Figuration spans -- the harmonic spine and figure tunings
# ---------------------------------------------------------------------------
# First written for the figuration Form (the prelude probe, prelude_probe.md -- design
# doc retired at 6d27e2b8), which T10 excised (ea2e17f3). The constants that outlived it
# stay here, named for the span type (FigurationSpec) the live Forms still plan.

# The descending-fifths root-motion circle as ONE primitive: the STEP on the 7-degree
# diatonic circle (finding 0305). Every "fifths" tuple in the tree is a view of this step
# -- the full cycle below, the prelude SPIN stations (constants_phase_bank_arch.STATIONS_SPIN), and
# the climax panel's progression (device_schedule_climax) -- so it is named once here and
# the rest are derived. `next = ((degree - 1 + STEP) % DEGREES) + 1` in 1-based degree space.
DESCENDING_FIFTH_STEP: int = 3
DIATONIC_DEGREE_COUNT: int = 7

# prelude backbone (WTC model). One full cycle of seven root degrees, each a
# fifth below the last (I IV vii iii vi ii V); the eighth step returns to I.
# DERIVED from the step above (was the literal (1, 4, 7, 3, 6, 2, 5); the derivation is
# gated equal to it by check_descending_fifths_circle_derivations). This replaces the old
# (1, 4, 5, 1) bar-loop placeholder, whose four-chord ostinato the operator's ear read as
# "a series of arpeggios, not a prelude" (2026-06-22): a loop is not a progression.
# progression_planner anchors the walk on the tonic at both ends so the sequence resolves
# home before the cadence stamp takes over (no V -> IV retrogression into a self-prepared
# cadence's pre-dominant, #0053). Degrees are diatonic in the span's local key; chord
# quality per mode is assigned downstream by _resolve.
DESCENDING_FIFTHS_DEGREE_CYCLE: tuple[int, ...] = tuple(
    ((DESCENDING_FIFTH_STEP * i) % DIATONIC_DEGREE_COUNT) + 1
    for i in range(DIATONIC_DEGREE_COUNT)
)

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
# moves with the arc (slowly) -- one figure per span, denser into the climax.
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
# bars sharing one onset-ordered rhythm (an unvaried stretch). Falsifiable guard
# for #0073 -- the rejected static bass trips it. A bar sounding nothing but the
# pedal pitch is a pedal bar, judged by neither rule (emission.bass_rhythm, S1.0 C6).
FIGURATION_BASS_UNIFORM_MIN_ATTACKS: int = 3     # a bar this dense, all-equal, is uniform
FIGURATION_BASS_MAX_UNVARIED_BARS: int = 2       # > this many identical bars is a stall

# The figure FAMILIES a span's `figure_family` names: device_isa and prelude_arch stamp them, the planner keys
# its tables by them, the realizer dispatches on them. Stated once here (S1.0 C6b): they were string literals
# in eighteen modules. The data (base_recipes.yaml `figure_family:`) spells the same strings.
FIGURE_FAMILY_DIALOGUE: str = "spun_dialogue"       # a moving peer counter-line under/over the figure
FIGURE_FAMILY_GESTURE: str = "spun_gesture"         # held strong-beat support
FIGURE_FAMILY_SUSPENSION: str = "spun_suspension"   # held support that suspends into the V/V
FIGURE_FAMILY_PARALLEL: str = "spun_parallel"       # the parallel-6th shadow
FIGURE_FAMILY_PEDAL: str = "pedal"                  # the gather: F.arpeggio over a per-bar holder
FIGURE_FAMILY_CORUN: str = "spun_corun"             # the co-runner: a second part running at a swell (A3b)
# The families the spun engine renders (realize_spun_delegate). The co-run is stamped by the texture plan alone
# (planner.texture_corun), never by a device: a spin device may name every other one (SPIN_DEVICE_FAMILIES).
SPUN_FIGURE_FAMILIES: frozenset[str] = frozenset({
    FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_SUSPENSION, FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_CORUN})
SPIN_DEVICE_FAMILIES: frozenset[str] = SPUN_FIGURE_FAMILIES - {FIGURE_FAMILY_CORUN}

# The arpeggio-family SHAPE machinery -- FIGURATION_CHORD_TONE_LADDER, the melody peak/trough
# indices, the role wave, the `_FigureShape` record, FIGURATION_FIGURE_SHAPES + its variant count
# and import-time guard -- was EXCISED at T10 with the budget figure engine it fed
# (figuration_arpeggio*). The VM's chord-derived ladder (register.chord_ladder_pos, #0294) replaced
# it.

# VALID_FIGURE_FAMILIES and FIGURE_FAMILY_DEFAULT were EXCISED at T10: the figuration Form is
# dissolved (axes.md S5), so a genre no longer selects a whole-piece figure family. The
# device_schedule model stamps the real family on each FigurationSpec itself (device_isa), and the
# spun families the VM claims are named by realize_plan._VM_SPUN_FAMILIES.


# Form-axis lead-rotation strategy (voice_instrument_model.md S2, Phase 4):
# which voice carries the lead at each rotating (development/peroration)
# entry, and where primacy hands off. "round_robin" is the historical fixed
# alternation (the formation's lead cycle, common.imitative_parts.lead_cycle,
# cycled by entry index); "woven" draws a
# seed-varied lead order so turn-taking reads as conversation, not a
# metronome. A declarative knob (A003) -- the genre's optional `lead: {strategy}`
# block, which a brief's `lead_strategy` overrides (brief.brief_resolver_lead,
# the parts core's K10) -- drawn in the planner and replayed in the executor
# (A005), defaulting to round_robin so every existing genre is byte-identical.
# `rotation` (T1b.2, nvoice_parts.md S4.2): the longest-waiting part leads at the Form's own events, turns drawn from
# the formation's `tenure`; refused on a formation that states none (`planner.lead_rotation_plan`).
LEAD_STRATEGY_ROTATION: str = "rotation"
# `lines_lead` (stage O, his ruling O7 of 2026-10-02: the manuals lead, the pedal is guaranteed a turn): the
# formation's line parts rotate under the rotation law and its foundation leads only at an event fixed to it, at
# least one turn per piece (`planner.lead_lines_plan`).
LEAD_STRATEGY_LINES_LEAD: str = "lines_lead"
# The strategies whose leads the rotation law draws, so whose owner turns are the law's (T1b.2).
ROTATION_LEAD_STRATEGIES: frozenset[str] = frozenset({LEAD_STRATEGY_ROTATION, LEAD_STRATEGY_LINES_LEAD})
VALID_LEAD_STRATEGIES: frozenset[str] = frozenset(
    {"round_robin", "woven", LEAD_STRATEGY_ROTATION, LEAD_STRATEGY_LINES_LEAD})
LEAD_STRATEGY_DEFAULT: str = "round_robin"

# Imitative-model knob vocabularies (the subject/answer geometry the
# imitative composition_model validates from the genre YAML). Kept here per
# the constants law so the imitative strategy and the shared brief_resolver
# read one definition without an import cycle.
# `expected` was MERGED into `required` (operator ruling 2026-09-28): the two had one behaviour in
# every live reader -- the self-stretto owed at the publish attestation -- and their old difference
# (stretto-first subject generation under `required`) died with the subject generator (128812bf).
# The level under which a piece never shows a stretto: the ledger places none, and a LONG subject resolves to
# it (brief_resolver, operator 2026-10-05: "scarborough doesn't need strettos").
NO_STRETTO: str = "none"
VALID_STRETTO: frozenset[str] = frozenset({NO_STRETTO, "optional", "required"})
# VALID_CODETTA went with the `codetta` knob, retired 2026-09-15 (#0375): read by nothing since
# 128812bf, it is refused by name now (brief_resolver_genre._RETIRED_KNOBS).
VALID_ARCHETYPES: frozenset[str] = frozenset(
    {"scalar", "triadic", "chromatic", "compound", "sequence"})
VALID_INVERSION_STEPS: frozenset[int] = frozenset({7, 9, 11})
# The answer at the octave: the second entry states the subject itself, in the home key (counterpoint.answer_interval).
ANSWER_INTERVAL_OCTAVE: int = 8
VALID_ANSWER_INTERVALS: frozenset[int] = frozenset({5, ANSWER_INTERVAL_OCTAVE})

# L021 advisory warning the imitative model emits at brief-resolution time
# when the requested subject/stretto geometry is known to over-constrain. The
# stretto x sequence-archetype warning went with the `expected` merge (2026-09-28):
# its 5-semitone fugue span limit belonged to the subject generator deleted at
# 128812bf, so it named a limit no live code applies.
TRIPLE_INVERSION_WARNING: str = (
    "inversion_distances=[9,11] with stretto=required: combined consonance "
    "check is highly restrictive; expect frequent relaxation"
)

# The intricacy LADDER for the DCP subject draw (settled 2026-08-19): an ORDERED
# selection over the invertibility profile, so a movement draws by INTENDED intricacy
# rather than only prize-or-not (the STATE-FIRST gap -- "sometimes" is a dial, not a
# switch). Ascending: `ordinary` draws from any legal subject; `rich` requires double
# counterpoint at the tenth AND twelfth (the valuable, voice-generating invertibilities);
# `tour_de_force` requires that AND a viable stretto (the prize). The OCTAVE is a measured
# capability, never a rung requirement. Default `ordinary`, so intricacy is OPT-IN and
# every existing brief is unaffected.
# The SOLO rung (sg_engaging_subjects_solution.md 4.1): a bare product-A SUBJECT, no
# countersubject/answer/invertibility required -- the loosest rung, BELOW ordinary. A solo
# draw is composed ON DEMAND (gesture-first construction, no committed library -- operator
# ruling 2026-09-03), so it needs no swept manifest; the canon family draws it.
INTRICACY_SOLO: str = "solo"
INTRICACY_ORDINARY: str = "ordinary"
INTRICACY_RICH: str = "rich"
INTRICACY_TOUR_DE_FORCE: str = "tour_de_force"
# The GRAIL rung (duetto_genre.md S1.4): the tour-de-force AND a viable MIRROR stretto
# (the subject strettos against its own melodic inversion) -- the FULL four-capability grail
# (10th & 12th invertible, self-strettable, mirror-strettable). Above tour_de_force; the duetto
# genre draws it, so its mirror-stretto climax always has a subject that certifies one.
INTRICACY_GRAIL: str = "grail"
INTRICACY_DEFAULT: str = INTRICACY_ORDINARY
INTRICACY_LEVELS: tuple[str, ...] = (
    INTRICACY_SOLO, INTRICACY_ORDINARY, INTRICACY_RICH, INTRICACY_TOUR_DE_FORCE, INTRICACY_GRAIL,
)

# WHICH mined rhythm table the product-A subject composer draws its duration window, its breath
# and its close arrival from (canon_breathing_solution.md Stage A1, a genre YAML key beside
# `intricacy:` above). `inventions` is the invention/sinfonia grammar the composer was built on --
# a crotchet ceiling and a crotchet breath, which is what every non-canon caller keeps. `canon` is
# the canon rhythm mine (`data/mined/_corpus/canon_rhythm.yaml`): Bach's canonic voices hold at
# least a minim in every one of the thirteen canons and rest 4-20% of the time, and a subject
# composed for a canon must be able to do the same. Default `inventions`, so the source is OPT-IN
# and every existing genre is byte-identical.
SUBJECT_RHYTHM_INVENTIONS: str = "inventions"
SUBJECT_RHYTHM_CANON: str = "canon"
SUBJECT_RHYTHM_DEFAULT: str = SUBJECT_RHYTHM_INVENTIONS
SUBJECT_RHYTHM_SOURCES: tuple[str, ...] = (SUBJECT_RHYTHM_INVENTIONS, SUBJECT_RHYTHM_CANON)

# HOW the product-A composer picks a head's opening RHYTHM (counterpoint.gesture_head). `distinctive`
# draws only the non-uniform shoulder rhythms, at equal odds -- the "select for character" rule adopted
# after the Stage-G2 frequency draw was ear-refuted; the canon family keeps it, so every canon subject is
# unchanged. `corpus` draws every listed regular rhythm by Bach's own count, the uniform 8th and 16th
# openings included at their share (operator ruling 2026-09-15, the 1-bar library frame). Over the 1-bar
# sweep's population a distinctive head fills 8.0 of the bar's 16 cells and a corpus head 7.0, and the
# subjects gain 0.7 notes (measured before the note floor: five notes or fewer 8.6% -> 5.1%). An
# all-crotchet head leaves room only for the close; that four-note subject is refused by
# counterpoint.gesture_legal (six-note floor, rhythmic variety; operator ruling 2026-09-15) and redrawn.
HEAD_RHYTHM_DISTINCTIVE: str = "distinctive"
HEAD_RHYTHM_CORPUS: str = "corpus"
HEAD_RHYTHM_POLICIES: tuple[str, ...] = (HEAD_RHYTHM_DISTINCTIVE, HEAD_RHYTHM_CORPUS)

# The LIBRARY SWEEP's two operator-ruled LINE BOUNDS (rulings 2026-09-29; subject_quality_first.md P1).
# Each is read by every site that enforces its ruling, so a refusal, a gate and the listener-fault
# ledger (subject_generator.subject_faults) cannot disagree about what the listener named.
#
# LIBRARY_LINE_RESTRIKE_MAX -- R1: "No more than ONE repeated note (adjacent re-struck identical MIDI
# pitch) in each of the subject, CS1 and CS2 -- in the LIBRARY SWEEP only." A re-strike is two adjacent
# notes of one line at an equal pitch level AND an equal alteration (counterpoint.line_restrikes, the one
# counter), so a same-letter chromatic step (G then G-sharp) is not one. SCOPE, in the ruling's words: the
# swept library's subject and its two countersubjects. EXEMPT by the same words: the closed canons'
# on-demand subject, an operator's imported subject and its countersubjects, and the compose-time
# inversion counter-line. The operator's evidence: prize_C_42_09 / prize_Am_42_57 ("4 hammers").
# D018: an operator-ruled BOUND on what a library line may be, never a musical decision taken from a
# number -- nothing is drawn from it; a head of Bach's with one repeat is admitted up to it. E007: the
# falsifiable half is the counter's must-reject fixtures (tests/counterpoint/line_restrikes_test.py) and
# the ledger's `restruck` flag; that the number is a bound and not a decision is the review-gate, and
# the ruling settles it.
LIBRARY_LINE_RESTRIKE_MAX: int = 1
# SEQUENCE_STATEMENTS_MAX -- Q3(a): no cell, the head's or a fresh one, is stated THREE times in
# sequence. The operator of prize_C_82_00 (G A B | E F G | C D E, then E G): "a 3-note scale sequenced
# by thirds". "In sequence" has ONE definition (theory.cell_sequence): consecutive blocks of one cell of
# 2-4 intervals at one constant transposition, a block whose seam continues a stepwise run excluded, so
# a plain scale is never a sequence of itself. D018: an operator-ruled BOUND, not a draw -- Bach does
# state a cell a third time (the spin census measures how often); the ruling bounds that draw and the
# composer decides nothing by the number. E007: the falsifiable half is the plain-run must-reject fixture
# (tests/theory/cell_sequence_test.py) and the ledger's `sequenced_thrice` flag; bound-versus-decision is
# the review-gate, settled by the ruling.
SEQUENCE_STATEMENTS_MAX: int = 2

# The SPIN OPERATIONS (R4, operator ruling 2026-09-29; subject_quality_first.md P4/P5): the authored moves a
# library subject's spin is a chain of, under the ONE name the spin-census miner writes and the library
# composer reads. run -- monotone steps; neigh -- a neighbour or a turn; arp -- a broken chord (triad or
# seventh); leap_fill -- a leap answered by steps; osc -- a pedal under a stepping voice; seq -- the
# head's motion cell restated; inv / retro -- that cell inverted / retrograded; seq_mod -- restated with
# one interval changed; frag -- a sub-cell of it; seq_new -- a fresh authored cell stated in sequence.
# The parser's unclassified remainder is a measurement, never an operation, so it has no name here.
SPIN_OPERATIONS: tuple[str, ...] = (
    "run", "neigh", "arp", "leap_fill", "osc", "seq", "inv", "retro", "seq_mod", "frag", "seq_new",
)
# The RESTATEMENT operations: the ones that state the HEAD's own cell again (whole, inverted, retrograded,
# modified or in part), so the census measures whether each keeps its source's rhythm and the composer
# offers each only when the head's motion cell can be restated.
SPIN_RESTATEMENT_OPERATIONS: tuple[str, ...] = ("seq", "inv", "retro", "seq_mod", "frag")

# WHICH of J.S. Bach's opening heads the LIBRARY draws (R2 + Q1, operator rulings 2026-09-29;
# subject_quality_first.md P2/P3). The voice-faithful heads mine (tools/research/mine_subject_openings.py) labels
# each head by how its subject part was chosen: `imitated` -- another part restates the part's 5-note
# opening within 12 bars; `melody` -- no part does, so the highest part entering within a beat of the
# first attack is taken (the dance, aria and chorale incipits); `one_part` -- a one-part movement's opening. Q1: the library draws ONLY from the
# imitative and one-part openings; the melody rows stay in the mined table as labelled provenance and are
# never drawn. The canons' head_source (data/counterpoint/subject_geometry.yaml) reads none of this.
HEAD_IMITATED, HEAD_MELODY, HEAD_ONE_PART = "imitated", "melody", "one_part"
HEAD_SELECTIONS: tuple[str, ...] = (HEAD_IMITATED, HEAD_MELODY, HEAD_ONE_PART)
LIBRARY_HEAD_SELECTIONS: tuple[str, ...] = (HEAD_IMITATED, HEAD_ONE_PART)
# The bucket a measured corpus note value falls in when no note-value class lies within the snap
# tolerance (analysis.device.note_value_class). A mined head table keeps it, so its counts stay whole;
# every head draw drops a rhythm that carries it.
NOTE_VALUE_IRREGULAR: str = "irregular"

# WHICH subject library a draw reads (operator ruling 2026-09-19). `committed` is the SWEPT DCP
# library under data/counterpoint/subjects/ -- the seed-indexed pool every shipped genre draws.
# `imported` is the separate tree under data/counterpoint/imported/, whose rows were built from
# an operator's OWN monophonic .mid subject (tools/dcp/dcp_subject_import.py): it is PIN-ONLY, so no
# blind seed draw can land on one, and a re-sweep of a committed frame cannot delete it. These are
# an ENUM of two names, never a path fragment: the root is looked up by name
# (subject_dcp_frame.library_root), so no operator text ever becomes a path component.
SUBJECT_LIBRARY_COMMITTED: str = "committed"
SUBJECT_LIBRARY_IMPORTED: str = "imported"
SUBJECT_LIBRARY_DEFAULT: str = SUBJECT_LIBRARY_COMMITTED
SUBJECT_LIBRARIES: tuple[str, ...] = (SUBJECT_LIBRARY_COMMITTED, SUBJECT_LIBRARY_IMPORTED)

# A figural chromatic tone (passing/neighbour) is licit without a harmonic-grid
# warrant only when it is brief -- a sustained chromatic note is a harmonic
# member and must be warranted. Whole-note units (an eighth qualifies; a
# half note does not). Amended L010.
FIGURAL_CHROMATIC_MAX_DURATION: Fraction = Fraction(1, 4)


# Semitones of vertical clearance the spun span's two lines keep from each other -- ONE
# number read at EVERY layer that decides the pitch (#0264): the walk DP refuses a seat that
# does not clear its runner by it (A1, planner.register_principal_clearance, S1.3), the SEAT
# picks the pair of octaves so the two are born this far apart and refuses where none is
# (register.support_seat.support_octave), and the support's chord-tone ranking keeps them so
# (realizer.spun_support._clears_the_figure).
# It was _BASS_LED_SUPPORT_CLEARANCE, private to the note ranking, which is why the seat
# could hand that ranking a bar with nothing left to rank.
#
# A MINOR SIXTH, and the number is the ear's, read off a blind A/B over the pair of readings
# this clearance does and does not change: gaps of 1, 2 and 5 semitones were rejected ("the
# two parts stop being two things"), a gap of 8 accepted without comment ("a clear minor
# sixth below"). An octave was tried first and REFUSED on the same evidence -- it lifts lines
# that were already clear, breaking a descending sequence at its seam and spending the piece's
# ceiling mid-episode. The smallest imperfect consonance that reads as separation rather than
# adjacency (#0244 A/B, 2026-08-01).
#
# Why a held note needs it at all: a held note sitting a tone above thirty-two
# re-articulations a bar is not heard as a voice, it is heard as part of the churn -- on a
# plucked keyboard it has largely decayed before the next attack, so a melody placed inside
# the figure's own octave "is a shape you can see and cannot hear" (Bob, blind A/B,
# 2026-08-01). It is SYMMETRIC (#0264): the note ranking applied it only under a bass-led
# figure, on the premise that "a high figure over a slow bass is already a wide, idiomatic
# spacing" -- and the blind ear then found the collision in a SOPRANO-led span, which is what
# refuted the premise. Both directions now clear.
FIGURATION_SUPPORT_CLEARANCE: int = 8

# --- Sounding-surface feasibility reserves (register_authority_specs.md S10, S12 risk 5) ---
# Two ceiling reserves the register frame's window `hi` must keep so the SOUNDING surface --
# not just the seated note -- stays in compass (design S12 risk 5). Both are physical bounds
# (D018-legal), read by register_script_solve's window construction AND their emission sites.
#
# CHROMATIC_RAISE_SEMITONES: an applied-dominant leading tone is spelled a semitone up AFTER
# seating (realizer.spun_parallel), so a raised-pc slot at the compass ceiling overshoots by
# this much unless the window reserves it. Promoted from spun_parallel._CHROMATIC_RAISE_SEMITONES
# (its former single-module private home) so both the reserve and the emission read one value.
CHROMATIC_RAISE_SEMITONES: int = 1
# ORNAMENT_HEADROOM_ST: a trill's upper auxiliary sounds up to a whole tone (raised) ABOVE the
# trilled note, expanded at render time with no compass clamp -- so an ornament-bearing slot at the
# ceiling sounds over it unless the window reserves this. Both the reserve (register_script_costs)
# and the emission site (output.ornament_realise._upper_auxiliary, which bounds the auxiliary step
# 1 <= step <= ORNAMENT_HEADROOM_ST) read this one value (finding #0336).
ORNAMENT_HEADROOM_ST: int = 2

# A RELIEF bar's augmentation: the spun cell's notes are this many times longer, so the bar
# breathes with about half a running bar's notes (a 16th figure breathes in 8ths;
# planner_authority_measurements.md S10). Cross-module by necessity, not preference: the
# realizer APPLIES it (spun_elaboration.bar_rhythm_cell) and the planner must PREDICT it
# (relief_schedule.relieved_bar_statable gates a drawn relief bar on the onsets the
# augmented cell leaves for the slot's quality tones, S10.4), and neither may import the
# other, so the one number lives here.
FIGURE_RELIEF_AUGMENT: int = 2

# Which of a spun span's CHORD WINDOWS carry the planned ROOT PIN (#0381, the operator's
# 2026-09-21 ruling; docs/Tier3_Design/root_pin.md). The root-statement decision -- which voice
# sounds each slot's root, and on which onset -- is ONE decision (L017) and used to have FIVE
# inline homes in the executor. It is now a per-family rule the PLANNER stamps on every spun span
# (planner.root_pin.stamp_root_pins) and the second-voice families READ, so nothing re-derives it.
# The family's own first onset inside a pinned window is the anchor; these values say WHICH
# windows are pinned. Normative closed set, read by the domain (RootPinRule validation), the
# planner (the family table) and the realizer (the per-window resolve), so it lives here.
ROOT_PIN_WINDOW_EVERY: str = "every"          # every chord window -- the held support, the
                                              # suspension support and the leaping bass
ROOT_PIN_WINDOW_BAR_START: str = "bar_start"  # only a window that STARTS its bar -- the moving
                                              # peer, whose mid-bar window is a LINE onset onto
                                              # the new chord and carries no root obligation
                                              # (prelude_break_plan.md S5.3, the B3 refit (f))
ROOT_PIN_WINDOW_NONE: str = "none"            # no planned root at all -- the locked parallel-6th
                                              # shadow, which has no root term to key
ROOT_PIN_WINDOW_TONIC: str = "tonic"          # only a window whose chord is its local key's TONIC
                                              # (function T on the key's own root) and that starts
                                              # on a metrical strong beat -- the imitative
                                              # episode's bass (operator ruling 2026-09-28: a home
                                              # chord on a downbeat or half-bar stands on its root)
ROOT_PIN_WINDOW_RULES: frozenset[str] = frozenset(
    {ROOT_PIN_WINDOW_EVERY, ROOT_PIN_WINDOW_BAR_START, ROOT_PIN_WINDOW_NONE, ROOT_PIN_WINDOW_TONIC})

# ---------------------------------------------------------------------------
# Periodic gait surface (the minuet tune + accompaniment, M2 Probe 2b)
# ---------------------------------------------------------------------------
# The dance surface: a singable MELODY, the formation's first part, over a light
# supporting BASS, its foundation (gait.gait_parts), in place of the figure-over-bass.
# The melody is a motif-rhythm walk arching across each phrase; the bass is laid by
# gait_bass._gait_bass_line, with gait_walk_line._walk_parallel as its parallel guard.
# All deterministic (A005); the motif rhythm is COMPUTED from the partition engine, not
# predefined (#0073 lesson). The two parts' seat targets are Form data
# (data/seat_targets/gait_2v.yaml, named by gait.gait_parts.SEAT_TARGETS; the parts core's K11).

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
# The motif: the recurring rhythmic cell that makes the melody a tune (one cell
# per piece, restated every statement bar; a cadence bar lengthens its close).
# A count window, not a fixed pattern -- the cell is chosen from the engine.
GAIT_MOTIF_COUNT_RANGE: tuple[int, int] = (3, 4)

# ---------------------------------------------------------------------------
# Harmonic ground -- written for the variation / ground Form (the chaconne, M3)
# ---------------------------------------------------------------------------
# That Form is excised; the chaconne build described below is its history.
# GROUND_DEGREES outlived it as the default `ground:` a brief resolves
# (brief_resolver._resolve_ground_degrees), which the canon Forms read.
# genre_pluralism.md S4/S9 (design doc retired at 6d27e2b8): the most
# engine-native model. A fixed harmonic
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
# The variation arc and melody constants that followed (GROUND_VARIATION_DENSITY_RANGE,
# GROUND_MELODY_MIN_DURATION, GROUND_MELODY_PEAK_FRACTION, GROUND_MELODY_ARCH_PEAK_STEPS) were
# deleted 2026-09-15 (#0375): the ground renderer that read them left with the variation Form, and
# nothing read them after it.

# Three-voice texture (three_voice_texture.md T1b sub-step 3). An interior
# (middle) voice carries no skeleton line -- it is a computed free line layered
# against the frozen outer pair (D005). It still needs a pl-zero anchor for the
# layering solve; it is anchored on the tonic (degree 1) inside its own
# register, and its per-repetition opening/closing knots return to that anchor.
MIDDLE_VOICE_ANCHOR_DEGREE: int = 1


# The compound-melody carrier (Device E, duetto_genre.md S3.3b) needs three bars of two
# bands to read as two implied voices: a shorter episode states the axis once and sounds as
# one decorated line. A feasibility bound of the carrier, so it gates which LINK gap of the
# imitative development can host it (fingerprints W1: no parity, no gap index -- the device
# is chosen by what the gap IS and whether it is long enough to carry it).
# Raised from 3 to 5 (operator 2026-11-29: the duetto sounds modern). The carrier's root-fifth swing puts bare octaves,
# fifths and fourths on the beat (45% of beat verticals against Bach's 25%, `duetto_020`), so it hosts only the
# LONGEST relief; a shorter link takes the compact third-bearing arpeggio (BWV 779 bars 12-14).
COMPOUND_LINK_MIN_BARS: int = 5
