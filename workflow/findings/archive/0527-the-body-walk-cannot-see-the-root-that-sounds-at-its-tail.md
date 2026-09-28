---
id: 527
slug: the-body-walk-cannot-see-the-root-that-sounds-at-its-tail
severity: medium
disposition: implemented
scope: planner.harmonic_grammar (plan_phrased_progression, the run guard), planner.harmonic_grammar_sampler (_forbidden_next, _close_is_reachable), planner.harmonic_planner_dominant (the final prep, the sequence bloom), composition_model.device_schedule_model (the terminal close)
rules: [D010, D002, D008]
blocked_by: []
---

# The body walk cannot see the roots that sound at its tail, so it breaks its own one-root-per-bar rule

Filed with the operator's approval (2026-09-28, "all 4" on the swell session's list). Full analysis:
`docs/Tier3_Design/prelude_break_plan.md` §5.3 B1, the notes *"Surfaced 2026-09-25"* and *"The
final-prep close, measured, and a fix attempted and REFUSED"*.

## Problem

The device-schedule body promises one root per bar (`body_max_root_run: 1`, operator 2026-08-16: a
held root re-seats the spun figure identically, so a repeated root is a repeated bar). The phrase walk
enforces it (`harmonic_grammar_sampler._forbidden_next`, `_close_is_reachable`) -- on what it PLANS,
not on what SOUNDS. Two passes downstream change what sounds, and the guard sees neither:

- **(a) The final prep overwrites the walk's close.** The walk plans its last two body bars as
  `TONIC_CLOSE` (5, 1); `harmonic_planner_dominant._apply_dominant_prep` then stamps them V/V, V. The
  walk may put degree 2 on the bar before; the sequence bloom (`_apply_sequence_applied_dominants`)
  turns that ii into a V/V too, because the walk's next degree was 5. The same V/V sounds twice.
- **(b) The guard compares raw DEGREES across a key seam.** The walk's history runs straight through
  phrase boundaries but its values are degrees in each phrase's own key, so two phrases meeting on
  one pitch class (D as I of D, then D as V of G) pass as different degrees.

## Repro

`prelude` and `toccata_prelude`, seeds 1-30, organ consort, master `9e97ebfcf`: 21 of 59 pieces sound
one root on two adjacent bars at the tail -- (a) 8 pieces (`prelude` Bb/1, Bb/8, F/19, Eb/30;
`toccata_prelude` C/19, F/30, G/1, G/8), (b) 4 (`toccata_prelude` F/6, C/28, F/17, G/20), and 9 gather
pedals, which hold V by design. Two carry a checker ERROR, both `literal_repeat` in the leaping bass,
which strikes root and fifth and so cannot show a quality change: `toccata_prelude` G/1 (a) and G/20
(b). The evidence folder was deleted 2026-09-28; a fix re-measures in its own checkout.

## What was tried

Planning the prep's roots (2, 5) as the terminal close (built and refused; branch deleted 2026-09-28) removed all eight
(a) duplicates and G/1's error, byte-identical elsewhere. But it newly ADMITS V on the last free bar
(the old (5, 1) forbade it only by the run rule): V -> V/V is a retrogression, the bar before then
blooms to V/V, the sequence span "carries a V/V" and flips texture span-wide
(`auto_texture_sequences`), and the figure re-seats -- Eb/23 went up to G6 and Bob named the jump.

## Design questions (why this needs its own session)

1. What may precede the final V/V? The corpus is thin: of 20 motion preludes one approaches its final
   cadence through V/V (850: vi/vii -> V/V -> V), and 1731 writes ii -> V/V on ONE root within a bar
   (a chromatic inflection) -- so a repeated ROOT is idiomatic where the third visibly changes, and the
   fault is the IDENTICAL duplicate. A rule must say which, per texture (the leaping bass cannot show a
   third; the spun figure can).
2. The run guard in pitch classes across seams (b) changes every walk after its first key seam -- a
   re-plan of most pieces' harmony, ear-gated.
3. The bloom, the prep and the span texture are three passes after the walk; the fix must keep the
   walk the single place the tail is planned (D002/D008), not repair it afterwards.

## Fix sketch

Plan the tail in the walk: the terminal close as it sounds (the attempt's `terminal_close`,
`takes_dominant_prep`), PLUS the approach to the V/V as a planned function (pre-dominant or tonic
before it, never V or vii; ii only where the realisation can state the raised third), PLUS the guard
in pitch classes -- measured on the preludes slice's decorated finals before code, predicted, Bob-gated.

## Resolution

Implemented 2026-09-28 on `s/f0527-tail-roots` (design, measurements, predictions and the read:
`docs/Tier3_Design/prelude_break_plan.md` S5.3, "#0527 -- the walk plans the roots that SOUND").

- **The walk plans what sounds.** Its state is the sounding pitch class, and the run and alternation laws
  compare ROOT SETS (`planner.fixed_roots.root_set`: a minor 6 or 7 carries the semitone the #0360 quality
  draw may raise it by), so a key seam compares what is heard -- (b). Single-key walks are unchanged
  (14,400 of 14,400 identical).
- **Every bar a later pass fixes reaches the walk first** as a `FixedRoot`, through the predicate its pass
  fires on (`composition_model.device_schedule_sounding_roots`): the final prep's V/V then V
  (`takes_dominant_prep`), each voiced seam's pivot (`voices_seam`), the gather's arc (its later V7s an
  authored hold). The walk plans every other bar against them with a lookahead that never leaves a later
  bar without a legal root -- (a).
- **Design question 1, answered as a law** (`fixed_roots.final_approach`): the bar before the final V/V
  sounds neither home V nor vii, nor the V/V's root, nor a chord holding the natural of a pitch the V/V
  raises -- I, iii, vi in major; i, III in minor. The half-bar clock's second chord there obeys it too.
- **Closes are drawn to fit** the fixed roots around them (`planner.phrase_close_fit`); **one owner per bar**
  -- the gather's bars are `authored`, so no prep stamps them and no pivot arrives on them; and **a guard**
  (`device_schedule_sounding_guard`, D010) refuses a grid whose body does not sound its plan.

Measured, `prelude` + `toccata_prelude` seeds 1-30, organ: barlines repeating a root outside the gather's
authored hold 32 in 25 pieces -> **0**; G/1's and G/20's `literal_repeat` errors gone; every other genre
byte-identical. Every device-schedule piece moves (median 40% of notes) -- including Bb/1 and 006, which
Bob reads FIT. One new ERROR (toccata F/10 b10) is the leaping bass's standing two-pitch ping-pong
(`spun_leapbass`), present on master throughout and never in BWV 850 -- recorded in the design note, not
this finding's mechanism.

