---
id: 37
slug: cs-suspension-reward-self-vetoes
severity: medium
disposition: open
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
