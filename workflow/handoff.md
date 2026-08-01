# Handoff -- 2026-08-01 findings drain, second pass

Read this, then `todo.cmd`. Every ruling and measurement below is also written into the
finding it governs; this file exists so a fresh session knows where it stands in one read.

## The one thing to decide first

**Four findings now converge on ONE absent planner output: a per-bar figure register
TRAJECTORY.** `figuration_span_frame.fig_register_target` has been wired since the previous
session -- absolute-bar indexed, continuous across span boundaries -- and **nothing has ever
stamped one**, so it returns the module constant every time.

* **#0229** is down to this as its last route; every other one is built and refused (table
  in the finding).
* **#0244**'s four low semiquavers are a DRIFT down the falling-fifths circle, not a height.
  No single target can answer a drift.
* **#0246**'s pedal phase cannot climb: its peak is pinned at the top rung of a three-rung
  ladder by a D013 seam guard that is itself correct, so a peak-menu climb is a MEASURED
  no-op. A climb needs a register vocabulary wider than the ladder.
* **#0207** phase 2 is ruled to drive register + density, and register means this.

That is a planner build (`device_schedule_model` / `prelude_arch`), and it is the operator
decision worth making before any of the four is touched again.

## What the operator's rulings produced

**#0165 -- IMPLEMENTED.** The pedal drone runs the mined stepwise cascade. Predicted to hit
a `parallel_perfect` on the first compose; measured over 54 pieces, **hard faults unchanged**
(23 and 27, exactly the baseline). The drone-only restriction is what removes the risk, and
both halves of that claim ship as fixtures.

**#0123 -- IMPLEMENTED.** The fortspinnung wheel's laps shrink -- each turn opens one station
deeper -- instead of repeating verbatim. C/seed-42 is 21 bars, down from 27. Faults 94 -> 90.
The D006 "no two adjacent laps identical" checker ships with the old shape as the fixture it
rejects.

**#0229 + #0244 -- the ruled span-centred target was BUILT, MEASURED and REFUSED BY THE EAR.**
The numbers were good (running notes below the planning floor 220 -> 8 over 36 pieces, faults
unchanged, the reported repro's four sub-C2 notes gone). Bob, blind, rejected it twice in the
same terms: *"the section has no foundation"*, *"the exchange barely reads as an exchange"* --
the carrier swap is invertible counterpoint and must invert at the DOUBLE octave, so seating
the span-centre above the target lands the bass in the tenor and the section is rootless. He
named the opening's own B1/D2/E2/F2 as the foundation it throws away, which is BELOW the
planning floor the fix wanted to enforce. **A running spun bass lives in the bass.** Reverted.

What did land from that work: **the bass-led support now clears the figure by a minor sixth.**
The interval is the ear's own boundary from the same A/B -- 1, 2 and 5 semitones rejected, 8
accepted. An octave was tried first and refused: it lifts lines that were already clear.

**#0134 -- RE-SCOPED (the ruling's step one), not built.** Two results:
* the spec it is written against, `docs/Tier3_Design/dance_idiom_model.md`, was PRUNED at
  `6d27e2b8`. Recover with `git show 6d27e2b8^:docs/...`. Five live docs still linked to it;
  they point at the finding now.
* the overlay is **already voice-count-neutral** in three of its four facets, so building it
  does NOT reintroduce the 4-voice arioso surface. The fourth, the sarabande's beat-2 accent,
  must NOT be built by teaching `is_strong_beat_onset` the dance's accents -- that is the
  metric-consonance authority, and a dance-dependent strong beat makes the DISSONANCE RULE
  dance-dependent. The lever is `rhythm_budget._metric_fit` (an agogic accent). Build order
  is in the finding.

## Two red-on-master checks found and filed

Both pre-existing, both confirmed against `01bc6843`, neither caused by this session:

* **#0249** -- `check_passacaglia_uses_a_distinct_bass_ground` fails. The ground is
  `(1, 7, 6, 5)` (the descending tetrachord), the test wants `(1, 4, 7, 5)`. Which is right
  is a data question. **Do not fix it by retyping the assertion.**
* **#0250** -- `domain_plan.py` is 88 statements against M008's cap of 80 (87 before this
  session). `lawcheck_run` lints only the paths it is given, so it is reported only when
  someone happens to ask -- the same shape as the `check_l025` trap. The fix is a split, not
  a raised cap.

The same lint showed this session's own change pushing `figuration_pedal.py` from clean to 82;
fixed at source in the same commit rather than filed.

## Three things measured and refused, so they are not re-attempted

1. **The span-centred target** (above) -- clean on every metric, rejected by the ear.
2. **#0246's registral climb through the peak menu** -- a no-op, because `_seam_safe_open_peak`
   already runs the opening peak to the menu's top over a dominant pedal.
3. **`D.pedal.expands` restored to the mined distribution** -- still a D003 lie, but for a NEW
   reason: a DEVICE pedal span is routed to the recipe-driven VM (`realizer/realize_span`),
   not to `figuration_pedal`, and the VM realises `F.arpeggio` only. One renderer is ahead of
   the other. `base_recipes.yaml` records that in place of its stale claim.

## Hazard hit this session

`git stash push -- <path>` on a tree with no changes there creates NO stash, and the following
`git stash pop` then pops the repo's preserved `s/idiom-chromatic` stash into your worktree.
The stash stack is shared across worktrees. Commit before any stash-based A/B, or better, use
`git diff > patch` / `git checkout -- <paths>` / `git apply patch`, which is what the rest of
this session used.

## Where the work is

Worktree `serenda-wt/drain-findings` on branch `s/drain-findings`, clean. `master` and
`maurice` are level with it. Not pruned -- pruning was not authorised.

## Ear-gated and awaiting audition

Three landed changes move notes and have not been auditioned: the bass-led support clearance
(6 of 36 pieces), the pedal drone cascade (every pedal-bearing piece), and the fortspinnung
lap shrink (every fortspinnung piece's length). Each is one revert away.
