---
id: 27
slug: affect-owned-gesture-admission
severity: medium
disposition: superseded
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

## Resolution

Implemented 2026-06-15 (branch `claude/nostalgic-banzai-8fe68c`). All
four moves of docs/Tier3_Design/affect_gesture_admission.md landed.

**Move 1 -- affects own an allow-list.** Each affect YAML gained
`allowed_gestures: [...]` (data/rhetoric/affects/*.yaml). brief_resolver
validates every name against head_gestures.yaml (falsifiable:
`check_resolve_rejects_unknown_allowed_gesture` and
`_rejects_non_list_allowed_gestures` in brief_resolver_test.py reject a
typo and a non-list). Plumbed to `ResolvedBrief.allowed_gestures`
(frozenset, L022). The per-affect lists are PROVISIONAL (character vs
affect) and clearly marked in each YAML as awaiting the operator's
subjects-tab audition.

**Move 2 -- interest gates scoped to the enumerator.**
`_passes_interest_filters` (no_repeat/tonic_cap/characteristic_leap) now
runs on enumerated candidates only; the gesture path's admission is
`seed.name in brief.allowed_gestures`. `gesture_gate_waivers` and its
plumbing are deleted (sg_constants `GESTURE_GATE_WAIVERS`/
`GESTURE_INTEREST_GATES`/`GATE_*` and the `tunable_str_set` accessor,
the sg_tunables key, the `gate_waivers` param of search_kopfmotiv,
generate.py's import). The e/f/g legality checks stay hard for gestures.

**Move 3 -- leap-model split.** An allow-listed gesture's head leaps are
licensed by the allow-list (the gesture path no longer calls
`_passes_legality_filters`, so the affect `max_leap_semitones` does not
gate the head); `max_leap_semitones` continues to govern the generated
continuation / CS via `max_leap_diatonic`.

Moves 1-3 are gesture-path only: verified BYTE-IDENTICAL to master at
gesture_pool_bias 0 on all five batch seeds (.note + .mid sha1 unchanged,
C 42/7/13 and Am 99/2026); the enumerated loop is untouched.

**Move 4 -- line span: hard reject -> relaxable cost.** The line span is
now a soft cost in the continuation AND CS solve (solver.py:
`line_span_excess_penalty` beyond `line_span_soft_target`, sg_tunables
25 / 13 PROVISIONAL), so the solve prefers a coupled line and only a
sanctioned gesture that cannot be kept narrow widens the hand. The hard
post-hoc reject in `generate()._attempt_pair` is demoted from 13 to the
safety ceiling `line_span_safety_ceiling` 16 (L003 wart retired; D010
prevention). Move 4 changes the solve for ALL pairs (re-audition); it is
NOT under the byte-identity gate.

**Funnel evidence (full sweep, workflow/gesture_sweep.md).** Before:
ZERO gestures reach render (every probe `selected: null`). After:

- bias 0 -- no gestures instantiated (byte-identical reference).
- bias 0.5 (committed) -- Freude admits {scalar_run_4, scalar_run_6,
  triadic_ascending_3, triadic_leap_fill, dance_bourree_upbeat} and Klage
  {chromatic_neighbour, compound_held_run}; all LEAD the pool. Klage Am 99
  SELECTS `chromatic_neighbour` and renders. The Freude gestures lead but
  their pairs hit the D013 statement walk (hard by design) and generate()
  falls back to an enumerated subject -- the D008 coupling case, now
  finding #0028.
- bias 1.0 -- the mechanism delivers end-to-end: `triadic_leap_fill` is
  selected for all 3 Freude seeds and renders FAULTLESS on 2 of them;
  `chromatic_neighbour` selected on both Klage seeds, faultless on 1.
  (rhythmic_hammer, allow-listed for Freude, dies at chord_membership_e
  -- the expected do-not-fix death bridging to the suspension machinery.)

So the four moves do let curated gestures reach clean rendered output; at
the committed bias 0.5 the promotion strength plus the dance_bourree_upbeat
D013 coupling (#0028) keep Freude on enumerated subjects -- both
operator-audition / source-fix items, not mechanism defects.

Full suite: 454 passed, 1 xfailed. Tests updated for the new contract:
`sg_gestures_test` (membership admission + interest-gate bypass),
`brief_resolver_test` (3 allow-list tests), `cs_prefix_hold_test` /
`exordium_unusual_shapes_test` docstrings (doc drift), `sg_generate_test`
cs1_transform set (a pre-existing too-narrow assertion the Move-4
re-audition surfaced).

OPEN for the operator (raised in completed.md): (1) the PROVISIONAL
per-affect allow-list contents (subjects-tab audition); (2) where the
line-span cost lives (continuation / CS / both -- currently both) and its
weight/target (currently 25 / 13).

## Superseded (2026-06-21)

The `allowed_gestures` hard allow-list (Move 1/2/3) is **removed**, per
`docs/Tier3_Design/composer_gesture_steering.md` §2.1. The allow-list was a
hand-maintained taste artifact that barely rendered anything in practice
(open item 1 above was never closed by audition), gated on a soft property
(L003 tension), and collided with any swapped mined pool (a mined gesture
name trips the resolve-time assert). Admission is now **unconditional**:
every pool gesture is admitted, constrained only by the hard e/f/g legality
(retained) and the D013/R015 statement walk (#0028, unchanged); character is
steered SOFTLY by `gesture_pool_bias` plus a computed affect/mode congruence
term (§2.3). Move 4 (line span hard-reject -> relaxable cost) is independent
and stays. Removed: the `allowed_gestures` field
(`common/domain.py`), its parse/validate (`brief_resolver.py`), the
kopfmotiv gate, and the nine affect-YAML blocks. The #0028 visibility WARN
(gesture-born pair hits D013 -> visible enumerated fallback) stays and is now
more load-bearing, since more gestures reach the statement walk.
