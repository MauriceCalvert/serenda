# Completed

## 2026-06-16 23:37 #0028 Layer 3 -- realised-pitch CS coupling IMPLEMENTED (gestures unlocked, #0028 CLOSED)

Operator chose to take on the deep CP-SAT change (option 2), overriding the
earlier "protect clean baseline" stop for this layer on condition the batch
re-verifies fault-clean. It landed and the batch IS clean -- superseding the
21:53 "attempted/reverted" entry below.

Key enabler: the CS solver already models pitch-level variables (`pl[k]`),
so the fix is exact, not a rewrite. New `solver` Step 8c
(`_add_realised_parallel_constraints`) forbids the CS's pitch-level moves
that realise a D013 parallel with a fixed voice at ANY common offset (the
union of both voices' attacks, incl. a CS attack during a sustained subject
note), scored by `is_parallel_perfect_pair` -- the `check_piece` authority.
`FixedVoice` gained an optional `pitch_levels` contour.

The decisive refinement was GATING: `generate()` hands the realised contour
in for GESTURE-born subjects only. The ungated variant was measured to
regress bias 0 (CS churn pushed two seeds into episode-SKELETON parallels
the figuration repair cannot reach -- a deeper cascade). Gating keeps every
non-gesture subject byte-identical, so the constraint only ever rescues a
gesture that would otherwise be dropped. Also extended #0023's realised
repair to the episode FREE TAIL (it figurates like a rep; the per-rep
repair never reached it).

Result -- batch criterion-2 CLEAN at BOTH biases: bias 0 byte-identical to
the post-#0023 baseline; bias 0.5 three non-gesture seeds byte-identical,
two gesture seeds changed (both clean). Gesture rendering 1 -> 2: C_42 now
wears `dance_bourree_upbeat` (was dropped to a plain subject), with Am_99's
`chromatic_neighbour`. No gesture-drop WARN anywhere. Full pytest 475
passed / 1 xfailed; validate.py OK. #0028 flipped to implemented
(Resolution appended); ask 2 was already done.

**Bob (perceptual):** the Freude C development now opens its episode on the
bourree's spring -- the dotted upbeat lift that the plain rising line had
flattened. It reads as intended character, not decoration: the gesture
that the affect promised finally reaches the ear, over a counter-line that
no longer collides with it. Klage Am keeps its sighing neighbour head. The
other three pieces are note-for-note what they were. Nothing new clashes.

**Chaz (architectural):** the gate's CS coupling was blind in exactly two
ways the realised surface is not -- it sampled the CS's own attacks (never
a CS attack under a sustained subject note) and reasoned in %7 (never the
realised octave). Because the solver already carried pitch-level variables,
the cure is to forbid, over those variables, precisely the moves
`is_parallel_perfect_pair` would later condemn -- detection and prevention
now share one authority across figuration, stretto, and the CS solve.
Gating to gesture heads is the load-bearing decision: it confines an
output-changing constraint to the subjects that need rescuing, so a frozen
generator stays byte-identical everywhere the gesture path is inert.

## 2026-06-16 21:53 #0028 Layer 3 -- CS coupling: attempted, reverted, documented (protect clean baseline)

Third realised-pitch layer (handoff Layer 3 = #0028 asks 1+3, the CS-vs-
gesture coupling). After #0023 Layers 1+2 made the batch criterion-2 CLEAN
at both biases, the operator's standing ruling was "protect the clean
baseline." Verified that the proper fix needs a deep CP-SAT rearchitecture
and that two contained attempts do not clear the gesture-drop without
changing a clean seed, so both were REVERTED and the deep path documented
in #0028. Asks 1+3 stay OPEN; ask 2 was already DONE.

- `solver.solve_pitch_sequence` models DEGREE variables only; pitch levels
  are derived post-solve. Ask 1's pitch-level coupling thus needs octave
  variables ADDED to the model -- a rearchitecture of the ruling-3-frozen
  solver, regression-prone against the now-clean batch.
- Attempt A (anchored prefix for wide heads): byte-identical no-op -- the
  solver's parallel gate stays attack-sampled, so the anchored CS body
  still parallels and the walk still drops the gesture.
- Attempt B (rank CS candidates by realised find_pair_parallels vs the
  subject -- the #0023 at-source pattern): surgical (4/5 batch seeds
  byte-identical) but perturbs C_42 to a different clean NON-gesture
  subject without unlocking its gesture; batch gesture-rendering did not
  increase. Changing a clean seed without delivering ask 3 -> reverted.

Net: NO code change shipped for Layer 3. The repo is at #0023 Layers 1+2
(batch criterion-2 clean both biases). Full pytest 474 passed / 1 xfailed;
validate.py OK.

**Bob (perceptual):** the batch sounds as it did after Layer 2 -- the
parallels are gone from every development episode and from the stretto,
nothing new jars. What is STILL true, unchanged from before, is that the
curated gestures mostly do not reach the ear: only Klage Am 99 wears its
`chromatic_neighbour` head; the Freude developments open on plain
enumerated subjects where a `dance_bourree_upbeat` was meant to dance.
That is a missing flavour, not a wrong note -- the pieces are clean, just
less characterful than the gesture vocabulary promises.

**Chaz (architectural):** the gesture drop is not a fault -- generate()'s
statement walk correctly rejects a gesture pair whose CS parallels the
subject, and ships a clean plain subject instead (the loss is now SIGNALLED,
ask 2). Making the gesture survive means solving its CS to dodge a parallel
the solver cannot currently see: its coupling is attack-sampled and reasons
in `%7` degree class, while the parallel lives at a CS attack during a
sustained subject note, at the realised octave. Closing that needs
pitch-level (octave) variables in the CP-SAT model -- a deliberate
rearchitecture of a frozen component, gated on the operator accepting
batch-wide CS churn. Bolting it onto the parallel-repair pass would have
traded a clean baseline for an unproven flavour gain; correctly declined.

## 2026-06-16 21:40 #0023 Layer 2 -- stretto-entry realised parallel rejected at source (#0023 CLOSED)

Second of the two #0023 classes (stretto folded into scope per operator
ruling). The bias-0 C_42 `29.2` parallel octave/unison (Entry bar 27 C
stretto): the stretto overlap is the subject imitating itself, so the
parallel is octave-invariant and the entry planner's octave-anchor grid
can never escape it (a fifth it could invert to a fourth by crossing, but a
unison/octave stays perfect). Root cause: `entry_planner._build_entry`'s
realisation-gate fallback chain was incomplete -- stretto fell back only to
statement, and at bar 27 (an inverted, lead_voice=1 placement) BOTH
parallel. Diagnostic: stretto 1 fault (unison @bar29), statement 1 fault
(CS-over-subject fifth @bar27), inversion 0 faults.

Fix (D008/D010, minimal): extend the fallback chain to fall through the
other single-line treatments -- statement, then inversion -- so a stretto
whose realised overlap parallels irreducibly is REJECTED at source for the
clean inversion. The chain only fires when the primary plus earlier
fallbacks all fault, so no currently-clean entry changes (verified).

**With Layer 1 + Layer 2 the whole batch is criterion-2 CLEAN at BOTH
biases** (C 42/7/13, Am 99/2026 = 0 errors each at bias 0 and 0.5). The
v1.5 "zero criterion-2 errors batch-wide" acceptance is met for the
figuration + stretto classes. Full pytest 474 passed / 1 xfailed;
validate.py OK. #0023 flipped to `implemented` with Resolution.

**Bob (perceptual):** bar 27 of Freude C (bias 0) no longer slams the two
hands onto the same A-then-C octave -- the hollow doubling that snapped the
development shut is gone. In its place the subject enters inverted over the
counter-line: the upper voice arches A4-C5-E5 while the lower walks its own
descent, two independent hands again. It reads as a deliberate inversion
entry, not a patch. (High confidence: the unison is gone from the file.)

**Chaz (architectural):** the realisation gate already rendered each
candidate and ran check_piece -- the bug was the disposal set, not the
detection. Octave anchoring is the wrong lever for a parallel (interval
class is octave-invariant), so the gate could only ESCAPE a stretto
parallel by changing the treatment. The chain stopped at statement, which
also parallels under this voice inversion; adding inversion completes the
single-line fallback set. Strictly a wider net over the SAME gate, gated on
"all earlier proposals faulted", so it is incapable of regressing a clean
entry -- it only rescues one that currently ships a fault.

## 2026-06-16 21:08 #0023 Layer 1 -- episode-figuration realised-pitch D013 repair (at source)

First of the three realised-pitch parallel layers (handoff
`workflow/handoff_realized_pitch_parallels.md`). Root cause confirmed by
trace: D013 is enforced inside the episode solver attack-sampled and
degree-collapsed (`%7`) against a RESAMPLED partner (episode_solver HC3),
while `check_piece` reads the realised MIDI surface. The Phase-F
diminution decorates both voices with sub-beat motion, so the UNION of the
two voices' attacks creates common offsets neither per-voice solve sampled
-- a partner attack during a sustained note (interior), or a rep's trailing
figure into the next rep's pinned opening / a fixed dominant pedal
(boundary).

**Corrected census (the handoff prose was partly stale, see
`workflow/census_prefix.md`).** Ground truth at HEAD: bias 0.5 figuration
faults were Am_99 `8.4`+`10.1`, Am_2026 `19.1`, AND C_42 bar 9
(`72/72->59/71`) -- NOT the stretto `29.2` the handoff listed for 0.5
(that is a BIAS-0 phenomenon, the Layer-2 stretto class). All four
figuration faults now CLEAR; C_7/C_13 stay 0 at both biases; bias-0 Klage
stays 0; bias-0 C_42 `29.2` is untouched (Layer 2's target). Zero new
faults anywhere. Full pytest 473 passed / 1 xfailed; validate.py OK.

**Fix (D008/D010, no `fix_*`, no RNG -- A005).** A shared realised-pitch
detector `find_pair_parallels` (checker/piece_checker, the single
check_piece authority) is applied AT SOURCE in the renderer: after each
repetition solves, the realised two-voice surface is tested; on a parallel
the repetition falls back to the plain skeleton (original transform,
diminution suppressed) only where that strictly reduces the realised
parallels (a clean repetition is byte-identical). A depth-1 cross-rep
look-back re-solves the EARLIER rep (its trailing figure is the movable
side) when the boundary into the next rep -- pedal reps included -- realises
a parallel. Per-rep solve inputs are bundled into frozen `_RepCtx`/
`_VoicePlan`/`_EpisodeCtx` (M001/M004) so an earlier rep can be replayed.
Falsifiable tests: `find_pair_parallels` rejects fifths/octaves and the
sustain-masked D013 case (piece_checker_test); the renderer realisation +
gate reject parallel fifths and the sustain-masked union-offset case and
pass contrary motion (episode_renderer_test `CheckRealisedParallelGate`).

**Bob (perceptual):** the development episodes of Klage Am (bars 7-10,
12-15, 16-22) and Freude C (bars 7-9) no longer sound the bare parallel
octaves and fifths -- the little hollow "the two hands lock together"
glitches that punctured the sequences. The figuration survives: the lines
still run their sixteenth passing-motion in thirds and sixths through the
sequence; only the handful of bars where two figures collided are plainer,
and that reads as a momentary breath, not a hole. Nothing new jars. (Low
confidence on the held E3 dominant-pedal bar in Am_99 -- it sits under a
cleaner upper line now and no longer doubles it.)

**Chaz (architectural):** the parallels were never in the solver's view to
prevent -- HC3 sees a step-function resampled partner, so a partner attack
during a sustain (or a trailing figure into the next pinned knot) is
structurally invisible. No solver-cost change could reach them (the prior
falsified soft-fallback attempt confirmed this). The correct seam is the
realised surface: detect with the SAME authority the checker uses
(`find_pair_parallels`), prevent at source by suppressing the diminution
for the colliding repetition (the skeleton is knot-level clean, so the
plain skeleton is the safe floor). The repair is gated on a strict
reduction in realised parallels, so currently-clean output is byte-
identical -- the change is surgical, not a global re-solve. Residual: a
plain-skeleton boundary that still parallels is logged and left to the
checker (D015); none remain in the batch.

## 2026-06-16 19:20 #0026 -- bias-0 determinism disentangled (implemented)

Composed the five-seed batch (C 42/7/13, Am 99/2026) at bias 0 (override,
live file untouched) and committed bias 0.5, vs n6_check.

Ask 1 (is bias 0 a no-op for all seeds?): the GESTURE path is inert at
bias 0 BY CONSTRUCTION -- generate() guards `GESTURE_POOL_BIAS != 0`
(skips gesture_seeds entirely) and kopfmotiv's two gesture branches are
dead when gesture_seeds is None, leaving only the base v8 rng.shuffle. The
wire-but-zeroed promise holds; the finding's RNG-perturbation worry is
unfounded. All five n6_check hashes nonetheless DIFFER -- but because
n6_check is a STALE pre-#0027 baseline: #0027's line-span SOFT cost
("output-changing for ALL pairs") and the OD-2 reweighting (both ratified,
post-n6_check) intentionally change every solve. That is calibration
drift, not a determinism bug, and not the gesture path. The finding
conflated "gesture inertness" with "byte-identity to n6_check".

Ask 2 (re-derive zero-error or document residual): documented with owners.
Census: C_42 = 1 error at BOTH biases (29.2 parallel unison 69/69->72/72,
the #0023 episode-interior class, gesture-INDEPENDENT -> owned by #0023,
cross-linked); C_7/C_13 = 0 at both (clean); Am_99 = 2 and Am_2026 = 1
only at 0.5 (gesture-induced -> #0023/#0028). Zero-error batch-wide awaits
#0023 + #0028. Release examples should use C_7/C_13 (reproducibly clean),
not C_42.

**Bob (perceptual):** at bias 0, four of five seeds are fault-free; C_42
has one episode-interior parallel unison (an audible bare-octave glitch in
the development). At 0.5 the gestures add the Am faults. Nothing NEW to
hear here -- this was measurement.

**Chaz (architectural):** the load-bearing result is the attribution.
C_42's fault surviving with gestures OFF proves the episode-interior
parallel class (#0023) is an episode-solver soft-fallback bug, not a
gesture-coupling artefact (#0028) and not calibration per se -- calibration
only nudged C_42 into a pre-existing hole. That sharpens #0023's fix
direction (episode-solver-side) and decouples it cleanly from #0028. No
code change here; the determinism question is closed and the faults are
owned, not silent.

## 2026-06-16 18:55 #0030 -- full seed-13 isolated (wontfix)

Used #0029's new `--max-attempts` to isolate seed 13 cheaply. Ground
truth (cap 1 and cap 2 both): `AssertionError: No piece-clean pair within
N attempts from seed 13` -- the OUTER generate() gate, not the "No
subjects survived" the finding quoted. So subjects DO survive; every
produced pair fails the per-pair gate (D013/R015 statement walk + span
ceiling). That is the #0028 gesture-vs-CS coupling collapse surfaced on
the loosest possible affect (`full`, all 23 heads), NOT a seed-invariant
dead-end. Seed-invariant dead-ends (empty pool/patterns) already fast-fail
via _generate_raw's assert on attempt 0 -- they never pay the retry
budget -- so ask 2's "expensive seed-invariant infeasibility" path does
not exist; the proposed generate() fast-fail would be speculative
machinery. Declined. Config rewrite (ask 1) would mask, not fix (seed 13
is feasible at bias 1.0; the real fix is #0028). Action: documented the
dead seed + cause + --max-attempts workaround in briefs/full.yaml so the
test bed is not a silent trap. Closed wontfix; cause tracked by #0028,
slowness mitigated by #0029.

**Bob (perceptual):** nothing to hear -- diagnosis + a brief comment.

**Chaz (architectural):** the valuable output is the corrected failure
attribution: the retry budget burning on seed 13 is the budget doing its
job (routing around per-pair D013), not a missing fast-fail. The
genuinely structural dead-ends already short-circuit. Adding a
seed-invariant fast-fail would have been machinery for a non-existent
condition -- correctly declined. #0030 collapses into "#0028 surfaced on
the loosest affect" + "#0029 bounds the diagnostic cost."

## 2026-06-16 18:30 #0029 -- gesture_sweep robustness (all four asks)

Made `tools/gesture_sweep.py` trustworthy as an unattended audition
workhorse: (1) probes run `python -u` and orchestrator prints flush, so a
long redirected sweep streams progress; (2) each override copy is
re-read and validated (`_assert_override_consistent`: key set == live,
bias recorded, `assert_r014_ordering` passes) before any probe sees it;
(3) `_write_override` returns a sha256 the orchestrator re-checks (plus
existence) immediately before each probe launch, so external mutation of
the shared `output/gesture_sweep/` scratch fails fast with the cause
named; (4) `generate()` gained an optional `max_attempts` (default None →
production `MAX_PAIR_ATTEMPTS`, byte-identity-safe) and the tool exposes
`--max-attempts N` so a diagnostic sweep can fast-fail dead seeds without
touching the load-bearing pipeline budget (#0030).

**Bob (perceptual):** nothing to hear -- diagnostic tooling plus an
additive, default-preserving generate() param. The default generate()
path is byte-identical (deterministic + parallel-matches-sequential tests
green).

**Chaz (architectural):** the override validator is the load-bearing add
-- it reuses the probe's own R014 guard, so an inconsistent snapshot
cannot diverge between validation and use. The retry cap is correctly
shaped as a tool-side knob with a production default, not a constant edit,
so the byte-identity-sensitive generate() path is untouched while the
diagnostic gets its speed lever. Falsifiable fixtures added for both the
override guard (four malformed shapes rejected) and the cap (forced-fail →
gives up at the cap). Full suite green.

## 2026-06-16 18:01 #0004 + #0005 -- dead sg knob cleanup (delete)

Drained the two ruling-3 dead-knob findings in one commit (shared ruling,
shared v1_5 plan line).

- **#0004 harmonic_direction_bonus** (operator-ruled DELETE): the field
  was wired into `ObjectiveWeights` (25) and looked active, but solver.py
  never built an objective term from it. Removed the field, constant,
  tunable, call-site arg, lab knob, and four doc sites.
- **#0005 oscillation_penalty** (ruling 3 names deletion explicitly): a
  required field every caller supplied but the objective never read; the
  hard k+2 ban (`d[k] != d[k+2]`, D010) does the work. Removed the field,
  constant, tunable, lab knob, all call-site args, and three doc sites.

The non-trivial part of #0005 was the R014 ordering guard (#0001):
`oscillation_penalty` was the SOLE witness in `SG_PENALTY_TIERS`, so a
naive delete would have made the guard vacuous (a validator that cannot
fail). Fixed canonically: `SG_PENALTY_TIERS` is now empty (the honest
state), `assert_r014_ordering` takes an injectable `penalty_tiers` map,
and `relaxation_test.py` exercises every reject path with synthetic maps
(added cross-tier inversion + wrong-tier fixtures). Also repurposed
`check_solver_penalises_oscillation` -> `check_solver_bans_oscillation`:
it had only ever passed because of the hard ban, not the dead penalty.

**Bob (perceptual):** nothing to hear -- output is byte-identical
(Freude C 42/2026 `.note`/`.mid` SHA-256 unchanged pre/post). Neither
knob ever reached the solver objective, so no note moved.

**Chaz (architectural):** two lying knobs removed. #0004 was the worse
offender -- a call site that read as active steering a term that didn't
exist; any past "tuning" of it was noise. #0005's deletion is cleaner
than its discovery suggested: the field's only structural role was as the
R014 guard's witness, and dependency-injecting the tier map severs the
guard's falsifiability from any single live knob -- the guard is now
stronger (four reject fixtures) while the live map honestly reports zero
soft knobs pricing an R014 class. Pipeline ran (compose Freude C 42/2026,
1 known error/seed -- the #0023/#0026 class, untouched here). Full suite
459 passed, 1 xfailed.

## 2026-06-16 #0028 ask 2 -- non-silent gesture->enumerated fallback

Implemented the tractable half of #0028: `generate._log_statement_rejection`
now WARNs (L021-style) when an affect-admitted gesture leads the pool but
its pair is rejected by the D013/R015 statement walk, naming the gesture
and pointing to #0028; a plain enumerated rejection stays INFO. Verified
end-to-end on Freude C 42 (the `dance_bourree_upbeat` drop now warns) and
locked by two falsifiable caplog tests. Logging-only -- generated output
unchanged. The deep at-source coupling fix (ask 1: drive the CS solve's
parallel/consonance constraints over the union of common offsets incl.
sustained-note offsets, against realized pitch levels) and re-audition
(ask 3) are deferred -- a regression-prone CP-SAT change (cf. #0023);
finding enriched with the validated diagnosis. #0028 stays open.

## 2026-06-16 (17:11) File #0029 (gesture_sweep robustness) + #0030 (full seed-13 infeasible)

Two follow-up findings from the gesture audition. #0029: `gesture_sweep.py`
block-buffers progress and trusts an unvalidated live-tunables snapshot in
a non-isolated scratch dir, so it gave no progress and crashed mid-run on a
lost/partial override copy; asks add unbuffered output, self-validating
override copies, isolated scratch, and a tool-side retry cap for the
diagnostic. #0030: `briefs/full.yaml` seed 13 is infeasible at bias 0.5 and
expensively so (burns the full 30-attempt budget, ~4 min, before raising);
asks isolate config-vs-generator and, if real beyond the test bed, add a
seed-invariant structural fast-fail to `generate()` -- explicitly NOT a cut
to `MAX_PAIR_ATTEMPTS` (the D015 substitution budget). Both open.
validate.py: 30 findings valid.

## 2026-06-16 (16:57) `full` gesture-audition test bed + selection-bottleneck investigation (#0028 evidence)

Branch `claude/vibrant-black-2fe05b`. Adds a test affect/genre/brief that
admits the WHOLE head-gesture vocabulary, sweeps it, and runs the
selection-bottleneck investigation to a conclusion that lands as new
evidence on finding #0028. No behaviour change to any committed default.

**Test bed.** `data/rhetoric/affects/full.yaml` (affect `Full`):
`allowed_gestures` lists all 23 head gestures; tonal knobs mirror Freude so
the gesture list is the only variable. `data/genres/full.genre.yaml` (genre
`full`, `default_affect: Full`), registered in
`planner.formal_planner.GENRE_{DEFAULT,MIN}_BARS` / `GENRE_BARS_RANGE`
(invention-shaped geometry). `briefs/full.yaml`. `tools/gesture_sweep.py`
gained `--brief/--out` so a single brief sweeps to a SEPARATE report
without clobbering the committed #0027 one (a no-arg run is unchanged).

**Sweep (`workflow/gesture_sweep_full.md`).** Five batch seeds at
`gesture_pool_bias` 0.5 and 1.0. Admission scales (~15/23 reach the pool vs
the handful Freude admits), but only `triadic_leap_fill` and
`triadic_wide_4` ever survive to render -- on every seed, both bias levels.
The whole vocabulary collapses to two triadic heads.

**Investigation.** The bottleneck is neither admission nor pool promotion
(both work) but the D013/R015 statement walk in `_attempt_pair`, i.e.
finding #0028. Read trail: `kopfmotiv.py` (per-rhythm-best + positional
gesture promotion), `continuation.py` (yields in km-pool order, NOT
globally score-ranked), `generate.py` (`_generate_raw` -> first pair past
the continuation gates -> `_attempt_pair` statement walk). Verified the
actual killer is `checker/piece_checker.is_parallel_perfect_pair`, which
flags ONLY true consecutive parallels (`iv1` perfect, `iv2 == iv1`, similar
motion) -- it excludes oblique and hidden-motion. A reconstruction of the
documented failing pair (Freude C 42, `dance_bourree_upbeat`) confirmed
both hard faults are TRUE consecutive parallel OCTAVES at the
sustained-apex exit, one mid-phrase and one in the cadence bar -- not
hidden fifths. So a D012 cadence-scoping tweak is NOT the fix; the unlock
is #0028 Ask 1 (couple the CS solve to the subject's realized pitch
contour over common offsets). Findings appended to #0028 (still open).

Validate.py: 28 findings valid. Full suite: 455 passed, 1 xfailed.

