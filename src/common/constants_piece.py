"""Piece-checker, MIDI, and render-mix constants (facade group).

Re-exported by `common.constants`; import from there, not from this module
directly. Grouped verbatim from the original single constants module: the
piece-checker vocabulary (docs/Tier4_Specs/piece_checker.md), the shared MIDI
constants (the data-byte bounds and the keyswitch arm's reserved velocity), and the
render-mix bounds (docs/Tier4_Specs/render_mix.md).
"""
from fractions import Fraction

# ---------------------------------------------------------------------------
# Piece-level checker (docs/Tier4_Specs/piece_checker.md)
# ---------------------------------------------------------------------------

# Semitone interval classes (mod 12) consonant between two voices.
# The fourth (5) is dissonant in two-voice texture, matching the
# degree-class standard the generators enforce (CONSONANT_INTERVAL_CLASSES
# in subject_generator/sg_constants.py), not the looser exordium ear tool.
PIECE_CONSONANT_SEMITONE_CLASSES: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})

# The perfect-fourth interval class (mod 12). Dissonant between a BARE pair (above),
# but CONSONANT when it sits over a third -- a 6/3 triad -- where the fourth is the
# upper two notes of a first-inversion chord (R2.6(a), #0100, design S8 nvoice_cs2_source.md
# sec 4.3). Deliberately NOT added to PIECE_CONSONANT_SEMITONE_CLASSES: a two-voice fourth
# stays dissonant; the chord-context relaxation fires only when a THIRD voice sounds a third
# below the fourth's lower member, so the two-voice checker/solver stay byte-identical.
PIECE_FOURTH_SEMITONE_CLASS: int = 5

# The third interval classes (minor 3, major 3) that make a fourth chord-supported:
# some other sounding voice a third BELOW the fourth's lower member is the root/third of a
# 6/3 triad (R2.6(a)). Read by BOTH the checker (piece_checker_consonance.chord_context_consonant)
# and mirrored on the solver (law_dissonance), so the two agree (feasible = legal).
PIECE_THIRD_SEMITONE_CLASSES: frozenset[int] = frozenset({3, 4})

# Perfect interval classes for the parallel-perfects check (D013).
PIECE_PERFECT_SEMITONE_CLASSES: frozenset[int] = frozenset({0, 7})

# The RUB interval classes (mod 12): a minor 2nd, a major 7th, a minor 9th, any compound -- the
# harshest two-voice dissonance, a semitone apart in pitch class. The DCP stretto scan costs it
# (subject_dcp_stretto_points) and the moving peer ranks a note forming it against the figure
# below every note that does not (spun_vertical.semitone_rub_pcs, prelude_voices.md S1.0 C30).
PIECE_RUB_SEMITONE_CLASSES: frozenset[int] = frozenset({1, 11})

# Boundary notes each side of a seam that the AT-SOURCE parallel veto tests (D013).
# A seam veto hands find_pair_parallels the CLOSING notes of one bar/span together with
# the opening notes of the next; it needs enough of the closing side to yield the last
# vertical before the boundary, and four notes is one beat of running semiquavers -- the
# fastest currency the spun families write. ONE seam authority (L017): the one seam carry
# (realizer/seam_carry, prelude_voices.md S10 S1.5b R0) reads it for every boundary it
# measures -- a span's close, a spun span's chord window, and the opening a pedal span's
# seam log reads -- where the two carries it replaced (the VM route's SpanCarry and the
# spun families' SpunCarry) each read it and had to agree.
PARALLEL_SEAM_TAIL_NOTES: int = 4

# Maximum melodic step in semitones (R015 "by step" = major second or less).
PIECE_STEP_MAX_SEMITONES: int = 2

# masked_resolution's equidistant relaxation (operator ruling 2026-08-24): a masking voice EXACTLY as far as the
# leap-resolution is spared -- the ear has no proximity cue to prefer the phantom -- but only when the two are not
# VERY close: an equidistant masker WITHIN this many semitones still flags. Strictly-nearer maskers always flag.
# Shared by the detector (checker.piece_checker_proximity) and the constructed countersubject's envelope, which
# anticipates it at source (counterpoint.cs_build_clash).
PIECE_MASK_EQUIDISTANT_MIN_SEMITONES: int = 4

# The four inverse-contract thresholds shared by the figure-shape ANALYSER
# (analysis/device/figure_run.py) and the figuration REALIZER
# (src/realizer/realize_contract.py). They carry cross-package normative force:
# they bind the analyser's `figure_shapes.classify` and the realizer's
# `assert_run_realizes` to ONE inverse contract, so a realized run re-DETECTs as
# the figure it was told to emit (recipe_driven_realizer.md S4.0). Hoisted here
# (beside PIECE_STEP_MAX_SEMITONES, which figure_run already imports) so neither
# package imports the other (A009) and neither re-declares the value (L002/L017).
PIECE_LEAP_MIN_SEMITONES: int = 3   # a melodic leap = a minor third or wider
FIGURE_RUN_MIN_NOTES: int = 3         # a figuration run needs >= 3 notes to count
FRAME_DENOM_MAX: int = 4            # rhy denom <= 4 (quarter+) = the sustained frame
FIGURATION_DENOM_MIN: int = 8       # rhy denom >= 8 (8th+) = the figuration band

# Minimum duration (whole-note units) for a note to count as a structural vertical under
# R015 -- the harmonic WEIGHT FLOOR. A note briefer than this that merely sounds on a beat
# is melodic figuration (a passing/turn note brushing the beat), not a harmonic member: it
# is inaudible as a vertical and is not flagged as an unprepared dissonance. A dissonance is
# assessed only when BOTH sounding notes carry at least this much weight. LOWERED from a
# quaver to a SEMIQUAVER (operator ruling 2026-08-19): a clashing 1/16 IS audible -- two
# figured two-voice lines colliding on 16ths, which the old 1/8 floor let pass -- so only a
# 1/32 is now brushed off as ornament. This is ONE concept: the checker's dissonance/
# exposed-second sensitivity, the solver's weight gate (melodic_types.weight_cells) and the
# realizer's chord-tone snap (spun_cell) all read it, so they stay consistent (feasible =
# legal); changing it here moves all three together.
PIECE_VERTICAL_MIN_DURATION: Fraction = Fraction(1, 16)

# Spacing GUIDE between adjacent voices, in semitones, used by the GENERATORS
# (arpeggio voicing/walk, cadence-octave planning, ground variation) to keep a
# voicing reasonable. It is NOT a checker verdict: the operator removed the
# spacing-ceiling gate 2026-07-11 because Bach's own WTC preludes routinely
# exceed it (pooled p99 = 36 st, max 44; all 48 breach 30), so it flagged real
# music. Wide two-voice spacing is judged by the ear now, never this proxy.
PIECE_MAX_SPACING_SEMITONES: int = 30

# Fault vocabulary emitted by check_piece.
# #0399: the intervals a FINAL sonority admits above its bass, as classes so compounds come with
# them -- unison/octave, minor and major third, perfect fifth. Shared with
# `analysis.harmony.final_sonority`, the census that calibrated it against Bach, so the rule and
# its measurement can never drift apart (A007). The rule's OTHER clause -- the bass on the final
# slot's root -- is deliberately NOT implemented: it reads a planned harmonic grid, Bach's did not
# survive him, and it is unmeasurable on the corpus (#0399).
PIECE_FINAL_SONORITY_CLASSES: frozenset[int] = frozenset({0, 3, 4, 7})

PIECE_FAULT_KINDS: frozenset[str] = frozenset({
    "parallel_perfect",       # D013
    "unprepared_dissonance",  # R015
    "range",                  # voice outside instrument range
    "ground_mismatch",       # the realised ground disagrees with the formal plan
    "literal_repeat",         # same set of notes repeated identically 3+x (ruling 2026-07-11)
    "source_copy",            # a run of the line matches the genre's study source (chaconne/_readme.md S8.6)
    "span_boundary",       # R016
    "unwarranted_chromatic",  # L007/L010 as amended (OD-1/B2)
    "cross_relation",         # R014 class 4 (v1_3_plan item 6)
    "voice_crossing",         # L004, persistent, outside exemptions
    "voice_unison",           # #0325: two independent voices collapse to one pitch (L004 boundary)
    "exposed_second",         # #0062: weak-beat vertical 2nd, a voice leap-isolated
    "parallel_seconds",       # two voices moving together a 2nd (or 7th) apart into another (toccata.md S6cc)
    # The notes against the PLANNED chord (operator ruling 2026-08-07). Every kind
    # above polices the voices against EACH OTHER; these two are the only ones that
    # read slot.chord_pcs, which no rule read before.
    "chord_not_stated",       # a planned chord tone never sounds in its slot
    "unrooted_arrival",       # a structural arrival is inverted (bar 1, key arrival, cadence)
    "bar_shape_repeat",       # a voice's contour OR rhythm constant > 2 bars (ruling 2026-08-14)
    "monotone_pitch_field",   # S10.6: a >= 32-bar movement sounds < 10 distinct pitch classes
    "final_sonority",         # #0399: the last chord is not a triad over its bass
    # #0491, the repeat-run law of an unaccompanied bowed line
    # (checker.piece_checker_repeat_runs). Both kinds are silent on every other texture.
    "dead_repeat",            # a pitch sounds 3+ times running off an open string, or 4+ at all
    "unseated_repeat",        # a pitch restated inside ONE beat, where the family's repeat is a seam
    # W4 (docs/Tier4_Specs/fingerprints_w4_octaves.md, checker.piece_checker_beat_octaves).
    "beat_octaves",           # octave/unison on two consecutive beats with a voice moving between
                              # them -- invisible to D013's common-offset walk
    # The metric class (docs/Tier4_Specs/metric_parallels.md, checker.piece_checker_beat_octaves):
    # delegated rulings 2026-09-25 (beat-parallels lane, Chaz root 3 of N-voice S1.6).
    "metric_parallels",       # similar perfects or contrary octaves on consecutive beats or beat
                              # subdivisions, both pitch classes moved, that neither D013 nor W4
                              # already reports
    # Emitted by check_piece and tiered (PIECE_CADENCE_SCOPED_KINDS below), but missing from this
    # vocabulary until W4: the tier-partition assert after PIECE_WARNING_KINDS is what now refuses
    # such an omission at import.
    "masked_resolution",      # S16.4: a dissonance leaps away while another voice lies nearer
    "exposed_second_over_sustain",  # #0313: a 2nd attacked over a sustain, left without a step
    "unresolved_struck_second",     # a 2nd struck in two voices at once that neither resolves by step
    # The PART kinds (docs/Tier3_Design/nvoice_parts.md S5.3-S5.4, checker.piece_checker_parts; the parts core's
    # K9d): two parts on DIFFERENT bodies, read the parts census's way (their tops, its slice clock).
    "part_fusion",            # a fused run longer than the formation's fusion_max_bars (lockstep, in one octave)
    "part_collision",         # >= 2 unison joint attacks running, or a unison held past collision_max_beats
    # The PLAN-versus-SURFACE part kinds (S5.4; T1d.2g, checker.piece_checker_handoffs): a planned mark or turn heard.
    "unmarked_handoff",       # a planned entry rest the incoming part sounds inside
    "part_never_leads",       # on a rotation-law plan, a part with no surface tenure by the onset proxy (NPC S5)
    "hand_reach",             # a moment one player's two hands cannot hold (checker.piece_checker_hand_reach)
})

# D012 severity tiers (v1_3_plan item 10, ruled 2026-06-11): the
# criterion-2 gate counts ERRORS only; warnings stay on the
# dashboard. The kinds here gate UNCONDITIONALLY at the piece level; the
# CADENCE-SCOPED kinds (PIECE_CADENCE_SCOPED_KINDS below) gate only inside
# an authentic-cadence span (never apply Fux-strict rules uniformly across
# all phrase positions -- D012).
PIECE_ERROR_KINDS: frozenset[str] = frozenset({
    "range",
    # A 2nd struck in two voices that NEITHER resolves (checker.piece_checker_struck_second): Bach 0 in the
    # inventions' and sinfonias' 1,018 bars -- an error tier refusing none of him. Hard at the weave's own gate too
    # (weave_gate.WEAVE_HARD_KINDS), never at the subject certify gate (PAIR_GATE_HARD_KINDS: a frozen library).
    "unresolved_struck_second",
    # #0399, operator tier ruling 2026-09-21. A piece ending on a bare fourth is not fit to
    # audition, and one shipped with 0 errors and 0 warnings (#0387, sarabande Am/1022). Measured
    # over 312 canonical movements read from ALL sounding pitches (not per-voice lines, which
    # discarded 159 double-stopped endings): the rule refuses 6.4% of real Bach, inside the 0-10%
    # band #0399 predicted, so it is not stricter than Bach. Deliberately NOT in
    # TWO_VOICE_HARD_ERROR_KINDS: the fragment gates call check_piece on spans whose last note is
    # not a close, and they filter by kind, so the fault never reaches them.
    "final_sonority",
    "ground_mismatch", # a planned ground did not sound exactly
    "literal_repeat",   # a set of notes played identically 3+x in a row (ruling 2026-07-11)
    # A run of the top line's moves that the genre's study source also sounds (chaconne/_readme.md S8.6): the run
    # is one token longer than any the source shares with the 72 other solo-string movements, so only a copy
    # reaches it. Composing from a named piece is what R10 forbids.
    "source_copy",
    # #0491. CATEGORICAL over the rule's own spec family (BWV 1007/1008/1009): a stopped pitch
    # sounds three times running 0 of 2283 onsets, and no pitch sounds four times running 0 of
    # 2283. An error tier is what this checker reserves for what Bach essentially never does, and
    # this is 0 of 2283 twice over. Blind Bob refused an error-clean prelude on it unprompted --
    # "three separate bow strokes on one unchanging pitch for no harmonic reason".
    "dead_repeat",
    "span_boundary",
    "unwarranted_chromatic",
    # parallel_perfect / voice_crossing / voice_unison were ERROR here; all three are now
    # PIECE_WARNING_KINDS. DEMOTED (operator ruling 2026-08-28): measured over the 14 real
    # 2-part Bach inventions the checker fires them as errors 16 / 10 / 5 times (corpus_check
    # over canonical.db, docs/Tier3_Design/checker_bach_calibration.md) -- Bach commits all three
    # routinely in two-part writing (passing parallels, idiomatic hand-crossing, momentary
    # unison), so gating an audition on them demands the output be STRICTER than Bach. They now
    # inform and steer but never gate. (voice_crossing had been promoted to error 2026-08-22;
    # this reverses that on the corpus evidence.) chord_not_stated / unrooted_arrival were
    # likewise demoted earlier (2026-08-26, "perfection is not reachable").
})

# ENDING-SCOPED piece faults: their verdict is ABOUT the piece's close, so only a gate holding the
# WHOLE piece can own them. `check_final_sonority` reads the latest onset of whatever notes it is
# handed; a FRAGMENT gate -- one judging a mid-piece span -- would read that span's arbitrary
# stopping point as an ending. #0399 stated this in prose and then enumerated the fragment gates by
# HAND ("deliberately NOT in TWO_VOICE_HARD_ERROR_KINDS ... they filter by kind"), which works only
# for a gate that filters by an ALLOW-list. The entry realisation gate
# (`planner.entry_planner_build._search_anchor_grid`) filters by a DENY-list and was missed: it
# scored a phantom ending error against every re-delayed stretto candidate, and since errors are the
# FIRST term of its ranking key the paralleling canonical delay (0 errors, 8 parallel warnings) beat
# every parallel-free re-delay (1 phantom error). That is the rule this set makes executable, so the
# next fragment gate cannot miss it. Nothing here infers "is this a fragment" from the NOTES -- the
# gate knows what it is holding, which is #0399's own requirement.
PIECE_ENDING_SCOPED_KINDS: frozenset[str] = frozenset({"final_sonority"})
assert PIECE_ENDING_SCOPED_KINDS <= PIECE_FAULT_KINDS, (
    "an ending-scoped kind must be a kind check_piece actually emits"
)

# CADENCE-SCOPED piece faults (D012): an ERROR only when the fault onset lies inside an
# authentic-cadence span, a warning elsewhere -- _assign_severities tiers them by cadence
# window. They are NOT in PIECE_ERROR_KINDS (which gates unconditionally). D012 forbids
# applying a Fux-strict rule uniformly across all phrase positions.
#   * unprepared_dissonance (R015): dissonance preparation is REQUIRED at authentic cadences.
#   * masked_resolution (S16.4) and exposed_second_over_sustain (#0313, S13/S16.4): fast 2-voice
#     figuration idiomatically sheds a leading tone by leap / brushes a weak-beat 2nd, and Bach
#     produces both freely away from cadences (~4.7 masked/movement in the gold-standard 2-voice
#     corpus, ~0.4 exposed). Cadence-scoped by operator ruling 2026-08-23 (the E010 tier decision
#     is his), revising the 2026-08-19 "global error, keep global" ruling that D012 always
#     forbade for a Fux-strict rule. They STAY hard at the two-voice subject/seat gates
#     (TWO_VOICE_HARD_ERROR_KINDS / PAIR_GATE_HARD_KINDS below), which are context-free and
#     cannot tell a cadence from a non-cadence position.
PIECE_CADENCE_SCOPED_KINDS: frozenset[str] = frozenset({
    "unprepared_dissonance",
    "masked_resolution",
    "exposed_second_over_sustain",
})
# The subset of the cadence-scoped kinds that are SILENT off a cadence -- Fux-strict only at an
# authentic cadence, and idiomatic ELSEWHERE (things Bach does regularly in two voices: masked
# leap-resolutions ~4.7/movement, unprepared weak/strong dissonances in running figuration). Inside
# an authentic-cadence span they still gate as an error; outside one, on a real (span-carrying)
# piece surface, they are DROPPED entirely rather than warned (operator ruling 2026-08-24: no
# warning for what Bach does regularly). exposed_second_over_sustain is deliberately NOT here -- it
# is a genuine ugliness (#0313), kept as an off-cadence warning. This does NOT touch the two-voice
# generation gates: those call check_piece with NO spans and read the fault by KIND, so a
# no-span read still surfaces these (they keep steering the seat search away from them). Every WEAVE's
# block and final gates do admit them, with the exposed 2nd over a sustain, off its interior cadences
# (weave_gate.relaxed_kinds: fugue4 step 5, 2026-10-03; the three-part weaves since 2026-10-06).
PIECE_CADENCE_SILENT_OFF_KINDS: frozenset[str] = frozenset({
    "unprepared_dissonance",
    "masked_resolution",
})
assert PIECE_CADENCE_SILENT_OFF_KINDS <= PIECE_CADENCE_SCOPED_KINDS, (
    "silent-off-cadence kinds must be a subset of the cadence-scoped kinds"
)
PIECE_WARNING_KINDS: frozenset[str] = frozenset({
    "cross_relation",   # R014 class 4 (v1_3_plan item 6)
    "exposed_second",   # #0062: never a gate -- informs and steers the generators
    "parallel_seconds", # toccata.md S6cc: Bach median 0 per 100 notes (WTC four-voice fugues, at most 0.68) -- a cost
                        # that steers every search through checker.fault_cost, never a gate
    "bar_shape_repeat", # a single voice's shape unvaried past a transposed repeat -- monotony,
                        # never a gate (the spine's max-2 invariant, ruling 2026-08-14)
    # #0491's seam clause: 11 of the family's 13 runs of two straddle a beat or a bar line, which
    # is a strong habit and not a law, so it steers and never gates -- the tier the two kinds above
    # it hold, and for the same reason.
    "unseated_repeat",
    "monotone_pitch_field", # S10.6: harmonic monotony over a >= 32-bar movement -- like
                        # bar_shape_repeat it informs and steers, never gates (rejects 3% of real
                        # Bach, so not an error tier; promote only on an operator ruling)
    "beat_octaves",     # W4: octaves on consecutive beats with a voice moving -- informs and
                        # steers, never gates; promote only on an operator ruling (2026-09-18:
                        # warning). Bach's own per-piece rate is the ceiling (T3, beat_verticals).
    "metric_parallels", # the metric class minus D013's and W4's reports: a WARNING under the
                        # 2026-09-18 precedent (delegated ruling 2026-09-25) -- Bach writes it: the
                        # checker reports it 11 times in 7 of the 14 two-part inventions it checks
                        # (checker_bach_calibration.md S5, P1), so an error tier would be stricter
                        # than Bach. No seat prices it: the spun seat's price (metric_parallels.md
                        # C2) was analysed and not built.
    # Demoted from PIECE_ERROR_KINDS (operator ruling 2026-08-26, "perfection is not
    # reachable"). A slot whose planned chord tone never sounds, or a structural arrival
    # that lands inverted, is a harmonic-plan gap the root-pin machinery still tries to
    # close and still reports -- but it no longer gates the piece. See the demotion note
    # in PIECE_ERROR_KINDS above.
    "chord_not_stated",
    "unrooted_arrival",
    # Demoted from PIECE_ERROR_KINDS (operator ruling 2026-08-28, corpus-calibrated -- see the
    # demotion note in PIECE_ERROR_KINDS and docs/Tier3_Design/checker_bach_calibration.md). Bach
    # does all three in two voices, so they inform and steer but never gate an audition.
    "parallel_perfect",
    "voice_crossing",
    "voice_unison",
    # The PART kinds, WARNINGS at first (nvoice_parts.md S5.4, the W4 `beat_octaves` precedent): Bach's count is
    # measured before any tier (tools/research/nvoice_part_kinds_calibration.py, checker_bach_calibration.md's head note), and a
    # promotion to error is decided by Bob's read of the trio (T3, S10.6 item 11). In none of the gate sets below.
    "part_fusion",
    "part_collision",
    # The plan-versus-surface kinds stay WARNINGS for good (S5.4): the onset proxy is blind to long-note subjects.
    "unmarked_handoff",
    "part_never_leads",
    # A WARNING (lane C 2026-10-03): the body's span is Bach's p99 and he exceeds it in 12 of 19 WTC four-voice fugues;
    # the woven veto keeps the surface inside it by construction (playability_hand_reach).
    "hand_reach",
})
# THE TIER LIST IS A PARTITION of the vocabulary, checked at import (W4). `_assign_severities` trips
# on an untiered kind only when a fault of that kind is actually EMITTED, and nothing tied a tier to
# PIECE_FAULT_KINDS -- which is how masked_resolution and exposed_second_over_sustain were emitted,
# tiered and absent from the vocabulary at once. Every kind check_piece emits lives in exactly one
# tier; a new kind (the cello stage's, the next W's) registers in both places or the import fails.
assert not (PIECE_ERROR_KINDS & PIECE_WARNING_KINDS or PIECE_ERROR_KINDS & PIECE_CADENCE_SCOPED_KINDS
            or PIECE_WARNING_KINDS & PIECE_CADENCE_SCOPED_KINDS), (
    "a piece fault kind sits in two severity tiers -- give it exactly one")
assert PIECE_ERROR_KINDS | PIECE_WARNING_KINDS | PIECE_CADENCE_SCOPED_KINDS == PIECE_FAULT_KINDS, (
    f"the severity tiers and PIECE_FAULT_KINDS disagree on "
    f"{sorted((PIECE_ERROR_KINDS | PIECE_WARNING_KINDS | PIECE_CADENCE_SCOPED_KINDS) ^ PIECE_FAULT_KINDS)}"
    f" -- list every emitted kind in PIECE_FAULT_KINDS and in exactly one tier")

# W4's interval: a perfect octave or unison, as the semitone class it reduces to and the modulus it
# reduces by. One home for the checker's beat-octave predicate, the subject solver's law, the
# episode solver's term and T3's census (analysis.harmony.beat_verticals), so the rule, its prices
# and its ceiling cannot read two different octaves.
PIECE_OCTAVE_CLASS: int = 0
PIECE_OCTAVE_SEMITONES: int = 12

# The span-name prefix that marks an authentic-cadence span. Read by two checker
# modules (L002/L017: one home): `_assign_severities` tiers the CADENCE-SCOPED kinds
# inside such a span, and the #0325 unison check EXEMPTS a unison there (a cadential
# arrival where two voices converge on the tonic is idiomatic -- the species rule
# permits a unison on the final note -- not a mid-phrase texture collapse). The driver
# names its cadence spans with this prefix.
PIECE_CADENCE_SPAN_PREFIX: str = "cadence"

# --- Two-voice hard-fault standards (ONE home; were four hand-kept copies) ----------
# Piece-error kinds EXCLUDED when a two-voice gate aligns to the piece error standard.
# Two distinct reasons live here:
#   (1) kinds a bare TWO-VOICE combination cannot own: the per-bar harmonic-plan errors
#       (chord_not_stated / unrooted_arrival -- there is no third voice or planned chord to
#       state), the R016 structural span (span_boundary), and single-key spelling
#       (unwarranted_chromatic -- an abstract pair realises in one key);
#   (2) voice_crossing and voice_unison (#0325) -- a bare pair CAN cross or meet at a unison,
#       but the context-free two-voice gates (certify_slice.seat_faults, counterpoint.certify,
#       subject_dcp_statement_gate) call check_piece with NO spans and no scoring (the pair
#       input PAIR_DEFAULT, checker.pair_scope), so they cannot tell a PLANNED (crossing_exempt,
#       L004 invertible) meeting from an unplanned one.
#       Both therefore bite at the PIECE level (span-aware, driver-supplied spans) and, for
#       crossing, in the subject SOLVE (counterpoint.law_crossing), never here -- exactly the
#       deferral certify_slice's docstring already states (S15 step 2). Excluding them keeps
#       every two-voice / DCP gate byte-identical (voice_unison is a pure piece-level detector,
#       #0325, adding no new pair-gate rejection).
# Register-absolute `range` is NOT excluded here: it is suppressed at the CALL (voice_ranges)
# by the register-abstract gates, so the seat gate on concrete seated MIDI still keeps it.
TWO_VOICE_NON_ERROR_KINDS: frozenset[str] = frozenset({
    "chord_not_stated", "unrooted_arrival", "span_boundary", "unwarranted_chromatic",
    "voice_crossing", "voice_unison",
})

# The cadence-scoped hard kinds a bare pair CAN own (masked_resolution,
# exposed_second_over_sustain). They are cadence-scoped at the PIECE level
# (PIECE_CADENCE_SCOPED_KINDS, operator ruling 2026-08-23) but a bare two-voice pair judges
# them UNCONDITIONALLY: the context-free gates below pass NO spans, so they cannot tell a
# cadence from a non-cadence position and must stay strict -- exactly the reason
# unprepared_dissonance is re-added to PAIR_GATE_HARD_KINDS. (unprepared_dissonance itself a
# bare pair CANNOT resolve here without a downbeat context, so it is added only at the DCP
# pair gate, not here.)
TWO_VOICE_CADENCE_SCOPED_HARD_KINDS: frozenset[str] = frozenset({
    "masked_resolution", "exposed_second_over_sustain",
})

# THE two-voice GENERATION standard -- a LOCAL, self-contained literal (operator ruling 2026-08-28,
# "make them separate; TWO_VOICE_HARD_ERROR_KINDS must be local"). DECOUPLED from PIECE_ERROR_KINDS
# so relaxing the piece checker's audition tier (parallel_perfect / voice_crossing / voice_unison ->
# warnings, docs/Tier3_Design/checker_bach_calibration.md) leaves SUBJECT GENERATION UNCHANGED: a
# subject/answer pair is stated over and over, so it is still refused AT SOURCE (D010, generators
# prevent) on a parallel, an out-of-range seat, a literal repeat, or a strong-beat
# masked / exposed-2nd-over-sustain dissonance. This literal is byte-identical to the value the old
# PIECE_ERROR_KINDS-derived expression produced before the relaxation, so the generation/seat gates
# are unchanged. voice_crossing / voice_unison are deliberately absent -- a bare, context-free pair
# never owned them (they were the excluded kinds in TWO_VOICE_NON_ERROR_KINDS). The SINGLE set shared
# by the episode SEAT gate (counterpoint.certify_slice), the DCP invertibility certifier
# (counterpoint.certify) and the DCP statement gate (subject_generator.subject_dcp_statement_gate).
TWO_VOICE_HARD_ERROR_KINDS: tuple[str, ...] = tuple(sorted({
    "parallel_perfect",
    "range",
    "literal_repeat",
    "masked_resolution",
    "exposed_second_over_sustain",
}))

# THE DCP subject-pair gate: what the invertibility certifier (counterpoint.certify) and the
# statement gate (subject_dcp_statement_gate) reject a pair / its derivatives on. The two
# were identical hand-kept copies; merged here. It is the two-voice piece standard PLUS
# `unprepared_dissonance` -- which the piece standard drops as CONTEXTUAL (an error only in a
# cadence's bars, a warning elsewhere), but invertibility judges interval classes
# UNCONDITIONALLY: a struck fourth derived at the octave is a strong-beat dissonance whether
# or not it sits at a cadence, so a subject pair must reject it everywhere. The two-voice hard
# kinds it builds on already carry exposed_second_over_sustain and masked_resolution (via
# TWO_VOICE_CADENCE_SCOPED_HARD_KINDS -- they are cadence-scoped at the PIECE level since
# 2026-08-23 but hard here), the 2026-08-21 alignment that stops an exposed 2nd over a sustain
# being crowned a grail.
PAIR_GATE_HARD_KINDS: tuple[str, ...] = tuple(sorted(
    set(TWO_VOICE_HARD_ERROR_KINDS) | {"unprepared_dissonance"}
))

# The stricter SUBJECT-class bar (counterpoint.certify_slice.slice_faults / is_clean): a
# subject is the piece's DNA, so its abstract-anchor class check also rejects the warning-
# level clashes a transient episode tolerates -- the non-cadence unprepared dissonance and
# the #0062 exposed 2nd. Distinct from the piece standard above (which the episode SEAT gate
# uses); kept verbatim, relocated here so every two-voice fault-kind set lives in one home.
# W4's beat_octaves is deliberately in NONE of these three sets: it is a piece WARNING (ruling
# 2026-09-18) that the seats PRICE and never veto -- episode_exchange ranks by it, the pair solve
# pays beat_octave_cost -- and a kind here would turn the certify / seat gates into a veto. Only the
# subject solver's legal set forbids it outright (counterpoint.law_beat_octaves). metric_parallels
# (the metric class, delegated ruling 2026-09-25) is in none of them either, for the same reason:
# a warning that nothing vetoes and no seat prices (the spun seat's price, C2 of
# docs/Tier4_Specs/metric_parallels.md, was analysed and not built).
SUBJECT_CLASS_HARD_KINDS: tuple[str, ...] = (
    "parallel_perfect", "unprepared_dissonance", "exposed_second",
)

# ANY unplanned voice crossing is a fault (operator ruling 2026-08-22, restating a
# long-standing decision -- "we decided this long ago"): the lower-index voice sounding
# below the higher, of ANY duration, outside a crossing_exempt (PLANNED, L004 invertible)
# span, is illegal. The tolerance is therefore ZERO -- a passing moment of crossing is no
# longer excused. Read two ways off this one constant:
#   * the CHECKER (piece_checker_crossing) reads min_span = bar_length * fraction = 0, so a
#     crossing run of any length flags;
#   * the subject SOLVE (counterpoint.law_crossing) reads it as "forbid any crossed cell"
#     -- crossing_run_threshold clamps to >= 1 cell so a fraction of 0 never degenerates
#     into an empty CP-SAT clause (which would make every solve infeasible).
VOICE_CROSSING_MIN_BAR_FRACTION: Fraction = Fraction(0)

# Bounded coupling for pl-anchored octave assignment (item 7, OD-4):
# a vertical anchor target may pull a voice's opening pitch at most
# this far beyond its own register edges -- the relationship holds
# WITHIN the voice's territory instead of overriding it (#0015).
PL_ANCHOR_REGISTER_MARGIN_SEMITONES: int = 7

# General MIDI program stamped on every channel (v1_2_plan OD-2:
# instrument designation is score notation, S001-compatible). GM
# instrument 7 = harpsichord; program_change values are 0-based.
MIDI_PROGRAM_HARPSICHORD: int = 6

# The bounds of a 7-bit MIDI data byte (velocity, CC value, note number).
# Normative and shared by the render layer (target descriptors, the control-curve
# realisation, the CC/keyswitch emitter), so they live here rather than being
# re-stated per module (A007 / tiered-constants ruling).
MIDI_DATA_MIN: int = 0
MIDI_DATA_MAX: int = 127

# The keyswitch ARM's velocity in MIDI Serenda writes (docs/Tier4_Specs/performance_render.md
# S3.2): a switch note carries no audible velocity of its own -- it only selects a sample -- so
# the emitter (exordium_ccrender._append_keyswitch) writes it at 1, and that byte is the arm's ONLY
# mark in a `.human.mid`. The value is therefore RESERVED: no played note is ever written at it
# (exordium_shape.shape_for_render refuses one; the target and profile validators refuse a source
# that could produce one), and the readers of Serenda's own MIDI tell arm from note by velocity
# alone through `midi.midi_played`. 0 is not available: a note_on at 0 IS a release in MIDI.
# Foreign MIDI makes no such promise (the Bach corpus plays 601 notes at velocity 1), so readers of
# source MIDI keep `velocity > 0`.
KEYSWITCH_VELOCITY: int = 1
# The lowest velocity a PLAYED note may carry in MIDI Serenda writes: above the release (0) and
# the reserved arm (KEYSWITCH_VELOCITY).
MIN_PLAYED_VELOCITY: int = KEYSWITCH_VELOCITY + 1

# The whole MIDI note range as one (low, high) compass -- NO range constraint. Declared per
# voice by the register-ABSTRACT certifications (counterpoint.certify, the DCP statement gate,
# the weave tables), whose `range` fault would otherwise judge an abstract combination against
# an instrument's compass (the checker holds none: every caller bounds its voices, nvoice_parts.md
# S10.6 item 159); and the planner's walk-window
# sentinel for a bar the spun seat never reads. Each per-voice-count compass is BUILT from this
# value over its own voice ids
# (`dict.fromkeys(voices, FULL_MIDI_RANGE)`), never restated (L002, finding #0373).
FULL_MIDI_RANGE: tuple[int, int] = (MIDI_DATA_MIN, MIDI_DATA_MAX)

# The MUDDY FLOOR: below E2 a bass note is muddy (operator ruling 2026-08-31, B1 -> B2). The woven body's demud
# (`weave.weaver._demud`) lifts a note below it an octave where the lift stays in compass and gate-clean; the plan-
# fidelity stage check reads it to admit exactly those lifts, and FRAGEN's walk seats above it (design_fortspinnung.md
# S8.5.4 W2) so the demud never moves a walk note. One value, every reader (L002).
MUDDY_FLOOR_MIDI: int = 40

# ---------------------------------------------------------------------------
# Render mix (docs/Tier4_Specs/render_mix.md) -- the bounds shared by the
# instrument-mix / consort loaders AND the lead-timeline resolver, so they
# live here rather than in one module (tiered-constants ruling: a value reached
# by two sites is hoisted to the narrowest scope covering both; loader + resolver
# = common). A fill above 2.0 is an authoring slip, not a 3x overlap; the dB and
# trim bounds keep a faulty consort descriptor from driving the duck off a cliff.
# (The ceiling was 1 from 2026-09-15 to 2026-09-17, finding #0382: one temperament
# pitch-wheel bend per channel could not tune a note held into the next. The
# temperament moved into the patch, #0469, and the operator lifted the cap.)
MAX_FILL: float = 2.0           # played-length / inter-onset ceiling (a real rest != fill 0)
DUCK_DB_MIN: float = -24.0      # the deepest a duck level ride may pull a voice
LEAD_DB_MAX: float = 6.0        # the highest a lead level may sit
MAX_TRIM: int = 32              # the largest duck attack-bite velocity trim
MAX_RAMP_MS: float = 2000.0     # the longest lead<->duck handoff ramp (ms, tempo-indep)
# The house CC-emission grid, in points per whole note: a 16th-note grid. A render TARGET may name
# its own (`cc_resolution_per_whole`); this is what both it and a target-less render default to.
# Reached by the target loader and by the level-ride writer -- which emits the mix ride for EVERY
# render since #0482, including the velocity-path ones that name no target -- so it is hoisted
# here rather than kept private to either (the tiered-constants ruling).
DEFAULT_CC_RESOLUTION_PER_WHOLE: int = 16

PIECE_VALID_METRE_DENOMINATORS: frozenset[int] = frozenset({2, 4, 8, 16})


# The melodic LEAP/STEP cut, in semitones: a whole tone or less is a step, more is a leap.
#
# This is the CORPUS's own cut and it is not a preference. `tNoteDeco.leap_or_step` is written
# with it at decorate time (`corpus.tools.canonical.decorate_line`), so the value is baked into
# every canonical DB -- changing it silently re-labels 3.5 million stored notes and invalidates
# every measurement taken against them. Named here because two layers read it and L017 forbids
# them disagreeing: the corpus decorator that writes it, and `tools/research/probe_skip_chordtone.py` which
# compares Bach's notes to ours through it. (The #0404 chord-statement screen that would have made
# the realizer a third reader was refused -- `realizer.spun_cell`'s docstring.)
LEAP_OR_STEP_SEMITONES: int = 2

# The brief's spelling of the VM realizer (`realizer: vm`, D016): since T10 excised the budget
# figure engine it is the only engine a figuration span renders through. Two layers read it and
# must agree (L017): the brief-time mined-overlay gate (`brief.brief_mined_gate`) and the render
# route's refusal (`composition_model.device_schedule_vm_route.resolved_plan`).
REALIZER_VM: str = "vm"
