## 2026-09-04 (12:03) — Canon dux is a limit cycle — the span schedule was never built

Analysis session `s/canon-repeat`. No code changed. Operator, on `canon_third_accompanied` C/1000:
"bars 5 onwards soprano melody is repeated verbatim several times (validator should have caught
this) ... i think we're not respecting the specs, due to whack a mole? ... fiddling with the bass
won't fix these problems." All three readings confirmed.

MEASURED (.note track 1, the dux, 202 notes / 18 bars): 85% of its notes lie inside a repeated
8-note (pitch,duration) figure; a 31-note block repeats verbatim mid-phrase (bar 3 b1 -> bar 6
b4.75); the most-common 8-gram recurs 13x, and all 23 repeated grams sit at ONE pitch level; 10
distinct pitches, 7 pitch classes, zero notes outside C major. Real Bach canon leaders (first
statement, written-out sectional repeat stripped): 0-6% coverage (AoF 176-179), 25% (Goldberg 27),
longest verbatim self-repeat 1-12 notes, recurrences at 2-3 pitch levels (he SEQUENCES), 11-12
pitch classes. The free bass reads 0% -- inside Bach's band. The rut is entirely in the strict pair.

ROOT, one cause: the continuation is a memoryless greedy walk over a periodic constraint field, so
it is a finite-state machine and must cycle.
 1. Tier4 section 7's `span_schedule` (SpanSlot.family = head|tail|cs, "the ONE RNG use of the
    engine") was NEVER BUILT -- deferred in Stage-2 commit 2adebc8c and never returned to. The
    engine's only designed source of span-to-span contrast does not exist.
 2. `ordered_candidates` reads exactly one piece of state, `gen.pitch_levels[-1]`.
 3. The images are the generator delayed by the canon distance, so the field is periodic by
    construction. It enters the cycle at note 21 -- the first note after the subject -- and never
    leaves. sol.nodes = 87 for ~30 appends.
 4. The only force opposing the cycle is `literal_repeat` INSIDE the solver's own gate
    (PAIR_GATE_HARD_KINDS), which fires at 3 consecutive copies -- so the walk converges on the
    most repetitive line that stays legal: every periodic run in the dux is exactly 2 copies (23
    events at period 8; 24 would fault). Checker-clean because the generator optimises the checker.

THREE MORE SPEC ITEMS UNBUILT: `soft_clashes`/`unisons` hardcoded 0 at the sole call site (so
w_clash 1.0, the largest weight, multiplies zero; the `canon_gate._clashes` the spec names is
reachable only from the retiring v1 stack); the countersubject slices never reach the vocabulary
(`extras` never passed); no link notes (Tier4 section 10: "opening + cells + links").

WHACK-A-MOLE, NAMED: CANON_SIMILAR_RUN_LIMIT, `_breathes`, `_within_arch` -- each a constraint on
the walk added for an ear symptom, each shrinking the state space and tightening the loop. Fixing
register made repetition worse.

INVALIDATED: section 11.1's "steering the pair is a dead lever" measured a stubbed cost function.
R-5 as a conclusion, the free bass as the journey's only home, and the briefed journey task all
rest on it. Section 11.3 narrowed: Bach's imperfect-interval locks are tonal and GIVE at cadences
(Goldberg 6 f 0.86, 15 f 0.69, 21 f 0.72); Goldberg 27 is a strict 2-voice canon with NO free bass
that modulates to D. An f=1.00 lock cannot modulate; a canon can.

CHECKER: not defective, a blind spot. literal_repeat missed by one note; bar_shape_repeat picks the
IMAGE as lead (mean pitch) and compares only adjacent bars, and the cell is 5/8 bar so out of phase
with the bar grid; monotone_pitch_field needs 32 bars. Non-periodic quasi-repeat coverage plus a
per-voice distinct-pitch floor separates cleanly (0.851 vs median 0.080 / max 0.356 over 76 real
invention streams). Scope = the dux only; the image is derived and must be exempt wholesale.

WRITTEN UP: canon_engine.md section 11.7 (full diagnosis + citations), cross-references at 11.1 and
11.3, finding 0349 Update 2026-09-04c. Awaiting the operator's ruling on the order of work.
