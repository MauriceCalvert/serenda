"""Figuration, gait, ground, and imitative-model constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
prelude figuration model (docs/Tier3_Design/prelude_probe.md), the periodic
gait surface (M2), the variation/ground surface (M3), the imitative-model knob
vocabularies, and the three-voice middle-voice anchor.
"""
from fractions import Fraction
from typing import NamedTuple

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

# Harmonic-shape selector for the figuration model (opt-in per genre YAML). "cycle"
# (default) is the historical per-span descending-fifths walk (byte-identical); "wtc_arc"
# is the whole-body single tonic-anchored arc -- a tonic-prolongation head, one directed
# excursion, a dominant pedal and a tonic close (846; wtc_prelude_analysis) -- chosen for
# the WTC prelude so the harmony reposes and travels instead of churning one root per bar.
HARMONIC_SHAPE_DEFAULT: str = "cycle"
VALID_HARMONIC_SHAPES: frozenset[str] = frozenset({"cycle", "wtc_arc"})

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


class _FigureShape(NamedTuple):
    """One seed-selectable broken-chord SHAPE for the arpeggio family
    (seed_must_vary_everything, operator 2026-07-20). Generalises the three
    scalar figure constants above into a per-variant record so two seeds trace a
    genuinely different arpeggio, not only a different harmony/register. All four
    fields are DETERMINISTIC given the variant index (A005: the planner draws the
    index, the renderer reads the table). *ladder* = the diatonic chord-tone
    offsets voiced above the base (root/3rd/5th/... , capped at the 10th so the
    top stays within PIECE_MAX_SPACING_SEMITONES); *peak_indices* / *trough_indices*
    = which ladder rungs are candidate emergent-melody extremes for a soprano-led
    (peak, above) vs bass-led (trough, below) figure; *wave* = the interior
    arpeggiation role order over the resolved 3-tone [anchor=0, mid=1, peak=2]
    stack. The bar ALWAYS opens on the peak and closes on the anchor
    (_bar_figure_notes forces wave_roles[0]=2, wave_roles[-1]=0), so every shape
    keeps the imperfect-endpoint seam invariant (D013) whatever its interior."""
    ladder:         tuple[int, ...]
    peak_indices:   tuple[int, ...]
    trough_indices: tuple[int, ...]
    wave:           tuple[int, ...]


# The seed-selectable arpeggio shapes. Index 0 reuses the historical constants
# VERBATIM, so figure_variant 0 (the default / no-opt-in) is byte-identical to
# the pre-variety engine. Each entry is validated at import (a wave role must
# index the 3-tone stack; the ladder must open on the root and stay <= the 10th;
# the peak/trough indices must be real ladder rungs). Read by figuration_arpeggio.
FIGURATION_FIGURE_SHAPES: tuple[_FigureShape, ...] = (
    _FigureShape(
        FIGURATION_CHORD_TONE_LADDER, FIGURATION_MELODY_PEAK_INDICES,
        FIGURATION_MELODY_TROUGH_INDICES, FIGURATION_FIGURE_ROLE_WAVE,
    ),  # V0 -- the rocking peak-mid-anchor-mid wave over the 1-3-5-8-10 stack (today)
    _FigureShape(
        (0, 2, 4, 7, 9), (2, 3, 4), (0, 1, 2), (2, 0, 1, 0),
    ),  # V1 -- wider interior leaps (peak, anchor, mid, anchor): a springier broken chord
    _FigureShape(
        (0, 2, 4, 7, 9), (3, 4), (0, 1), (2, 1, 0, 2),
    ),  # V2 -- brighter ceiling (peak from the octave/10th), interior climbs back toward it
    _FigureShape(
        (0, 2, 4, 7), (2, 3), (0, 1), (2, 1, 0, 1),
    ),  # V3 -- compact triad-plus-octave (drops the 10th): a tighter, closer register
)
FIGURATION_FIGURE_VARIANT_COUNT: int = len(FIGURATION_FIGURE_SHAPES)

# Falsifiable import-time guard (E007): a malformed shape must be caught at load,
# not produce a bad note at render. Each is asserted so a future hand-authored
# entry cannot silently break the stack contract or the spacing cap.
for _shape in FIGURATION_FIGURE_SHAPES:
    assert _shape.ladder and _shape.ladder[0] == 0 and max(_shape.ladder) <= 9, (
        f"a figure shape's ladder must open on the root (offset 0) and reach no "
        f"further than the 10th (offset 9) to stay within the spacing cap; got "
        f"{_shape.ladder}"
    )
    assert all(role in (0, 1, 2) for role in _shape.wave) and _shape.wave, (
        f"a figure shape's wave roles must index the 3-tone [anchor,mid,peak] "
        f"stack (0/1/2); got {_shape.wave}"
    )
    assert all(0 <= i < len(_shape.ladder) for i in _shape.peak_indices) and (
        all(0 <= i < len(_shape.ladder) for i in _shape.trough_indices)
    ), (
        f"a figure shape's peak/trough indices must be real ladder rungs of "
        f"{_shape.ladder}; got peaks={_shape.peak_indices}, "
        f"troughs={_shape.trough_indices}"
    )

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
# arpeggio (broken_chord) and chromatic are the original two; walk (walking_bass)
# and scalar (passaggi) are the genre_taxonomy.md Phase 2 additions; chordal
# (homophonic block chords) is the Phase 4 sectional-contrast surface; pedal (a
# broken-chord figure over a held tonic drone) is the pedal-point idiom; suspension
# (a descending 7-6 chain of prepared suspensions, durezze e ligature) is the
# suspension_chain idiom; spun_gesture (a mined head gesture -- shape AND coupled
# rhythm -- tiled to fill each chord and sequenced through travelling harmony) is the
# prelude-arch's invariant SPIN cell (composition_model.prelude_arch). Each is a
# distinct figuration surface; the figure idioms
# are selectable via `--idiom`, and the sectional Form assigns a family PER SPAN
# (FigurationSpec.figure_family).
# head_descent (a bare descending-tetrachord crotchet HEAD -- the device-schedule prelude's
# opening announcement before the spin engages, operator ear 2026-07-15) is a model-authored
# framing family, like chordal for the plagal tag.
# spun_thread (the fortspinnung WHEEL, design 4): the fort-zone spin model rides a
# chord-tone ladder in uniform running semiquavers, THREADED across the barline (step_below
# + refold) over an active descending-fifths bass -- the circle-of-fifths rosalia the poor
# per-bar-re-anchored spun_gesture could not spin.
VALID_FIGURE_FAMILIES: frozenset[str] = frozenset(
    {"arpeggio", "chromatic", "walk", "scalar", "chordal", "bariolage", "pedal",
     "suspension", "spun_gesture", "spun_dialogue", "spun_parallel", "spun_suspension",
     "head_descent", "spun_thread"})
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

# Semitones of vertical clearance the spun span's two lines keep from each other -- ONE
# number read at BOTH layers that decide the pitch (#0264): the SEAT chooses the pair of
# octaves so the two are born this far apart (figuration_spun_seat._support_octave), and the
# support's chord-tone ranking keeps them so (figuration_spun_support._clears_the_figure).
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

# The bass idiom closed set (figuration/fortspinnung). "none" (the default,
# byte-identical) is the active descending-fifths walk under a normal spun
# contour; "pedal_leap" is the Rameau clavecin carrier-swap-tied pedal+leap bass
# -- the LOW-register line alternates a SUSTAINED PEDAL (the soprano-led wheel
# span, its low walk held on the chord root per bar) with a WIDE-LEAP ARPEGGIO
# (the bass-led span, its low figure riding a leap-arch contour). Normative
# closed set, read by the brief resolver, the domain (spec validation) and the
# spun_thread renderer, so it lives here per the constants law.
BASS_IDIOM_DEFAULT: str = "none"
BASS_IDIOM_PEDAL_LEAP: str = "pedal_leap"
VALID_BASS_IDIOMS: frozenset[str] = frozenset({BASS_IDIOM_DEFAULT, BASS_IDIOM_PEDAL_LEAP})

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
