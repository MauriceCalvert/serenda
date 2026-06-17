---
id: 37
slug: cs-suspension-reward-self-vetoes
severity: medium
disposition: implemented
scope: subject_generator
rules: [A007, D010, R015]
blocked_by: []
assignee:
---

## Problem

The countersubject suspension reward is wired, weighted live, and
self-vetoing: every CS the reward succeeds in shaping is discarded at
selection. The feature cannot emit an audible suspension and only
biases the kept set away from its own intent.

The CS solver rewards the suspension shape `pl[k] == pl[k-1]`
(repeat = preparation) -> strong-beat dissonance against the fixed
voice -> step down, weighted by `suspension_chain_bonus=60` /
`suspension_individual_bonus=40` (`data/rules/cs_weights.yaml`, live
since v1.2 Phase R item 7). But the repeat is a re-articulation, not a
tie.

The single realisation authority for the CS gate,
`harmony.realise_statement_voices` (harmony.py:135), walks
`(degree, dur, pl)` and emits one struck `Note` per element with no
merge step. So the prepared note ATTACKS at the strong beat. The
checker's suspension branch (`piece_checker._dissonance_justified`,
piece_checker.py:701) requires `cur.onset < position` -- the note must
already be sounding -- and the accented-passing branch requires step
approach, which a same-pitch repeat (drop = 0) fails. Result:
`unprepared_dissonance` (piece_checker.py:666). And
`countersubject._cs_realised_clean` (countersubject.py:261) declines
any CS carrying `unprepared_dissonance`.

Net data flow: the 60/40 weights pull the solver toward
suspension-shaped CS -> the gate realises them un-tied -> the checker
flags them -> the gate discards them. In the coupled path the feature
is wasted search pressure that biases selection away from its intent;
in the uncoupled path (no `_cs_realised_clean`) a re-struck
"suspension" survives to output as an R015 warning, never a tied
suspension.

Root cause: single-source-of-truth violation in realisation (A007).
`episode_renderer._tie_suspensions` (episode_renderer.py:2655) merges
the equal-pitch repeat into a held note so the episode path satisfies
R015. `realise_statement_voices` never got the same step, and neither
`entry_renderer.py` nor `exordium_writer.py` ties either. The
CS/exposition surface has no tie mechanism at all; the episode tie is
an island. Generators reward a shape the guard then rejects (D010
inverted: the generator does not prevent what the guard detects).

## Repro

1. `cs_weights.yaml` is live at chain=60 / individual=40.
2. `realise_statement_voices` emits struck notes only:
   ```
   grep -n "tie\|merge\|sustain" src/subject_generator/harmony.py
   ```
   No tie/merge in the realiser.
3. Confirm no tie on the exposition surface:
   ```
   grep -rn "tie\|_tie_\|suspension" src/entry/entry_renderer.py src/exordium/exordium_writer.py
   ```
   No matches. Only `src/episode/episode_renderer.py::_tie_suspensions`
   merges.
4. A CS whose solve scores a suspension (`pl[k]==pl[k-1]` on an
   interior strong beat, dissonant against the fixed voice) is realised
   by `realise_statement_voices` as two struck notes; `check_piece`
   returns `unprepared_dissonance` at that onset; `_cs_realised_clean`
   returns False and the CS is declined.

Corroborating: the solver-isolated `check_susp_2bar_isolated`
(tests/sg_solver_susp_test.py:129) is still `xfail` and the suite still
reports "1 xfailed" at bonus=1000 -- the #0003 resolution predicted it
would flip when a weight moved; it has not. The CP-SAT model may not
reliably reify the shape even at high bonus, independent of the
realisation gap.

## Impact

The CS beat-level tension engine (#0003, pair_design.md section 8) is
inert in output and mildly costly. A reader of `cs_weights.yaml` (and
of the #0003 resolution) believes CS suspensions are active. The gate
verdict is unsound: it approves/declines against a realisation that
does not match what an audible CS would be.

## Fix sketch

Canonical, not a downstream patch (D008). Verify in this order:

1. **Make the xfail pass first.** If the CP-SAT model cannot reliably
   produce the reified suspension at high bonus, tying realisation
   fixes nothing. This is the precondition.
2. **One realiser ties suspensions.** Route the episode tie and the
   statement tie through a single shared merge (push the tie into the
   shared realiser both call, or promote `_tie_suspensions` to common/
   and call it from `realise_statement_voices`). Do not add a second
   parallel tie site (A007).
3. **The exposition renderer must tie too** (entry_renderer /
   exordium_writer), or a gate-approved suspension degrades to an R015
   warning when actually rendered. Gate realisation and render
   realisation must agree.
4. **Unify the preparation definition.** It is currently three: repeat
   (`pl[k]==pl[k-1]`, CS + episode), tie (checker), +1-step (cadence
   template). Reconcile to one so the reward and the guard stop
   disagreeing.

Falsifiable test obligation: a fixture CS with a scored suspension
shape that `_cs_realised_clean` currently declines, asserted to be
KEPT (tied, R015-clean) after the fix; and the converse re-struck
dissonance still declined. `sg_solver_susp_test.py`'s xfail flips to
pass.

## Resolution

The reward was worse than dead: the precondition could not even hold.
The held shape `pl[k]==pl[k-1]` is forbidden three ways at once -- the
adjacent-repeat ban (`d[k]!=d[k+1]`), the a==b-free span table (so equal
pitch levels are unreachable), and Step 2's hard consonance gate (so a
strong-beat dissonance is rejected). `b_eq` was therefore always false;
the 60/40 weights priced a shape the model could never build.

**1. Model (make the xfail pass).** `solver.py` now reifies a suspension
EXACTLY at sanctioned interior strong indices, gated on the suspension
weights AND a single fixed voice (see scoping below): a held repeat
`d[k]==d[k-1]` is admitted only as a prepared dissonance -- consonant
against the fixed voice at the prep onset, dissonant where it is held
(the voice has moved underneath it), resolving DOWN by step to a
consonance. The three guards open precisely there and nowhere else: the
span table gains the held tuple `(a,a,lv,lv)` for that transition (so the
held note keeps its pitch), the repeat ban skips it, and Step 2 allows
`consonant OR held`. The reward is the held bool. Off the suspension path
(`susp_indices` empty) every guard is unchanged -- byte-identical to v8.
The xfail's own fixture (`[1,3,5,1]x2`) never moved the fixed voice
between prep and resolution, so it admitted no consonant-resolving
suspension -- unsatisfiable even with a correct solver. Replaced with a
satisfiable fixture (`[1,5,6,6,...]`); the test now passes and the solver
produces a CHAIN of two consonant-resolving suspensions.

**2. Realisation (A007 single tie).** `_tie_suspensions` is promoted out
of `episode_renderer` to `harmony.tie_suspensions` and called by every
realiser that can carry a suspension: the statement realiser (the CS
gate, `realise_statement_voices`), the episode, entry, and exordium
(`driver.render_exordium`) renderers. The solver emits the suspension as
a re-articulated equal-pitch repeat; the shared merge turns it into the
sustained note `_dissonance_justified` accepts, so the CS gate now KEEPS
the suspension it used to decline, and every rendered surface matches the
gate verdict. Off the suspension path no equal-pitch strong-beat repeat
exists, so the merge is byte-identical.

**3. Preparation definition unified.** The three are reconciled to the
checker's tie: the solver's repeat is tied to a sustain (defs 1->2); the
cadence template already realises its suspension as a sustained template
note, not a repeat (def 3), so it needs no merge and stays R015-clean.

**Scope: single fixed voice only.** A suspension is a relationship
between the solved voice and ONE other; reified against `fixed_voices[0]`
it cannot stay prepared/resolving against a SECOND fixed voice. The
fugue's CS2 solve (against subject + CS1) is therefore excluded
(`len(ctx.fixed_voices) == 1`), leaving the 2-voice CS-vs-subject solve
this finding targets (v1 scope). Multi-voice suspensions are deferred.

Tests: `sg_solver_susp_test` -- the ex-xfail now asserts a true
consonant-resolving suspension (falsifiable: revert the reification and
no held dissonance is producible); `check_tied_suspension_is_r015_clean`
asserts the re-articulated surface faults `unprepared_dissonance` and the
tied surface does not. Full suite: 482 passed, 3 skipped (the fugue CS2
tests skip best-effort when CS2 is infeasible -- enabling CS1 suspensions
made it infeasible for that one seed), 0 failed.

Pipeline audition (operator's to judge): the 2-voice CS now carries
audible suspensions, tied and R015-clean in both the canonical statement
and the assembled piece (no warning sits at a held-note onset; the
invention re-composes deterministically, 0 errors). The CS1 change shifts
the fugue's entry-context dissonance profile (+3 warnings at entry/seam
onsets, NOT at suspensions -- the
[[0036-price-unprepared-strongbeat-dissonance-at-entries-not-constrain]]
territory, audition-gated). Whether suspensions improve the sound, and
whether to re-tune `cs_weights` or extend to multi-voice, is the
operator's calibration step.
