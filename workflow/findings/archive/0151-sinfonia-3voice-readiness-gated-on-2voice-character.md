---
id: 151
slug: sinfonia-3voice-readiness-gated-on-2voice-character
severity: medium
scope: src/composition_model/imitative, src/episode, src/exordium, src/checker, src/planner, data/genres, data/exordia
rules: [D004, D005, D009, A005]
blocked_by: []
disposition: wontfix
---

# 3-voice sinfonias are gated on 2-voice character (#0118), not on missing plumbing

> **Reassessment 2026-07-12 (operator "reassess 151"): SHELVED / wontfix.** The
> premise below — "sinfonia is `blocked_by` #0118; make two voices sing first, then
> character transfers up" — no longer has a live path: **#0118 is itself now
> `wontfix`** (the gesture-stream 2-voice composer was ear-rejected and its code
> removed, @bb671a5). With the prerequisite abandoned and `voice_count` charter-locked
> at 2 (sinfonia 🔒), there is no active route to the musical gate, so the 3-voice
> sinfonia is shelved. This analysis is kept as the architectural record of WHY — do
> **not** rebuild the ~2,700-line interior-voice plumbing on spec. `blocked_by` cleared
> (the blocker is closed, not open). **Still correct regardless of the shelving**, worth
> extracting as their own small findings on demand (they improve the 2-voice base
> today, un-gated by the sinfonia): the checker's fourth-over-a-lower-third over-flag
> (§"The validator is 2-voice-shaped"), the now-unguarded #0076 cs2 contract, and the
> three doc-drift spots (§"Small independent cleanups").

## Verdict

The engine is **not ready** for 3-voice sinfonias, and the honest reason is not
engineering — it is that the deficiency that killed 3-voice the first time is a
**per-line** deficiency the 2-voice base has not yet cleared. A full 3-voice
sinfonia was built, reached technically-clean counterpoint (~0 R015 after #0076 /
#0100), and was **excised on taste** on 2026-06-28 (c45aacb): the operator's ear
called all three voices "too busy, mushy, noodling," and both fix attempts
(density-thinning #0107, function-roles #0113) were ear-rejected. The ruling then
stands now: *life = direction + conversation, not more correct notes.*

Rebuilding the deleted machinery returns the engine **exactly** to that
clean-but-lifeless output. So sinfonia readiness is downstream of
[[0118-gesture-stream-2voice-composer]] — make **one** line sing with
composer-distinct, directed character first. This finding is therefore
`blocked_by: [118]`.

Decisive evidence for the framing: adding the third voice made the result
**worse, not richer**. If the deficit were merely thin sonority, a third voice
fills the triads and masks it; instead the ear heard *more* mush. That only
happens when the flaw is in each line's direction/interest — voice count
amplified it. The problem is upstream of polyphony.

## Repro (the concrete defects on `voice_count: 3` today)

There is no shipped 3-voice genre; the path is reachable only via a hand-authored
brief. On such a brief today:

1. **Crash — cadence renderer asserts two voices.** `assert len(spec.octaves) ==
   2` ("v1 renders two voices") fires for any 3-voice piece routed through the
   cadence renderer. `src/cadence/cadence_render_pipeline.py:62`. Its own
   docstring (`:278-282`) still describes the deleted `layer_interior_voice`
   3-voice fill (doc drift).
2. **Silent 2-voice exposition.** The three surviving exordium recipes name only
   voices 0/1; `three_part_exposition.yaml` was deleted. A 3-voice plan schedules
   a voice-2 exposition entry that renders **no notes** — a plan/render mismatch,
   silently a 2-voice opening. `data/exordia/`, `src/composition_model/imitative.py:271-281`.
3. **Silent thin development.** `entry_planner_build.py:258-265` builds lead + a
   single countersubject; the third voice is silent for whole entry spans, flagged
   in a live `"provisional for three voices"` comment.
4. **Crash — no 3-voice keyboard ensemble.** `assert len(voices) == voice_count`
   with only `harpsichord.yaml` (2) and `harpsichord4.yaml` (4) on disk.
   `src/mix/ensemble_loader.py:86`.

## What is actually READY (latent, parametric — not the blocker)

Most of the engine never lost 3-voice capability; it has no genre that turns it
on. Verified by a 7-subsystem cited survey + adversarial pass (2026-07-11):

- **Subject + cs2 generation: works end-to-end today.** A `voice_count:3` brief
  with two inversion distances produces a clean subject+cs1+cs2 triple (empirically
  run, seed 42). The whole CS solve/gate/validator stack threads `list[FixedVoice]`.
  `src/subject_generator/generate_candidate_assembly.py:49-124`,
  `countersubject.py:75-166`.
- **Planners: N-parametric.** Entry planner schedules one entry per voice;
  plan-invariants are voice_count-keyed, clean at 3. `entry_planner_sequence.py:104-105`,
  `plan_invariants_checks.py:75-98`.
- **Checker: fans out over all voice-pairs**, 3-voice enumeration unit-tested.
  `piece_checker_applicator.py:16-84`.
- **Render / notation / mix: least blocking, genuinely voice-count-agnostic.**
  One track per voice; a 4-voice keyboard ensemble already renders end-to-end.
  `tools/reaper_render.py:262-267`.

## What was DELETED — the engineering cost (bounded, not research-hard)

The 3-voice **render orchestration** was excised (git `d1a9280`), not the
counterpoint math. The load-bearing primitive — solve one line against a frozen
pair — **survives intact and tested** (`solver_path.py:_find_path`; multi-neighbour
fold test green). What is gone is ~2,700 lines of cyclically-dependent machinery:

- `render_middle.py` (887 lines): `_layer_middle_voice`, `_solve_three_voice_joint`,
  `layer_interior_voice`. It **will not import** — 4 dead symbols
  (`solve_episode_joint`, `InteriorOuter`, `FunctionSchedule`, `function_schedule`).
- `function_realisers.py` (797) + `function_schedule.py` (385): the lead/follower/
  walking/filler role model — i.e. #0113's ear-rejected "function-roles" attempt.
- The `solve_episode_pair` joint delta (~633) + ~950 test lines. Commit stat:
  3,544 deletions.

This is **recoverable from git** (`d1a9280^`) and is tractable, drift-reconciling
engineering — **not** an open research problem. Note the shipped clean output came
from the deleted **joint-3 co-optimise** (approach A), *not* the surviving
`solve_voice` primitive (which drove only the fallback). A cheaper path may exist:
deliberately choose a `solve_voice`-layered interior (never co-optimised),
sidestepping `function_realisers`/`function_schedule`/`solve_episode_joint`
entirely. Either way the engineering is not the gate.

## The validator is 2-voice-shaped (a prerequisite fix regardless)

The checker *runs* on 3 voices but *reasons* like 2, in both directions:

- **Over-flags:** the perfect fourth is unconditionally dissonant (no chord
  context) — `PIECE_CONSONANT_SEMITONE_CLASSES = {0,3,4,7,8,9}`, no 5
  (`src/common/constants_piece.py:18`). A legitimate first-inversion (6/3) triad
  holding a fourth in the upper pair on a cadence downbeat is promoted to a **hard
  error** (`piece_checker_dissonance.py:38-47`, `piece_checker_sections.py:79-90`).
  This is exactly #0100 — the generator was forced to avoid *all* such fourths,
  producing the "hollow, unsupported fourth" the ear hears as thin. **Part of the
  lifelessness was a technical over-constraint.**
- **Under-flags:** no chord model — hidden octaves/fifths in the outer pair and
  doubled leading tones pass silently (`piece_checker_parallels.py:19-40`).

So for 3 voices, "checker-clean" ≠ "counterpoint-clean." Teaching the checker a
minimal chord context (fourth-over-a-lower-third is consonant) is bounded and
needed no matter what.

## The musical wall — confirmed unsolved, unadvanced

The adversarial history pass found **no** post-excision work that built
"direction + conversation" for simultaneous voices. New models — fortspinnung
(figure+ground tower), ritornello/bwv1054 (`voice_count:2`, *temporal* frame/solo),
periodic, fantaisie — none touch the simultaneous 3-equal-voice hand-off that
failed. The 2026-07-09 ruling ([[bob-critical-isolation-assessment]]) re-confirmed
**after** the excision that an automated coherence oracle is proven infeasible —
the ear is the only gate, and it already said no twice.

Honest refinement: some reusable **direction** scaffolding now exists that did not
in June — fortspinnung's `DramaturgicArc` tension-curve + register apices;
ritornello's temporal call-response. But both target figure+ground / 2-voice; the
interior voice still gets no role. "Direction + conversation" splits into:

- **Direction / character** (a line goes somewhere; motivic shape; a hand) —
  fully a per-line problem = **#0118**. Finish it and it transfers straight up.
- **Role management among simultaneous equals** (who leads, who recedes) — trivial
  at 2 voices (binary, ear-approved), only bites at ≥3. Genuinely new; cannot be
  rehearsed at 2.

"Finish 2-voice and 3-voice falls out" is ~90% true: #0118 buys direction,
character, and basic dialogue — the bulk of what failed; the residual 10%
(three-way role management) is the only truly 3-voice-native problem.

## Recommended sequencing (do NOT rebuild plumbing first)

1. **#0118 — make two voices carry character** (its ruler is the measurable gate).
   This is the real prerequisite; a 2,700-line rebuild before it builds toward a
   known rejection.
2. **Fix the checker's fourth-over-a-lower-third** (bounded; unblocks clean 3-voice
   harmony; correct on its own terms).
3. **Cheap experiment before any rebuild:** prove "conversation among simultaneous
   voices" reaches the ear, reusing the `DramaturgicArc` + register-apex
   scaffolding — possibly at 2 voices or figure+ground 3-voice. If it cannot pass,
   stop; the rebuild is wasted.
4. **Only then** restore the interior-voice orchestration (git `d1a9280^` or the
   cheaper `solve_voice`-layered interior), wire cs2 into the entry chain, ship the
   `three_part_exposition` recipe + a `voice_count:3` genre + `harpsichord3.yaml`,
   loosen the cadence assert. Audition on a **multi-seed sweep** (#0100 was
   invisible to single-seed checks), not one seed.

## Small independent cleanups (not blocked, cheap, correct regardless)

- **#0076's guarantee is now test-unguarded.** `check_three_voice_pair_never_lacks_cs2`
  was deleted; its replacement `check_generate_fugue_cs2_contract` has a stale
  docstring asserting the reverted "cs2 may be None" contract and `pytest.skip`s
  when cs2 is None — it would not fail if the guarantee regressed.
  `tests/sg_generate_test.py:602-619`.
- **No validation binds `voice_count` to `len(inversion_distances)`.** A 3-voice
  brief with one distance silently skips cs2 and under-fills.
  `generate_candidate_assembly.py:75`, `brief_resolver_genre.py:142-143`.
- **Doc drift:** `imitative.py:3-4` docstring still advertises "sinfonia";
  `generate_candidate_assembly.py:112` names the deleted `three_part_exposition`;
  `cadence_render_pipeline.py:280` references the deleted `layer_interior_voice`.

## Acceptance ("ready" is defined as)

A `voice_count:3` sinfonia genre composes end-to-end (no crash, no silent 2-voice
sections), passes the checker across a multi-seed sweep, **and** the operator's ear
accepts the three-voice texture as directed conversation rather than noodling —
the bar #0107 / #0113 failed. The engineering gates (1) and the musical gate (3)
are separable; readiness requires both, and (3) is `blocked_by` #0118.

## Provenance

Assessment 2026-07-11: a 7-subsystem cited survey (subject/cs2, exposition, episode
solver, planners, render/notation/mix, checker, 2-voice base) + a 3-lens adversarial
pass (engineering / counterpoint / operator-history). The engineering pass corrected
the episode reader's optimistic "medium / recoverable verbatim" restore estimate to
the ~2,700-line figure above by reading the actual `d1a9280` delta and the dead
imports. Relation: [[0118-gesture-stream-2voice-composer]] (the prerequisite),
[[0150-imitative-physical-leap-short-subjects]] (open, in the shared entry code a
third entry stresses harder), archived #0076 / #0100 / #0107 / #0113 (the built-then-
excised sinfonia).
