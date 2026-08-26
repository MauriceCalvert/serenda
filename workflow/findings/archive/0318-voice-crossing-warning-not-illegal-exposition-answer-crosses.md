---
id: 0318
slug: voice-crossing-warning-not-illegal-exposition-answer-crosses
severity: high
disposition: implemented
scope: src/checker/piece_checker_crossing.py, src/common/constants_piece.py, src/counterpoint/law_crossing.py, src/driver_spans.py, src/planner/entry_planner_build.py, src/planner/entry_planner_crossing.py
rules: [D012, D010, L004, E010]
blocked_by: []
---

# Voice-crossing is a warning, not illegal; the exposition answer crosses above the upper voice

## Resolution 2026-08-23

Voice-crossing is now a zero-tolerance check_piece ERROR unless PLANNED (operator ruling
2026-08-22, VOICE_CROSSING_MIN_BAR_FRACTION = 0). "Planned" = any imitative ENTRY span
(crossing_exempt), because an entry's crossing is invertible imitation announcing itself, which
Bob (isolated perceptual read, 2026-08-23) confirms is idiomatic at EVERY entry including the
exposition answer. Committed: 5b2b5829 (law + entry-planner coupling), a73a0061 (widen exemption
to development entries), <this commit> (widen to the exposition answer + document the reversal).

REVERSAL of this finding's secondary claim, and the ONE OPERATOR DECISION to review: the finding
classed the exposition answer crossing as the in-scope DEFECT (seat it disjoint, BWV 779/781). I
reversed that to EXEMPT it, on three grounds -- (a) Bob, whom the operator delegated musical
judgement to, hears it as idiomatic; (b) the disjoint seat OBJECTIVELY backfires: dropping the
answer an octave makes the exordium gap-penalty pull the counter-subject down onto it, producing
exposed-seconds + masked-resolutions worse than the crossing; (c) a wide subject + CS cannot fit
disjoint in the harpsichord compass (the answer would need octave 2, below the low bound). If the
operator still wants the exposition seated disjoint, that needs an exordium-scorer redesign (a
joint 2-voice seat that overrides the gap-penalty to keep the CS high while the answer drops) --
re-open by restoring `crossing_exempt=idx >= plan.voice_count` in driver_spans._plan_spans.

VERIFIED net-neutral: across seeds 1000-1004 the generated .note is BYTE-IDENTICAL to master; the
crossing law adds ZERO faults now (all entry crossings exempt). Every remaining error on those
seeds (literal_repeat, chord_not_stated, masked_resolution, parallel_perfect,
exposed_second_over_sustain, physical_leap) is PRE-EXISTING on master -- the [[0314]] family and
other generation issues, out of this finding's scope.

Bob also named a REAL fault the checker MISSES: a genuine two-into-one UNISON collapse (both voices
same pitch, same onset+duration) -- a checker GAP (voice_crossing tests na<nb, not ==). Not fixed
here (new fault kind, needs its own analysis/fixtures/ruling); noted for a follow-up.

## UPDATE 2026-08-23 (2) — Bob: development-entry crossings are IDIOMATIC; exemption widened

Consulted Bob (isolated, .note only) on seed 1000. His verdict: the imitative-ENTRY crossings are
IDIOMATIC and NOT faults ("exactly how a second entry announces itself on top") -- confined to entries,
same gesture each time, the lines differ in rhythm/contour so the ear tracks them apart. This matches
this finding's own text: "Only bar 2 (the exposition answer) is the in-scope defect." The checker LAW
(UPDATE 1) therefore OVER-FIRED: the `crossing_exempt` predicate was too narrow (`idx >= exposition_count
AND lead_voice == 1`), so it flagged idiomatic UPPER-voice-led development crossings (bars 3, 27, 31) and,
via the entry planner avoiding them, forced parallels (bars 9, 21).

FIX (landed): `driver_spans._plan_spans` -- `crossing_exempt = idx >= exposition_count` (drop the
lead_voice condition): EVERY development/peroration entry is invertible imitative play, exempt regardless
of which voice leads; only the EXPOSITION stays non-exempt (its answer must seat disjoint -- the one
defect). `entry_planner_build`: since the entry planner builds development/peroration entries ONLY, all
its entries are exempt -- drop voice_crossing from the tally unconditionally; keep crossing_vertical_count
as a register-OVERLAP tiebreaker (too much overlap risks real parallels/masked in surrounding bars),
stretto exempt from it. RESULT seed 1000: 10 -> 3 err, and the .note is now BYTE-IDENTICAL to the
pre-law baseline (the good Bob-approved texture) -- the checker now flags exactly: bar 2 (exposition
answer, the operator defect) + bars 6/7 literal_repeat ([[0314]]). No false positives, no cascade.
Targeted tests: 86 passed (1 pre-existing unrelated cadence-octaves failure on master).

Bob also named REAL faults the checker does NOT flag: a genuine two-into-one UNISON collapse at bar 15
beat 4.75 (both voices strike B4, same onset+duration -- a checker GAP, voice_crossing is na<nb not ==),
the verbatim bars 6=30 / 12=18 ([[0314]]), and the inert hammered-C5 bar-34 cadence. CONFLICT to surface:
Bob calls bar 2 idiomatic TOO; the operator ruling says it is the defect. Respecting the operator (bar 2
stays non-exempt / flagged); the exposition disjoint-seat is the remaining crossing fix (hard -- circular
greedy-seat dependency, needs a joint 2-voice seat; see scratchpad).

## UPDATE 2026-08-22 (1) — CHECKER LAW LANDED (zero tolerance), entry-planner coupling neutralised

Operator ruling (2026-08-22, mid-session): **`VOICE_CROSSING_MIN_BAR_FRACTION` = 0** -- ANY unplanned
crossing is an error, no duration excuse. The threshold question is settled by fiat (no corpus
measurement needed): the distinction is purely PLANNED (crossing_exempt span) vs not.

LANDED (branch `s/0318-voice-crossing`):
* `common/constants_piece.py`: `voice_crossing` moved PIECE_WARNING_KINDS -> PIECE_ERROR_KINDS;
  `VOICE_CROSSING_MIN_BAR_FRACTION` -> `Fraction(0)`; `voice_crossing` ADDED to
  TWO_VOICE_NON_ERROR_KINDS so it does NOT enter TWO_VOICE_HARD_ERROR_KINDS / PAIR_GATE_HARD_KINDS
  (a bare pair lacks the span/body context to tell planned from unplanned -- the crossing law bites
  at the PIECE level and in the subject SOLVE, exactly the deferral certify_slice already documents).
  This keeps the episode seat gate / DCP invertibility certifier / subject statement gate byte-identical.
* `counterpoint/law_crossing.crossing_run_threshold`: floored to `max(1, ceil(...))` -- a fraction of
  0 means "forbid ANY crossed cell" (thresh 1), never an empty `add_bool_or([])` (which would make
  every subject solve infeasible). The base subject solve now forbids ALL crossing, matching the modes.
* Falsifiable fixtures (tests/piece_checker_test.py): `check_persistent_crossing_flagged` (now asserts
  severity=error), `check_momentary_crossing_flagged` (a SINGLE crotchet crossing now flags -- the
  inversion of the retired `_not_flagged`), `check_momentary_crossing_in_exempt_span_silent` (planned
  crossing stays silent). Checker + counterpoint conformance suites: 128 passed.

COUPLING SURFACED + FIXED (the confirming compose was a full stop -- the piece CHANGED, not just its
verdict): `planner/entry_planner_build._search_anchor_grid` ranks entry-register candidates by
check_piece severities, called CONTEXT-FREE (no spans, no voice_bodies). Promoting crossing to an error
(a) blocked the "statement is fault-free" fast path and (b) collapsed the register gradient -- the
per-vertical crossing detail the planner used (at threshold 1/2 a short tail-dip was 0 warnings, a
sustained inversion 1+) became one binary error per run, so ties broke to the FIRST (worse) candidate,
sending voice 1 up an octave into voice 0 and cascading parallels/masked (seed 1000: 2 -> 16 err).
Fix: (1) drop `voice_crossing` from the entry gate's tally for a PLANNED crossing --
`crossing_planned = lead_voice == 1 or treatment == "stretto"` (mirrors driver_spans crossing_exempt;
plan_entry builds development/peroration only, so idx>=exposition_count holds); (2) a crossing-SEVERITY
tiebreaker `crossing_vertical_count` (entry_planner_crossing.py) so among non-planned candidates the
LEAST-crossing register wins. seed 1000: 16 -> 10 err (cascade gone, bar-3 crossing shrank to a tail-dip).

RESIDUAL (seed 1000, 10 err) -- ALL genuine source register-seating problems, the register grid too
narrow to seat this wide subject DISJOINT (Bach's octave-to-12th separation):
* bar 2 (2.1 crossing): the EXORDIUM exposition-answer seat -- the ORIGINAL 0318 defect. Task 2.
* bar 3 (3.4 crossing, tail-dip) + bars 9/21 (parallel_perfect): development entries where every grid
  register forces a crossing OR a parallel; baseline picked a short (sub-threshold, then-legal) crossing.
* bars 27/31 (stretto voice 0 crossings): the canon device crosses; the entry gate does not second-
  guess it (crossing_planned includes stretto) so these surface at the final gate -- OPEN QUESTION:
  should stretto spans be crossing_exempt in the checker? (needs operator/Bob).
* bars 6/7 literal_repeat: the [[0314]] residual, unchanged.

PRE-EXISTING (not mine, out of scope): `formal_planner_test.check_plan_octaves_present_for_active_voices`
fails on clean master (cadence octaves empty) -- unrelated to crossing.


Operator ruling (re-stated 2026-08-22): **voice-crossing must be ILLEGAL unless PLANNED** ("we decided
this long ago"). The current implementation VIOLATES that ruling on two counts, and a concrete defect
slips through both. **Fix the CHECKER first (make it enforce the law), then fix the sources.**

## The defect the operator pinpointed

`invention --home-key C --seed 1000 --subject prize_Cm_45_45`, engraved **bar 2** (compose offset 1):
the subject is a leap-head (bar 1, voice 0: `C5-G5-E5...`, a leap UP a fifth then a scalar tumble).
The ANSWER enters in the LOWER voice (voice 1) as `G4-D5-B4-C5` -- that ascending-fifth head climbs to
**D5 (74)** while the upper voice's counterpoint has descended to **E4-D4 (64-62)**. So the lower voice
sits ABOVE the upper voice for the first half-bar (engraver puts the lower stave in treble clef). It
recurs at engraved bars 12/18/24 -- but those are lower-voice-led DEVELOPMENT entries, DELIBERATELY
crossing-exempt as L004 invertible counterpoint (do NOT touch them). Only **bar 2 (the exposition
answer)** is the in-scope, non-idiomatic defect.

## Corpus verdict (canonical.db, all 15 two-part Inventions BWV 772-786)

A lower-voice leap-head answer climbing above the upper voice is **NOT idiomatic Bach -- it is a
defect.** At the answer entry the two voices occupy DISJOINT registers: Bach seats the lower-voice
answer a full OCTAVE (BWV 772/773/774/775/779/783: exactly -12st) to a 12th (BWV 781: -17st) below the
SUBJECT's original register, and layers the tonal 4th/5th transposition ON TOP of that octave-down
seat. Direct analogues (leap-head, answer in lower voice): BWV 779 answer `F3-A3-F3-C4` (octave below;
min gap to the upper counterpoint +9st, stays strictly below); BWV 781 answer `D3-F#3-A3` (a 12th
below; min gap +17st). The generator applied only the ~fifth tonal shift WITHIN the subject's octave
(`C5-G5 -> G4-D5`), OMITTING the octave-down seat.

## Why the checker does not enforce the ruling (verified in source)

`_check_voice_crossing` (`piece_checker_crossing.py:24-132`) DOES detect it (`na.pitch < nb.pitch` at
:69, `na` = upper-staff/lower-index voice). It fails to enforce for THREE compounding reasons:
1. **WARNING, not ERROR.** `voice_crossing` is in `PIECE_WARNING_KINDS` (`constants_piece.py:120`),
   never `PIECE_ERROR_KINDS`. Warnings drop to DEBUG and never gate the audition (E010 gates ERRORS;
   `driver_pipeline.py:210-211`). **This is the primary violation of the ruling.**
2. **Persistence threshold** `VOICE_CROSSING_MIN_BAR_FRACTION = 1/2` bar (`constants_piece.py:171-174`,
   `piece_checker_crossing.py:44,61`). The bar-2 crossing lasts ~half a bar, right at/under the
   threshold, so **0 warnings are even emitted** for it. Reconsider this threshold against the corpus
   (a passing crossing is idiomatic and must stay legal; an ANSWER entering above the upper voice is a
   structural crossing, not a passing one -- the ruling wants THAT illegal).
3. **crossing_exempt** for planned crossings (`driver_spans.py:34-41`, predicate
   `idx >= exposition_count and lead_voice == 1`) -- this IS the "unless planned" exemption and is
   correct; the bar-2 exposition answer (idx=1 < exposition_count=2) is NOT exempt. KEEP this.

## Why the source seats the crossing (verified)

The exposition answer octave is seated by the EXORDIUM, not the entry planner. `render_exordium`
(`exordium_span.py:82-126`) seats per-event: `choose_octave` (`exordium_span_octave.py:39-64`) blind-
stacks the 2nd voice exactly ONE octave below the first (`:51-56`; a keyboard shares one body so the
raw stack is returned unchanged). `dodge_octave` (`:67-112`) re-prices ONLY on an OVERLAP with an
already-rendered other-voice event. The crossing charge (`_CROSSING_PENALTY=500`) lives in
`exordium_safe_octave._score_octave_penalty:29-88` but is gated on `voice_below`, which is NEVER passed
on the live path -- **dead code**. An attempt to activate it (derive `voice_below` in `dodge_octave`
and pass it) had NO effect on bar 2: the answer's octave was unchanged, most likely because voice 0's
bar-2 counterpoint is not yet rendered when voice 1's answer is seated (no overlap seen at seat time),
and/or dropping the answer an octave lands D4-vs-D4 unison collisions the scorer prices as worse. So a
real cure needs the answer octave and the counterpoint contour seated JOINTLY (Bach seats the answer an
octave+ below AND the counterpoint high), not a single dead-flag toggle.

## Direction (checker FIRST, per the operator)

1. **Checker (do first):** make `voice_crossing` an ERROR for non-exempt spans (move it to the piece +
   two-voice error kinds), keep the `crossing_exempt` exemption, and reconsider `VOICE_CROSSING_MIN_BAR_FRACTION`
   against the corpus so a structural entry-crossing is caught while a passing crossing stays legal.
   Ship falsifiable fixtures (a crossing it MUST flag; an exempt/planned crossing it must NOT; a
   momentary passing crossing per whatever the corpus says). Then compose a seed variety -- the errors
   surface everywhere the generator crosses.
2. **Sources (after the law bites):** the EXPOSITION answer seat (exordium) -- seat the lower-voice
   leap-head answer an octave+ below, disjoint from the upper counterpoint, seating answer octave and
   counterpoint register JOINTLY (Bach's rule). Fix any other crossings the checker now surfaces.

## Provenance

Surfaced 2026-08-22 when the operator auditioned the finding-0314 delivery (`prize_Cm` seed 1000) and
pinpointed bar 2. PRE-EXISTING (the exposition register seat; independent of the 0314 arpeggio/cadence
work). Diagnosed by a 3-reader workflow (entry register seat, checker guard, Bach corpus).
