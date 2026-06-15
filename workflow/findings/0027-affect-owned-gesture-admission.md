---
id: 27
slug: affect-owned-gesture-admission
severity: medium
disposition: open
scope: subject_generator/kopfmotiv, rhetoric/affects, subject_generator/generate
rules: [D010, A003, L003, R014, D008]
blocked_by: []
---

# Curated gestures are clobbered by enumerator-tuned gates and a hard texture reject; admission should be affect-owned

## Repro

Committed config: invention `subject_length_bars` 3,
`km_max_notes_offset` 3, `gesture_pool_bias` 0.5,
`gesture_gate_waivers` []. Survival-funnel probe over the five batch
seeds:

```
for s in 42 7 13; do python tools/gesture_sweep.py --probe briefs/v1_freude_c.yaml --seed $s; done
for s in 99 2026; do python tools/gesture_sweep.py --probe briefs/v1_2_klage_am.yaml --seed $s; done
# every probe: "selected": null  -> ZERO gestures reach render
```

Aggregated funnel (n=5 seeds):

- Reach the candidate pool but never render: `dance_bourree_upbeat`
  (3/5), `triadic_leap_fill` (3/5), `triadic_wide_4` (2/5) -- their
  pairs are rejected by the line-span cap (>13) / D013 walk in
  `generate()`'s retry funnel, which then returns a plain enumerated
  subject.
- Die before the pool: `max_leap` kills ~10 (chromatic_descent_6,
  chromatic_lamento_4, compound_repeated_run, rhythmic_hammer,
  rhythmic_repeated_accel, triadic_ascending_3, ...);
  `characteristic_leap` kills the stepwise ones (scalar_run_6,
  scalar_run_dotted_start, triadic_ascending_4); `no_repeat` kills the
  held/repeated ones (compound_dotted_run, compound_held_run,
  rhythmic_dotted_4); `tonic_cap` kills chromatic_neighbour,
  rhythmic_syncopated, rhythmic_lombard.
- Never instantiated (wrong metre for these 4/4 briefs):
  dance_gigue_leaps (6/8, 3/8), dance_minuet_step (3/4),
  scalar_run_3_34 (3/4).

The curated gesture vocabulary is therefore effectively dead at the
committed config: it contributes nothing to rendered output.

## Cause

Two distinct mis-scopings plus a hard texture reject:

1. The interest gates (`no_repeat`, `tonic_cap`,
   `characteristic_leap`) are quality heuristics for the
   machine-enumerated pool. A curated gesture repeats notes or runs
   stepwise on PURPOSE; the heuristic reads intent as defect. The
   `gesture_gate_waivers` escape hatch is the wrong granularity
   (global per-gate, not per-affect) and the wrong mechanism (suppress
   a check rather than declare compatibility).
2. The affect's `max_leap_semitones` does double duty -- gesture-head
   admissibility AND the generated-continuation budget -- so a bold
   gesture an affect would happily admit is vetoed by the cap meant to
   keep the continuation tame.
3. The line-span cap is a HARD post-hoc reject (L003: a codebase that
   says "soft hints only" should not hard-reject on a range-like
   property), so a sanctioned wide gesture is dropped rather than the
   solver fighting to keep it coupled (D010: prevent, do not
   detect-and-retry).

## Fix (design)

Full design in docs/Tier3_Design/affect_gesture_admission.md. Summary:

1. Affects own an allow-list -- the admission policy (listed -> in,
   unlisted -> never instantiated). Delete `gesture_gate_waivers`.
2. Interest gates run on enumerated candidates only, never on curated
   gestures.
3. Split the affect leap model: the allow-list licenses head leaps;
   `max_leap_semitones` governs only the continuation.
4. Move the line-span constraint into the continuation/CS solve as a
   relaxable cost (R014 slot); demote/remove the hard reject.

D013 parallels and CS infeasibility stay hard (correctness, not
calibration); an allowed gesture that keeps hitting them is a
coupling/anchoring bug to fix at source (D008).

The per-affect allow-lists are a musical-taste artifact and gate on
the operator's subjects-tab audition.
