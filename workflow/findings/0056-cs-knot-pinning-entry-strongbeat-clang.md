---
id: 56
slug: cs-knot-pinning-entry-strongbeat-clang
severity: high
scope: subject_generator/countersubject, subject_generator/solver
rules: [R015, D010, D012, A005]
blocked_by: []
disposition: open
---

# The CS solve pins entry-region degrees that clang with the fixed subject on strong beats

# The CS-side sibling of #0054 (episode knot-pinning)

#0054 moved the strong-beat / crossing constraint upstream into knot
construction for the EPISODE solve. The same pathology lives in the
COUNTERSUBJECT solve, and it is the larger share of the warning census:
the recurring unprepared strong-beat dissonances at statement and
stretto ENTRIES (operator directive 2026-06-18: "episode first, split
CS"). This finding owns the CS side; #0050 and #0051 are its concrete
repros and are re-pointed here.

## Repro

Full (`briefs/full.yaml`, default tunables), the three acceptance seeds.
Entry-region `unprepared_dissonance` warnings, all voices (0,1):

```
seed 42:  4.3, 5.3, 6.1, 6.3 (statement entry bar 4-6); 23.1, 28.1 (stretto)
seed 3331: 5.3, 6.3 (statement); 23.1, 26.1 (stretto)
seed 13:  6.1, 6.3 (statement); 20.1, 29.1 (stretto)
```

plus the entry-region voice_crossings (4.2/4.1/6.1). Each is the
countersubject forming a 2nd/7th (or persistent crossing) with the
FIXED subject on a strong beat. The subject is frozen (v8 generator);
the CS is solved against it.

## Root cause (shared with #0054)

The offending CS degree is a pinned knot in the CS solve -- part of the
transformed kopfmotiv prefix or a contour-locked knot -- so it has one
legal pitch level and no soft cost (the #0036/#0050
`strong_beat_dissonance_penalty`, wired but inert) can move it. This is
the #0054 mechanism (`episode_solver.py:996` analogue) in the CS solve:
prevention must move into the CS knot derivation (where the prefix /
contour-locked degrees are set), not a weight. D010: the generator must
not pin a degree that R015 forbids against the fixed subject on a strong
beat.

D012 scoping: a non-cadential strong-beat CS attack is downgraded to a
warning, so Step 2's hard consonance gate does not reject it (#0051) and
the #0036 price is inert (#0050) -- the dissonance falls between the two
nets. The fix is cost-free prevention at the knot, not a hard veto over
a fixed-subject region (which would empty the feasible set, the #0032
precedent).

## Direction

In the CS knot derivation (the kopfmotiv-prefix transform and the
contour-lock), when a knot degree lands on a strong-beat onset coincident
with a sounding subject degree, reject a level that forms an R015
strong-beat dissonance (2nd/7th, and the register-dependent 4th where the
CS is the lower voice) or a persistent crossing with the subject, and
pick the nearest legal level. Deterministic, planner-side (A005). Mirror
the episode-side #0054 knot_safe technique
(`episode_renderer._decouple_locked_knots`).

## Diagnostic narrowing (2026-06-18, probe)

Empirically confirmed the clangs are pinned, NOT free-body:
- Probe: dropped the simultaneous-attack skip at `solver.py:832` AND set
  `strong_beat_dissonance_penalty = 60`, then regenerated Full seed 42.
  The entry-region warnings (4.3, 5.3, 6.1, 6.3, 23.1, 28.1) were
  **unchanged**. An active, simultaneous-attack-covering solve term moves
  nothing -> the clanging CS degrees are constants in the CS solve, not
  variables. This rules out "drop the skip + weight" as the fix (the
  #0050 inertness, now confirmed for the statement entries of #0051 too).
- Seed-42 clangs are a mix: P4 (4.3 F4/C4, 5.3 D5/A4) and 2nd (6.1
  F5/E4, 6.3 D5/C4). The CS (voice 0) sits BELOW the subject; the P4 is
  the lower-voice 6-4 dissonance the checker flags. `_adjust_for_consonance`
  (`transform.py:246`) already treats class 3 (the 4th) as unsafe and
  adjusts prefix strong beats, yet these survive -- so the pin is either
  beyond the kopfmotiv prefix or `_adjust` is giving up under its
  `PITCH_ADJUSTMENT_MAX_FRACTION` (1/3) cap or its single-step /
  contour-preserving search. The next step is to INSTRUMENT the CS solve
  for seed 42: which solver indices are constants (prefix vs other pin)
  at onsets 0.5/1.5/2.0/2.5 (the generation-frame equivalents of the
  entry clangs), and whether `_adjust_for_consonance` returns an adjusted
  prefix or bails. The fix follows that answer: extend `_adjust` (raise
  the cap / widen the search) if the pin is the prefix, or move
  consonance into whatever else pins the body.

## Diagnostic 2 (2026-06-18, instrumented generation) -- RETRACTED, then corrected

A first probe (logging in `generate_countersubject`) reported the
generation-frame cs-vs-subject verticals as clang-free and suggested the
clang was introduced at the ENTRY alignment. **That redirect is WRONG and
is retracted.** `render_entry` (`entry/entry_renderer.py:121-145`)
realises a non-stretto entry from `pair.cs1_degrees` + **`pair.cs1_durations`**
against `pair.subject_degrees` + **`pair.subject_durations`** -- the
EXACT generation pairing. The entry verticals therefore equal the
generation verticals; if the entry clangs, the generated cs1-vs-subject
pairing clangs too. The probe's empty result was a probe bug (the logged
degrees were not the pair's final cs1, or the subject arg differed) --
do not trust it.

Corrected, reliable facts:
- The generated cs1 DOES clang with the subject on strong beats (the
  entry just faithfully replays it). #0056's original premise holds.
- `plen=0` on Full seed 42: NO kopfmotiv prefix survived
  (`generate_cs_kopfmotiv_candidates` returned empty -- `_adjust_for_consonance`
  never ran), so the CS is solved fully FREE, and the free solve has
  NOTHING enforcing strong-beat consonance with the subject (the
  `strong_beat_dissonance_penalty` is zeroed).
- The CP-SAT term (`solver.py:816`) iterates FIXED-VOICE (subject)
  onsets only and prices the CS note sounding there; it skips
  simultaneous CS attacks (`:832`) and never checks a CS attack landing
  during a subject SUSTAIN (no subject onset there). Coverage gaps on
  top of the zero weight.

So the fix is in the CS generation after all: enforce strong-beat
consonance against the fixed subject as an ACTIVE, relaxable constraint
(not the zeroed price), covering simultaneous attacks and CS-attack-
during-subject-sustain, and/or restore a consonance-checked prefix when
candidates are empty. A prior probe (weight 60 + drop the :832 skip)
did NOT clear the clangs -- so simply un-zeroing is insufficient; the
term's onset-iteration coverage must be widened first. The stretto
clangs (#0050) remain a SEPARATE mechanism: subject-against-subject at
the stretto offset (both stretto voices play subject_degrees,
`entry_planner.py:348`), fixable only via the stretto delay.

## Diagnostic 3 (2026-06-18) -- activation alone is insufficient

Set `strong_beat_dissonance_penalty = 200` (no other change), regenerated
all three Full seeds: warning counts UNCHANGED (42:9, 3331:9, 13:7). So
the existing term genuinely does not see these clangs -- they are CS
strong-beat ATTACKs against the subject (simultaneous, or a CS attack
during a subject sustain), which the subject-onset-iterating term skips
(`:832`) or never reaches.

Final scope for the fix (intricate, global to CS generation -- verify
across all seeds + full suite, revert on regression):
1. Add CS-attack coverage: for each CS note at a strong-beat onset, the
   subject degree sounding there is a CONSTANT; price `d[k]` forming an
   R015 dissonance class (1/3/6) against it.
2. Model the R015 EXEMPTIONS so legitimate passing/neighbour/suspension
   dissonances are not penalised (step-approached AND step-left, or a
   suspension resolving down) -- else the CS is distorted and clean
   counterpoint is lost. This is the hard part.
3. Apply as a relaxable active correctness weight (a fixed constant, NOT
   the zeroed expressive slider; justified as a counterpoint rule like
   the parallel/episode-dissonance penalties), so it is avoided whenever
   feasible but yields rather than emptying the region (#0032).
4. Confirm it does not make any seed infeasible and does not regress the
   subject-generator test suite.

## Attempt 1 (2026-06-18) -- REVERTED (regressed)

Implemented the scoped fix: a CS-attack strong-beat consonance term in
`solver.py` (iterate CS notes at strong beats, price `d[k]` forming an
R015 dissonance against the subject `degree_sounding_at(onsets[k], ...)`,
exempt step-approached-and-left, fixed weight `CS_STRONG_BEAT_CONSONANCE_WEIGHT=200`).
Result on Full seed 42: warnings 9 -> 11 (WORSE), the target entry
clangs (4.3, 6.1, 6.3) survived, new clangs appeared (5.1, 15.1), though
`harmonic_quality` rose 0.534 -> 0.589. Reverted.

Diagnosis of the failure: a 200-weight penalty placed DIRECTLY on the
clanging degree did not move it, while the CS changed elsewhere. That is
the signature of an ALIGNMENT BUG in the term -- `degree_sounding_at`
was fed the subject's `fv.onsets`/`fv.degrees` against the CS note's
`onsets[k]`, but the term likely sampled the wrong subject degree (the
fixed-voice frame, stretto offset, or multi-voice selection differs from
the CS onset frame), so it penalised the wrong verticals and freed the
solver to clang elsewhere. The next attempt MUST first instrument and
assert the term's `(cs_onset, cs_degree_var, subject_degree)` triples
match the realised entry verticals BEFORE wiring the penalty -- the
alignment is the crux, exactly as Diagnostic 2 first (wrongly) suspected
at the entry layer; here it is the SOLVER's view of the subject that
must be verified.

## Diagnostic 4 (2026-06-18) -- ROOT CAUSE located: generation/entry subject mismatch

Instrumented the CS solve (`solver.py`, zone_tag=="cs", Full seed 42) to
log the fixed-voice subject it validates against:

```
CS solve fixed voice: degs=[1,1,7,2,6,3,1,4,3,6,2,3,6,5,3,2]
  onsets=[0, 3/16, 1/4, 7/16, 1/2, 1, 17/16, 9/8, 5/4, 3/2, 7/4, 2, 5/2, ...]
CS strong-beat onsets: [0, 1/2, 1, 3/2, 2, 5/2]
```

At CS strong-beat 1/2 the validated subject sounds **degree 6**. But the
RENDERED statement entry (bar 4, generation-offset 1/2 = bar-4 beat 3) has
the subject (voice 1) on **degree 4 (F4)** -- and neither rendered voice's
degree sequence matches the CS-solve subject `[1,1,7,2,6,3,1,4,...]` at
all. So the CS is made consonant against ONE subject representation and
then played against a DIFFERENT one at the entry. That is the real root
cause of the entry clang -- not the CS solve's strong-beat term (which is
why a direct high penalty could not target the clang: it priced the
generation-frame vertical, which is consonant; the clang only appears
under the entry's different subject).

VERIFIED data (Full seed 42), logged from `render_entry` and the CS solve:
- `pair.subject_degrees = [1,2,7,1,5,6,7,1,6,7,1,6,2]` (13 notes) -- what
  the entry renders against cs1.
- `pair.cs1_degrees = [3,2,1,4,3,2,6,3,1]` (9 notes) -- matches the
  rendered entry voice-0 exactly.
- CS-solve fixed voice = `[1,1,7,2,6,3,1,4,3,6,2,3,6,5,3,2]` (16 notes) --
  what the CS was made consonant against.

`pair.subject_degrees` (13) DIFFERS from the CS-solve fixed voice (16):
different length, different sequence. So the countersubject is validated
against one subject representation and then played against a DIFFERENT one
at the entry. That is the root cause of the entry clang. It supersedes the
"CS solve strong-beat constraint" direction (Diagnostic 3) -- that
constraint operates in the generation frame, which is already consonant;
the clang is born from the subject swap.

NEXT STEP (the fix path): in the pair-generation flow (`generate.py`),
trace why the subject handed to `generate_countersubject` as a fixed voice
(16 notes) is not the subject stored as `pair.subject_degrees` (13 notes)
-- a later subject refinement/extension/zone-selection after the CS is
solved is the prime suspect. Either generate the CS against the FINAL
stored subject, or re-validate/repair the CS when the subject changes.
ONE confirmation still owed before acting: log the `(fixed_voice, returned
cs1)` pair together in the SAME solve to prove the logged 16-note fixed
voice is the solve that produced the stored 9-note cs1 (not a discarded
retry); the lengths (16-note fv, 9-note cs1, 13-note final subject) are
consistent with a post-CS subject change but must be tied to one solve.

## Diagnostic 5 (2026-06-18) -- Diagnostic 4 RETRACTED; original premise confirmed

The Diagnostic-4 subject-mismatch claim is WRONG and retracted. It read a
CSALIGN log from a REJECTED candidate (the generate loop iterates
candidates; my probe logged every CS solve, accepted or not). Logging the
`(fixed_voice, returned cs1)` pair TOGETHER and matching the stored
`cs1=[3,2,1,4,3,2,6,3,1]` gives:

```
CSPAIR fv=[1,2,7,1,5,6,7,1,6,7,1,6,2] cs1=[3,2,1,4,3,2,6,3,1]
```

The fixed voice for the accepted cs1 is EXACTLY `pair.subject_degrees`
(`generate.py:243`, `fixed_subject.degrees = subject_degrees`). So the CS
IS generated against the subject it is played against -- no mismatch. The
clang is real in the correctly-aligned generation pairing: cs1 clangs with
its own subject on strong beats, and the free solve (plen=0, zeroed
strong-beat term) did not prevent it. #0056's ORIGINAL premise holds; both
my redirects (Diag 2 entry-alignment, Diag 4 subject-mismatch) were probe
artifacts and are retracted.

So the fix is the Diagnostic-3 direction after all: an ACTIVE, relaxable
CS-solve strong-beat consonance constraint covering CS attacks. My Attempt
1 of that regressed (9->11) NOT because of subject alignment (the fv is
correct) but because of a bug in the term itself -- its diss_deg/exemption
modelling penalised the wrong thing or interacted badly with the existing
objective. The next attempt must UNIT-TEST the term in isolation (a tiny
solve: a 2-note fixed subject + a free CS, assert the CS avoids the
priced 2nd/7th/4th and keeps a permitted passing dissonance) BEFORE
wiring it into the full CS solve, rather than debugging it through full
composes. Three diagnostic dead-ends on this finding (two from probes that
captured the wrong candidate/voice) say: build the term test-first.

LESSON for instrumentation here: the generate loop tries many candidates;
ALWAYS tie a logged solve to the stored output (match cs1) before drawing
a conclusion -- a bare CSALIGN/SBD-PROBE log captures rejected candidates.

## Diagnostic 6 (2026-06-18) -- the correct fix model (Attempt 1's bug)

Attempt 1 iterated CS NOTE ONSETS at strong beats. That is wrong twice:
(1) it misses a CS note that ATTACKS on a weak beat and SUSTAINS into a
strong beat where the subject attacks/sounds -- a common clang shape the
subject-onset term (`:816`) was meant to cover but is zeroed; (2) it
perturbed the solve (added clangs), a sign the per-onset modelling
interacted badly.

Correct model (the actual fix, for the next pass): iterate metric
STRONG-BEAT TIMES over the CS span (0, 1/2, 1, 3/2, ...). At each, find
the CS note SOUNDING there (the k with onsets[k] <= t < onsets[k]+dur[k];
attack OR sustain) and the subject degree sounding there (a constant);
price `d[k]` forming an R015 class (1/3/6) with it, EXEMPT when that CS
note is approached-by-step-and-left-by-step. This is ONE realised-common-
offset loop (the episode-solver pattern, #0023/#0052), covering all four
attack/sustain combinations, not the CS-onset loop Attempt 1 used. Apply
the existing relaxable correctness-weight idea (Diag 3). Build it
TEST-FIRST against a `sg_solver_susp_test`-style fixture (fixed subject +
free CS; assert the CS avoids the priced strong-beat dissonance with the
term on, sits on it with the term off, and a step-passing dissonance is
left unpriced) BEFORE wiring into the full solve, then verify the three
Full seeds + suite + no infeasibility.

## Diagnostic 7 (2026-06-18) -- CS-solve penalty REFUTED (both coverage models)

Attempt 2 implemented the corrected strong-beat-TIME model (full
realised-common-offset coverage, R015 step-exemption, weight 200).
Result regenerating the three Full seeds: 42 unchanged (9), 3331 9->12
(WORSE), 13 7->9 (WORSE). Reverted.

So BOTH coverage models (CS-onset, Attempt 1; strong-beat-time, Attempt
2) of an active CS-solve strong-beat penalty REGRESS. The "full coverage
stops clang-shifting" hypothesis is false. Conclusion, now empirically
grounded: **forcing strong-beat consonance inside the CS solve is not the
fix** -- it perturbs the melodically-active CS against the fixed subject
and creates more faults (parallels, other-beat dissonances) than it
removes. The #0056 direction (CS-solve constraint, inherited from #0036/
#0050/#0051) is refuted on the real pieces.

The clang appears to be inherent to the (fixed subject) x (active CS)
counterpoint: with the subject frozen, a CS that is rhythmically alive
and melodically shaped cannot always be strong-beat-consonant at every
coincidence, and forcing it trades the clang for worse. The remaining
options are NOT CS-solve changes and are OPERATOR-level design choices:

1. ACCEPT the entry clangs as D012-tolerable warnings -- they are
   non-cadential strong-beat dissonances (the checker already tiers them
   as warnings, not errors); Bob may judge them idiomatic at an entry
   (the bare fourths especially -- the existing weight table already
   rates the 4th lowest). Then #0056 is largely wontfix / "accept".
2. SUBJECT-SELECTION prevention: bias the subject scorer/selection toward
   subjects that admit a strong-beat-clean CS (the clean fix is to not
   pick a subject whose strong beats force CS clangs), rather than
   distorting the CS after the subject is frozen. Higher-level, larger.
3. ENTRY-treatment / rhythmic-offset prevention: reduce coincident
   strong beats between subject and CS at the entry (a render/treatment
   change), accepting some clangs become weak-beat.

This supersedes Diagnostics 3/6 (the CS-solve constraint). The next
decision is the operator's: accept (1), or invest in (2)/(3).

A CS-knot-construction test that feeds a subject whose concurrent
strong-beat degree would force a 2nd/7th at a pinned CS knot and asserts
the knot is re-pitched to a consonant level -- plus a companion proving a
clean subject/CS pair is left untouched (the constraint must not
over-fire and distort consonant counterpoint).

## Re-disposition

#0050 (stretto CS clangs) and #0051 (entry simultaneous-attack clangs)
re-point from `blocked_by: [54]` to `blocked_by: [56]`. #0044 (episode
crossing) and #0052 (episode strong-beat) stay on #0054 (episode-side).

## Diagnostic 8 (2026-06-18) -- the gate contradiction; mechanism still unresolved

The pair generator already has a piece-clean gate
(`generate._generate_piece_clean_pair` -> `_pair_statement_faults` ->
`check_piece`) that REJECTS a pair whose canonical statement alignment
(subject above cs1) contains a `parallel_perfect` or `unprepared_dissonance`
(`generate.py:521-525, 581`). Seed 42's pair PASSED that gate -- yet its
rendered statement entry clangs. Same subject + cs1, same generation
rhythm, octave-invariant interval classes: the gate and the entry should
see the SAME verticals, so the gate ought to have rejected this pair. It
did not. That contradiction is unresolved.

Net state after 8 diagnostics: the mechanism is genuinely subtle and I
produced MULTIPLE contradictory results (CS consonant in the generation
frame; the pair gate passes; the CS-solve penalty refuted; yet the entry
clangs), with two retracted root-cause claims along the way. The gate
contradiction RE-OPENS the question Diagnostic 2 raised and I retracted:
does `render_entry` (its anacrusis / `_emit_line` / octave-anchor path)
produce DIFFERENT realised verticals than both the CS generation frame AND
the gate's `realise_statement_voices`? If yes, the clang is born in entry
realisation, and the fix is there -- not the CS solve (refuted) nor the
pair (gate-clean).

DEFINITIVE NEXT STEP (do this FIRST, before any fix): for seed 42, compute
and print THREE vertical sequences for the bar-4 entry span -- (a) the
gate's `realise_statement_voices(subject, cs1)`, (b) the CS generation-frame
pairing, (c) the RENDERED entry notes -- and find which has the strong-beat
clang and which do not. That single side-by-side comparison resolves every
contradiction above and points at the true fix site. It is the comparison I
kept approximating by reasoning and getting wrong; it must be done by direct
computation, all three at once.

## Diagnostic 9 (2026-06-18) -- the gate contradiction RESOLVED (code-verified)

Read `render_entry` and `_best_candidate_for_treatment` directly (no
probe). Two code-verified facts resolve the Diagnostic-8 contradiction:

1. **Octave/register, not degree alignment.** The piece-clean gate scores
   `realise_statement_voices(subject, cs1)` at FIXED anchors (subject
   pitch-level 5, cs1 4). The ENTRY assigns octaves via the `CS_ANCHOR`
   grid + `lead_drop` (`entry_planner._best_candidate_for_treatment`),
   which differ. A 4th and a 5th are inversions of the same degree pair
   (subject deg 4 over cs1 deg 1 = a P4 if subject is the upper voice
   within the octave, a P5 if the register inverts). So the gate's
   canonical octaves can realise a CONSONANT 5th exactly where the
   entry's chosen octaves realise a DISSONANT 4th. That is why the gate
   passes (5th) while the entry clangs (4th) on the same pair -- the
   clang is REGISTER-dependent, not a degree-class fault the gate could
   see. (The seed-42 P4 clangs 4.3/5.3 are exactly this; the 2nds are a
   smaller residual the entry-octave search could not also clear.)

2. **The entry gate already minimises it.** `_best_candidate_for_treatment`
   sweeps `CS_ANCHOR_CANDIDATES x lead_drop`, rejects on ERRORS, and among
   error-free candidates "prefers the fewest WARNINGS" -- i.e. it already
   picks the octave assignment with the fewest entry clangs. The residual
   warnings are the minimum achievable for that pair's registers; no
   octave choice removes them, and (Diag 7) forcing the CS solve to change
   the degrees nets worse.

So #0056's true mechanism is: a degree pairing that is consonant under
the validated (canonical) octaves becomes a register-dependent strong-beat
4th (or an irreducible 2nd) under the entry's octave assignment, already
minimised by the entry gate. NOT CS knot-pinning (the title), NOT the CS
solve (refuted), NOT a subject mismatch (retracted). The remaining levers,
all operator-level:
- (1) ACCEPT: these are non-cadential strong-beat dissonances the checker
  already tiers as WARNINGS (D012); the bare 4th is idiomatic at an entry.
  Largely wontfix.
- (2) Widen the entry octave search (more `CS_ANCHOR`/`lead_drop`
  candidates, or an explicit "minimise realised strong-beat dissonance"
  objective in the gate) -- may shave a few but bounded by the register
  the two hands must occupy (spacing/crossing constraints).
- (3) Subject-SELECTION: prefer pairs whose entry register admits a clean
  realisation (generate-time, larger).

CONFIRMATION still owed (one clean computation): print the gate's
`realise_statement_voices` verticals vs the rendered-entry verticals for
seed 42 bar 4, to confirm the 4th/5th register inversion at 4.3/5.3.

## Diagnostic 10 (2026-06-19) -- ROOT CAUSE CONFIRMED + gate-only validation is infeasible

VERIFIED the full chain (no assumptions left):
- The standard_exposition recipe plays voice 1 = ANSWER, voice 0 =
  counter_subject at subject_end (`data/exordia/standard_exposition.yaml`).
- The answer is a CORRECT tonal answer (traced by hand against
  `answer_generator.py`: tonic-region head +4 (fifth), then +3 (fourth)
  after the dominant-region mutation at note 2; reproduces
  `[5,6,3,4,1,2,3,4,2,3,4,2,5]` exactly). Recipe + answer are faultless.
- The pair gate validates the CS against the SUBJECT only
  (`_pair_statement_faults`); it never checks the CS against the ANSWER
  it actually accompanies. CS-vs-subject is clean (gate passes); the
  tonally-mutated answer makes CS-vs-answer clang -> the entry clang.

So the true root cause is: **the countersubject is single counterpoint
(validated/designed against the subject only) but the exposition uses it
as double counterpoint (against the answer).** NOT CS knot-pinning (the
title), NOT the CS-solve strong-beat penalty (refuted), NOT register
inversion. The earlier diagnostics were all wrong turns; this is verified.

ATTEMPTED FIX (gate-only validation): added `_pair_answer_faults` (realise
answer + cs1, reject on parallel/unprepared), wired into the pair gate.
Result: **seed 42 fails to generate at all** -- the gate rejects every
candidate (the CS is never built to suit the answer), exhausting the
retry budget. Reverted. Lesson: validation cannot keep a pair the
generator is not TRYING to produce.

THE REAL FIX: generate the CS as double counterpoint -- solve it against
BOTH the subject AND the answer, by adding the answer as a second
FIXED VOICE in `generate_countersubject` (the CS solve already supports
multiple fixed voices; it is used that way for CS2 against [subject,
cs1]). As a relaxable solve objective it finds a compromise CS consonant
against both, rather than exhausting like a hard gate reject. This is how
Bach composes a recurring countersubject. Caveats: changes every pair
(regression risk -> full suite + Bob), needs the answer aligned (same
rhythm as the subject, so it aligns like the subject) and its dominant
harmonic context handled. Operator decision: invest in this generation
change, or accept the entry clangs as the D012-tolerable warnings the
checker already classes them.

## IMPLEMENTATION PLAN -- Option A (generate the CS as double counterpoint) [2026-06-19]

Operator decision: implement Option A. Self-contained spec; all line
numbers are current as of this commit.

### The change (one core edit + verification)

**1. Build a `fixed_answer` voice and feed it to the cs1 solve.**
In `src/subject_generator/generate.py`, `_generate_single_seed`:
- `fixed_subject` is built at ~line 242 (FixedVoice with subject
  degrees/durations/onsets, `distance=brief.inversion_distances[0]`,
  `pitch_levels=<subject pls>`). The cs1 call is at ~line 280:
  `generate_countersubject(... fixed_voices=[fixed_subject] ...)`.
  `generate_answer` (~line 270) has already produced `answer_degrees`,
  `answer_durations`.
- After the answer is generated, build:
  ```python
  answer_onsets = build_onset_list(durations=answer_durations)
  # answer pitch levels: mirror exordium_recipe._answer_pitch_levels
  if len(answer_degrees) == len(subject_degrees):
      _raw = [s_pl + ((((a - s) + 3) % 7) - 3)
              for s, a, s_pl in zip(subject_degrees, answer_degrees,
                                    <SUBJECT_PITCH_LEVELS>)]
      answer_pls = [pl - _raw[0] for pl in _raw]
  else:
      answer_pls = compute_pitch_levels(degrees=answer_degrees)  # import from harmony
  fixed_answer = FixedVoice(
      degrees=answer_degrees, durations=answer_durations,
      onsets=answer_onsets, distance=brief.inversion_distances[0],
      pitch_levels=answer_pls,   # #0028 realised-pitch coupling
  )
  ```
  `<SUBJECT_PITCH_LEVELS>` MUST be the exact list the pair stores as
  `subject_pitch_levels` (the same list used to build `fixed_subject`'s
  `pitch_levels` at line ~258 -- trace that variable; it is `cand.pitch_levels`
  for gesture-led, else the continuation-solved subject pls). Getting
  this wrong silently mis-registers the answer (the pitch_levels only
  affect 4th/5th register, not the 2nd/7th classes, so a mistake degrades
  but does not break -- still, match it).
- Change the cs1 call to `fixed_voices=[fixed_subject, fixed_answer]`.
  Leave the CS2 call (~line 356, `[fixed_subject, fixed_cs1]`) UNCHANGED.

**2. Verify `solve_pitch_sequence` applies its strong-beat / dissonance
machinery to ALL fixed voices, not just `fixed_voices[0]`.** In
`src/subject_generator/solver.py` the dissonance/motion costs and Step 2
consonance gate iterate `ctx.fixed_voices`; confirm the loops are over
the whole list (CS2 already relies on this for `[subject, cs1]`, so it
should hold). If any term hard-codes `fixed_voices[0]`, generalise it.
This is a SOFT coupling, so two fixed voices relax rather than going
infeasible (the gate-reject lesson, Diag 10) -- the solve always returns
a CS, now biased consonant against both.

### Gotchas (verified during diagnosis)
- Do NOT also hard-reject via `_pair_answer_faults` at the gate FIRST --
  that caused seed-42 infeasibility (Diag 10). Let the SOLVE do the work.
  Optionally, AFTER confirming feasibility, re-add `_pair_answer_faults`
  as a SCORING preference (prefer the pair with fewest combined
  subject+answer faults), never a hard reject.
- The kopfmotiv PREFIX of the CS is derived from the subject only
  (`_adjust_for_consonance`, `transform.py`); it does not see the answer.
  Residual prefix-vs-answer clangs may remain; the body solve covers the
  rest. If prefix clangs persist, extend `_adjust_for_consonance` to also
  check the answer (secondary).
- This fixes the STATEMENT/answer entries (#0051). The STRETTO clangs
  (#0050) are subject-vs-subject at the stretto offset -- a SEPARATE fix
  (stretto delay), not touched here.
- Earlier CS-solve edits regressed (Diags 7, attempt 1/2) -- those added
  a strong-beat PENALTY term. This is different (a fixed VOICE via the
  existing coupling), but the payoff is still uncertain until run; revert
  on regression.

### Verification protocol (MANDATORY before claiming the fix)
1. Recompose Full/{13,42,3331} at default tunables. Confirm ALL THREE
   generate (no infeasibility / no timeout blow-up; the 2-fixed-voice
   solve is slower -- watch wall time).
2. Confirm the entry-region `unprepared_dissonance` warnings drop
   (census in this finding's Repro: 42 had 4.3/5.3/6.1/6.3, etc.).
3. Full test suite green (`python -m pytest -q`) -- this changes EVERY
   pair, so subject-generator tests may shift; investigate any change.
4. No new hard errors in any of the three pieces.
5. Bob->Chaz checkpoint (CLAUDE.md) -- this is audible, unlike the soft
   terms.
6. Ship a falsifiable fixture: a subject whose CS is clean vs subject but
   would clang vs answer; assert the two-fixed-voice solve produces a CS
   consonant against both (and a zero-effect check that single-fixed-voice
   behaviour is unchanged when no answer is passed).
On success: flip #0056 (and its dependents #0050 re: statement part,
#0051) dispositions with ## Resolution; log completed.md; commit.
