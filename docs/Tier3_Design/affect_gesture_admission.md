# Affect-owned gesture admission (gesture-gate + affect leap-model rethink)

Status: SUPERSEDED 2026-06-21 by `composer_gesture_steering.md` (§2.1/§4).
The `allowed_gestures` hard allow-list this doc proposes was implemented
(#0027) and has now been **removed**: it is a hand-maintained taste
artifact, barely rendered anything in practice (#0028), and collided with
any swapped (mined) pool. Admission is now unconditional (every pool gesture
is admitted, subject only to the hard e/f/g legality and the D013/R015
statement walk) and character is steered SOFTLY by `gesture_pool_bias` plus
a computed affect/mode congruence term. The problem analysis below stays
valid; the allow-list *solution* does not -- read
`composer_gesture_steering.md` for the current design.

Original status: APPROVED 2026-06-15 (operator). Superseded the Phase S
`gesture_gate_waivers` mechanism (docs/Tier3_Design/subject_gestures.md).
Tracked by finding 0027-affect-owned-gesture-admission.

## Problem (evidence)

At the committed config (invention `subject_length_bars` 3,
`km_max_notes_offset` 3, `gesture_pool_bias` 0.5,
`gesture_gate_waivers` []), a survival-funnel sweep over the five
batch seeds (tools/gesture_sweep.py --probe) shows ZERO of the curated
head gestures reach render. Three reach the candidate pool
(`dance_bourree_upbeat` 3/5 seeds, `triadic_leap_fill` 3/5,
`triadic_wide_4` 2/5) but their pairs are rejected by the line-span
cap / D013 statement walk in `generate()`'s retry funnel, which then
returns a plain enumerated subject. The rest die before the pool.

The gates that kill gestures fall into four classes, and only one is
"well-meaning but wrong":

1. **Interest gates** (`no_repeat`, `tonic_cap`, `characteristic_leap`)
   -- quality heuristics tuned for the MACHINE-ENUMERATED candidate
   pool, where a repeated note or a stepwise opening usually signals a
   dull candidate. A curated gesture repeats notes on purpose
   (`rhythmic_hammer`) or is deliberately stepwise (`scalar_run_6`);
   the heuristic reads intent as defect. Kills ~6 gestures.
2. **`max_leap`** (legality) -- the affect's `max_leap_semitones`,
   doing double duty as gesture-opening admissibility AND the
   generated-continuation budget. Bold gestures exceed it. Kills ~10.
3. **Line-span cap** -- a hard post-hoc reject of pairs whose line
   spans more than 13 diatonic steps (texture coupling). Rejects the
   pool-reaching wide gestures.
4. **`chord_membership_e`** -- the deliberate strong-beat
   chord-membership wall that bridges to the (unbuilt) suspension
   machinery. Out of scope here; stays intact.

`gesture_gate_waivers` is a bandaid: it answers "disable gate X
globally" when the real question is "does affect A accept gesture G."
That is the wrong granularity (global, not per-affect) and the wrong
mechanism (suppress a quality check rather than declare musical
compatibility). No setting of the waivers can be right.

## Principle

Admissibility of a curated gesture is a property of the
**(affect, gesture)** pair, DECLARED by the affect, not enforced by
quality heuristics. An affect's allow-list IS the admission policy:
listed -> guaranteed in; unlisted -> never instantiated for that
affect. The affect's "no" is the entire character filter for gestures.

A gesture on an affect's list MUST be usable -- not merely tolerated.
A character/quality gate may not veto it, and the gesture-agnostic
texture constraint (line-span) may not HARD-reject it; it becomes a
relaxable cost the solve fights to satisfy.

## The four moves

1. **Affects own an allow-list.** Each affect declares the gestures it
   admits (by name; character/archetype grouping is a possible
   compaction if lists grow). This is where "some affects rightly
   reject some gestures" lives, expressed once, in one place.

2. **Interest gates scoped to the enumerator.** `no_repeat`,
   `tonic_cap`, `characteristic_leap` apply ONLY to enumerated
   candidates. A curated gesture is pre-judged interesting by
   curation, so they never run on it. The waiver concept is deleted
   with them.

3. **`max_leap` role split.** Allow-listing a gesture licenses its
   head leaps; `max_leap_semitones` reverts to governing only the
   generated continuation / CS. A bold gesture an affect admits is no
   longer vetoed by the same cap that (correctly) keeps the
   continuation tame.

4. **Line-span: hard reject -> soft cost in the solve.** The line
   span is fixed by the kopfmotiv+continuation solve, so it cannot be
   costed down after the fact; the constraint moves INTO the
   continuation/CS objective so the solver prefers coupling-friendly
   contours, spilling past 13 only when a sanctioned gesture genuinely
   cannot be kept coupled (then the hand widens rather than the
   subject being dropped). This is the D010 "prevent, don't
   detect-and-retry" move named in the 2026-06-15 D013 analysis; it
   retires an L003 wart (a hard range-style reject in a "soft hints
   only" codebase) and slots into the R014 hierarchy as a relaxable
   texture preference.

Scope note: D013 parallels and CS infeasibility stay HARD -- they are
correctness and solvability, not calibration; an "allowed" gesture
cannot license a parallel fifth. But an allowed gesture that keeps
hitting them is a signal to fix the coupling/anchoring at source
(D008), not to silently fall back to a plain subject.

## Schema sketch

- Affect YAML gains `allowed_gestures: [<name>, ...]` (resolver
  validates each name against head_gestures.yaml).
- Kopfmotiv search: gesture admission becomes a membership test against
  the resolved affect's allow-list; the interest-gate block runs on
  enumerated candidates only.
- Continuation/CS objective gains a line-span cost term (a function of
  the pitch levels); the hard `MAX_LINE_SPAN_DIATONIC` reject in
  `generate()._attempt_pair` is removed or demoted to a final safety
  ceiling well above the soft target.

## Resolution path (binding work items; no deferral -- D014)

1. Author the per-affect allow-lists. This is a MUSICAL-TASTE artifact
   (operator / Bob); the engine holds the data, a composer decides
   which affect admits which character. Gate on the subjects-tab
   audition.
2. Affect-schema migration + resolver validation for `allowed_gestures`.
3. Kopfmotiv gate restructure: interest gates enumerated-only; gesture
   admission = allow-list membership. Remove `gesture_gate_waivers`.
4. Split the leap model: head-leap licence from the allow-list,
   `max_leap_semitones` for the continuation only.
5. Relocate the line-span constraint into the solve as a relaxable
   cost; calibrate its weight against the other R014 constraints.
6. Keep byte-identity on the NON-gesture (enumerated) path as the
   regression gate throughout.

## References

- D013 / line-span analysis, 2026-06-15 (line-span is the retry
  driver; D010 prevention recommended) -- workflow/completed.md.
- Laws: D010 (guards detect, generators prevent), A003 (rules are
  data), L003 (soft hints, no hard range constraints), R014
  (relaxation order), D008 (no downstream fixes), D014 (no deferral).
- Phase S design (the waiver mechanism this supersedes) --
  docs/Tier3_Design/subject_gestures.md.
