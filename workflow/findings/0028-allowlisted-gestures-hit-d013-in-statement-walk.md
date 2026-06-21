---
id: 28
slug: allowlisted-gestures-hit-d013-in-statement-walk
severity: medium
scope: subject_generator/generate, subject_generator/solver
rules: [D008, D013, D015]
disposition: implemented
blocked_by: []
---

# Allow-listed gestures lead the kopfmotiv pool but their pairs hit D013 parallels in the statement walk, so generate() silently falls back to a plain enumerated subject

## Repro

Committed config (gesture_pool_bias 0.5, the #0027 allow-lists in place).
Funnel probe + a DEBUG compose on Freude C seed 42:

```
python tools/gesture_sweep.py --probe briefs/v1_freude_c.yaml --seed 42
# admitted == reached_pool == {dance_bourree_upbeat, scalar_run_4,
#   scalar_run_6, triadic_ascending_3, triadic_leap_fill}; selected = None

# DEBUG generate() on the same seed:
#   "kopfmotiv seeded by head gesture 'dance_bourree_upbeat'"   (pool[0])
#   "pair from seed 42 rejected: 4 intrinsic statement fault(s):
#        ['parallel_perfect','parallel_perfect','parallel_perfect',
#         'parallel_perfect']"
#   -> retry lands on an enumerated subject; final pair.gesture is None
```

The gesture-born candidates now LEAD the shuffled pool (pool[0] at bias
0.5 is `dance_bourree_upbeat`), so the admission half (#0027) works. They
die one layer later: `_attempt_pair`'s D013/R015 common-offset statement
walk finds parallel perfects in the pair's canonical statement, the
attempt is rejected, and the deterministic retry sequence returns a plain
enumerated subject instead. Across the five batch seeds only Klage Am 99
(`chromatic_neighbour`) survives to render; every Freude gesture is
dropped this way.

## Cause

D013 parallels stay HARD by design (#0027 scope note: correctness, not
calibration -- an allowed gesture cannot license a parallel fifth). The
parallels are intrinsic to the pair's STATEMENT alignment (subject above
CS at the pair's own pitch levels), so they trace to the gesture-vs-CS
coupling, not to the admission gate:

- The CS kopfmotiv is a transform (inversion family) of the subject
  kopfmotiv (countersubject.generate_countersubject ->
  transform.generate_cs_kopfmotiv_candidates). For a bold/wide gesture
  head the inverted prefix plus the CS body solve can sit in parallel
  perfect motion with the subject at common offsets the attack-sampled
  internal gate does not catch but the statement walk does.
- generate()'s retry funnel then does exactly what #0027 says it must
  NOT do: it silently substitutes a plain subject (D015 keeps generation
  going, but the gesture's character is lost without a surfaced signal).

This is the D008 "fix at source" case the #0027 design names explicitly:
"an allowed gesture that keeps hitting [D013] is a signal to fix the
coupling/anchoring at source (D008), not to silently fall back to a plain
subject."

## What this finding asks

1. Diagnose, per leading gesture (dance_bourree_upbeat, triadic_leap_fill,
   ...), WHERE the statement-walk parallels arise -- subject-vs-CS prefix,
   CS body, or the answer alignment -- and fix the coupling at source
   (CS transform/anchoring), so an admitted gesture that the affect lists
   can actually be deployed without D013 parallels.
2. Make the fallback non-silent: when a gesture-led pool yields only
   D013-rejected pairs and generate() returns an enumerated subject,
   surface it (L021-style) rather than dropping the gesture quietly.
3. Re-audition: confirm that, post-fix, the per-affect allow-lists
   (#0027, provisional) actually place curated gestures into rendered
   output for the batch affects, not just Klage `chromatic_neighbour`.

## Relationship to #0027

#0027 (affect-owned gesture admission) is the ADMISSION mechanism:
gestures now reach the pool and lead it, and the line-span obstacle is a
relaxable cost. This finding is the next obstacle the mechanism exposes --
the gesture-vs-CS coupling that trips D013 in the statement walk. It is a
consequence of #0027 landing, surfaced by its funnel, not a regression.

## Full-vocabulary evidence (2026-06-16)

The repro above used Freude's small provisional allow-list. To test the
coupling obstacle across the WHOLE vocabulary, a test affect/genre/brief
was added that admits every head gesture:

- `data/rhetoric/affects/full.yaml` (affect `Full`): `allowed_gestures`
  lists all 23 head gestures; tonal knobs mirror Freude so the gesture
  list is the only variable.
- `data/genres/full.genre.yaml` (genre `full`, `default_affect: Full`),
  registered in `planner.formal_planner.GENRE_{DEFAULT,MIN}_BARS` /
  `GENRE_BARS_RANGE` (invention-shaped geometry).
- `briefs/full.yaml`; `tools/gesture_sweep.py` gained `--brief/--out` so a
  single brief can be swept to a SEPARATE report without clobbering the
  committed #0027 one.

Sweep over the five batch seeds at `gesture_pool_bias` 0.5 and 1.0
(`workflow/gesture_sweep_full.md`):

- Admission works at scale: ~15/23 gestures clear the allow-list + e/f/g
  legality and reach the pool (vs the handful Freude admits). Five die at
  the admission legality wall `chord_membership_e` (both chromatic
  descents, `rhythmic_hammer`, `rhythmic_repeated_accel`,
  `triadic_ascending_4`) -- the expected #0027 do-not-fix deaths, NOT this
  finding.
- **Of the ~11 that reach the pool, only `triadic_leap_fill` and
  `triadic_wide_4` ever survive to render -- on every seed and at both
  bias levels.** Every scalar / compound / rhythmic / chromatic gesture
  reaches the pool and is then lost. The invariance under per-seed pool
  reshuffling (`kopfmotiv.py` `rng.shuffle`) rules out ordering luck: the
  loss is systematic to the head shapes -- the gesture-vs-CS coupling this
  finding names, not admission and not pool promotion.

So this finding's obstacle is GENERAL: the D013/R015 statement-walk death
is the single gate standing between essentially the entire curated
vocabulary and rendered output. Fixing Ask 1 at source is what unlocks the
vocabulary as a whole, not just individual Freude heads.

Scope note: the full-vocabulary sweep demonstrates the COLLAPSE (only the
two triadic heads render); it does not by itself attribute each lost
gesture to D013 vs an earlier continuation-gate failure -- the winner-
take-all `selected` stage masks a loser's exact death gate. A per-km
continuation+statement-walk funnel would attribute it, but was judged not
worth a byte-identity-sensitive `generate()` refactor given the mechanism
is already root-caused; the at-source fix (Ask 1) does not depend on that
attribution.

Tooling caveats surfaced during the run, worth their own finding if
`gesture_sweep.py` becomes the audition workhorse: (i) override copies
under `output/gesture_sweep/` went missing / lost keys mid-run
(`tunables_b0_0.yaml` vanished, crashing 4/5 bias-0.0 probes;
`tunables_b1_0.yaml` later lacked `oscillation_penalty`); (ii) the
orchestrator block-buffers stdout (no live progress) -- it should run with
`-u` or flush per probe. Separately, `briefs/full.yaml` seed 13 is fully
infeasible at every bias ("No subjects survived") and wants isolating
(genre config vs seed-specific).

## Diagnosis (2026-06-16) + partial progress

Repro confirmed (Freude C 42, bias 0.5): `pool[0] = dance_bourree_upbeat`,
admitted == reached_pool, `selected = None`. The parallels arise in the
**CS body solve**, not the answer: for a wide gesture head the CS-prefix
inversion transform rejects every candidate
(`transform.py:246-298` `_adjust_for_consonance`, attack-sampled, returns
None for all strategies on a bold head), so the CS body is solved freely
with no anchored prefix; its line then sits in parallel-perfect motion
with the subject at the kopfmotiv-junction common offset created by the
subject's **sustained** gesture-head apex note. The solver's coupling
gates miss it because they are **attack-sampled and degree-collapsed**:
the strong-beat vertical check (`solver.py:184-240`) and the
parallel-perfect avoidance (`solver.py:406-432`,
`_build_parallel_forbidden_pairs` `:754-777`) sample the subject only at
the CS's own attack indices, in the `%7` degree domain -- so they never
see (i) a CS attack during a sustained subject note, nor (ii) the
explicit octave realization the statement walk reads
(`_pair_statement_faults`, generate.py).

Ask 2 (non-silent fallback) -- **DONE.** `generate._log_statement_rejection`
now emits an L021-style WARNING when a gesture-born pair is dropped by the
statement walk, naming the gesture and pointing here; a plain enumerated
rejection stays INFO. Verified on the repro (the
`dance_bourree_upbeat` drop now warns) and locked by two falsifiable
caplog tests in `tests/sg_generate_test.py`.

Asks 1 + 3 (fix the coupling at source; re-audition) -- **deferred,
open.** The at-source fix is a CP-SAT coupling change: drive the CS
solve's parallel/consonance constraints over the **union of common
offsets** of CS and subject (including CS attacks during sustained
subject notes), and constrain against the realized **pitch-level**
contour, not just the `%7` degree class; secondarily, make
`generate_cs_kopfmotiv_candidates` yield an anchored prefix for wide
heads instead of collapsing to zero candidates. This is a deep,
regression-prone solver change (cf. #0023, where the analogous naive
patch regressed other pieces) and is intentionally left for a focused
pass; the non-silent signal above makes its absence visible meanwhile.

## Focused-pass attempt + verified blocker (2026-06-16, asks 1+3 stay OPEN)

Attempted in the realised-pitch parallel pass (handoff
`workflow/handoff_realized_pitch_parallels.md`, Layer 3), AFTER #0023
Layers 1+2 made the five-seed batch criterion-2 CLEAN at both biases. The
operator ruled "protect the clean baseline": do not ship a Layer-3 change
that regresses a currently-clean seed. Two contained fixes were built and
MEASURED; neither cleanly unlocks gestures without changing a clean seed,
so both were reverted and the deep fix is documented here.

**Verified mechanism sharpening.** `solver.solve_pitch_sequence` models
DEGREE variables only (`d[i] in 1..7`); pitch levels are derived
post-solve. So ask 1's "constrain against the realised PITCH-LEVEL
contour" requires ADDING octave/pitch-level variables to the CP-SAT model
-- a rearchitecture of the ruling-3-frozen subject solver, not a local
edit. The existing coupling gates (`solver.py` strong-beat vertical check;
Step 8 parallel-perfect avoidance over consecutive STRONG indices via
`_build_parallel_forbidden_pairs`) are attack-sampled and `%7` exactly as
the finding states.

**Attempt A -- anchored prefix for wide heads (ask 1, second clause).**
Added a relaxed fallback to `transform._adjust_for_consonance`
(nearest-consonant snap, contour-free, no budget) so a wide head yields an
anchored CS prefix instead of collapsing to zero candidates. Result:
**byte-identical batch output -- a verified no-op.** An anchored prefix
gives the solver the junction, but its parallel gate is still
attack-sampled, so the CS body still parallels at the unchecked offsets and
the statement walk still drops the gesture. Reverted.

**Attempt B -- realised-pitch CS ranking (ask 1, first clause, the
at-source pattern of #0023).** Ranked CS rhythm candidates in
`_solve_best_cs_safe` by `find_pair_parallels` against the subject at the
statement alignment (a dominating penalty), so the CS solve prefers a
realised-clean line. Result: surgical -- 4 of 5 batch seeds byte-identical
(a walk-clean pair already scores 0, so its CS is unchanged) -- but the 5th
(C_42) was PERTURBED to a different clean NON-gesture subject WITHOUT
unlocking its `dance_bourree_upbeat` gesture (the gesture head has no
realised-clean CS the solver can reach; the CS change cascaded into the
candidate-selection gate). Batch gesture-rendering did NOT increase
(Am_99 `chromatic_neighbour` unchanged; no new gesture). So it changes a
clean seed without delivering ask 3. Reverted per "protect clean
baseline".

**Decision.** Asks 1 + 3 stay OPEN. The effective fix is the octave-
variable CP-SAT rearchitecture (pitch-level coupling over the union of
common offsets, including a CS attack during a sustained subject note),
which is genuinely regression-prone against the v8 freeze and the now-clean
batch -- exactly the deep pass the finding reserved. It should be taken on
deliberately, gated on the operator accepting batch-wide CS output churn,
NOT bolted onto the parallel-repair pass. Ask 2 (non-silent fallback
signal) remains DONE. The headline acceptance ("zero criterion-2 errors
batch-wide") is independently met by #0023 Layers 1+2; the dropped gestures
are a calibration/quality gap with a visible signal, not a fault.

## Resolution (2026-06-16) -- asks 1 + 3 implemented (operator chose the deep fix)

The operator elected to take on the deep CP-SAT change (overriding "protect
clean baseline" for this layer, on condition the whole batch re-verifies
fault-clean). It landed, and the batch IS clean -- the "verified blocker"
section above (the contained attempts) is superseded.

**Ask 1 -- realised-pitch CS coupling at source.** The CS solver already
models pitch-level variables (`solver.py` `pl[k]`), so the fix is exact
without a rewrite: a new constraint
(`solver._add_realised_parallel_constraints`, Step 8c) forbids the CS's
pitch-level moves that realise a D013 parallel with a fixed voice at ANY
common offset -- the union of both voices' attacks where both sound,
including a CS attack during a SUSTAINED subject note -- scored EXACTLY by
`is_parallel_perfect_pair` (the `check_piece` authority). It is over
`[d[0], pl[i], pl[j]]`: the opening degree fixes the degree-to-pitch map,
`pl[i]->pl[j]` is the CS move. A `FixedVoice` gained an optional
`pitch_levels` contour to carry the data.

**Gating (the key to keeping the batch clean).** `generate()` hands the
realised contour in for GESTURE-born subjects ONLY. The plain enumerated
heads already solve a clean CS via the legacy degree-class gate, so leaving
them on it keeps every non-gesture subject byte-identical -- the realised
constraint only ever rescues a gesture that would otherwise be dropped,
never churns a clean enumerated line. (The UNGATED variant was measured to
regress bias 0: the CS churn pushed two seeds into episode-skeleton
parallels the figuration repair cannot reach. Gating removes that
cascade.) The prefix-anchoring clause of ask 1 proved unnecessary: with the
solver constraint the CS body is steered clean directly, prefix or not.

**Renderer follow-on.** Extended #0023's realised-pitch repair to the
episode FREE TAIL (`episode_renderer.py`): the directed tail figurates like
a repetition and can realise the same sub-beat parallels, which the per-rep
repair never reached. Same plain-skeleton fallback, gated on a strict
reduction.

**Ask 3 -- re-audition.** Batch gesture-rendering rises from 1 to 2: C_42
now wears `dance_bourree_upbeat` (was dropped to a plain enumerated
subject), alongside Am_99's `chromatic_neighbour`. No gesture-drop WARN
fires anywhere in the batch.

**Verification.** Five-seed batch (C 42/7/13, Am 99/2026): ZERO criterion-2
errors at BOTH gesture_pool_bias 0 and 0.5. bias 0 is byte-identical to the
pre-#0028 (post-#0023) baseline; at bias 0.5 the three non-gesture seeds
are byte-identical and only the two gesture seeds change (both clean).
Falsifiable test: a parallel-fifth pitch-level move is INFEASIBLE while the
contrary move is FEASIBLE (`sg_solver_test`
`check_realised_parallel_constraint_forbids_pitch_level_parallel`). Full
pytest 475 passed / 1 xfailed; validate.py OK. Doc:
`docs/Tier4_Specs/subject_generator.md` pairwise-constraints section
updated. Ask 2 (non-silent fallback signal) was already DONE.

## Superseded implementation (2026-06-17)

The Step-8c hard CP-SAT veto above OVER-CONSTRAINS the CS solve to
infeasibility for gesture subjects that have abundant clean CS (seed 2026
regressed feasible -> no feasible CS). It is replaced by a SELECTION-time
realised-clean filter (solve freely, decline realised-dirty CS, pick best
clean) -- same `check_piece` authority, cannot create infeasibility. See
[[0032-cs-realised-coupling-hard-veto-over-constrains]] for the rework and
verification. The next obstacle (some gesture pairs render but fail the
episode planner's kopfmotiv-skeleton extraction, e.g. seed 44) is
[[0033-episode-planner-kopfmotiv-skeleton-unviable-for-gesture-pairs]].

## Predicate drift closed (2026-06-21)

The selection-time filter (`countersubject._cs_realised_clean`, the #0032
rework) and the pair gate (`generate._attempt_pair`) were TWO copies of "is
this statement clean", and they drifted: the gate later gained a home-key
crossed-minor-2nd reject (`reject_crossed_minor_second: 1`, #0067) that the
selection filter never mirrored, AND the filter realised the CS an extra
octave lower (oct `5 - n_fixed`) where a crossing -- octave-sensitive, unlike
parallels -- cannot appear. So the solver picked a CS it judged clean, the
gate rejected it on the crossing, and the gesture was lost to enumerated
fallback. Reproduced with the mined pool: `bach_chromatic_10` led Klage/Am/3331
and was rejected on `crossed_minor_second`.

Fix: one authority, `generate.statement_pair_faults(subject, cs, brief)` --
parallels/dissonances in every journey-mode key + the home-key crossed 2nd,
realised at the gate's anchor (subject oct 5, cs oct 4). Both `_attempt_pair`
and `_cs_realised_clean` (subject-vs-cs pairing) call it; the answer pairing
keeps its parallel-only pairwise check (#0056). Gate path byte-identical
(Full/42 .note diff clean); enumerated CS selection untouched
(`_cs_realised_clean` runs only for coupled/gesture solves). Post-fix
`bach_chromatic_10` SURVIVES to render on Klage/Am/3331 (0 errors), gesture
character intact. Falsifiable guard: `sg_generate_test`
`check_cs_selection_agrees_with_gate_on_crossing` and
`check_statement_pair_faults_is_the_superset_authority` -- a CS the gate
rejects on a crossing is now declined by the selection filter; a re-divergence
fails them. Full suite green, validate.py OK.
