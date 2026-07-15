---
id: 0164
slug: fortspinnung-head-kopfmotiv-cap-rejects
severity: low
disposition: open
scope: composition_model.fortspinnung, figuration.melody_core
rules: [L021]
blocked_by: []
---

# The fortspinnung HEAD's kopfmotiv reach cap rejects ~10% of legal minor seeds

The fortspinnung Form's HEAD span is a `spun_gesture` statement of the subject's KOPFMOTIV
(`cell_from_subject_pair`). That renderer's seat RESERVES the cell's reach both ways and
throws on overflow, so the adapter pre-rejects a kopfmotiv whose diatonic reach exceeds
`_KOPFMOTIV_REACH_CAP` (5) with a fix-naming assert. The subject generator does not bound
kopfmotiv reach, so on some seeds the whole Form fails to compose.

Distinct from the WHEEL: the `spun_thread` renderer bounds compass by the ladder clamp, so its
`spin_model` cap is a generous sanity bound (12) that never bites on real subjects. Only the
HEAD (spun_gesture) is tight.

## Repro

- `compose(brief_dict={'genre':'fortspinnung_form','seed':1003,'home_key':'Em'}, total_bars=32)`
  → `AssertionError: kopfmotiv reach 6 diatonic steps exceeds the spun-seat budget 5`.
- A sweep of 60 minor-key seeds (Am/Dm/Em/Gm/Cm/Bm, seeds 1000-1009): **54 compose clean,
  6 reject on this cap (10%), 0 faulted, 0 other crashes.** So the surface is fault-clean;
  the only failure mode is this HEAD-cap reject.

## Fix direction (not built)

Not the WHEEL surface's concern (this predates the threaded-spin rework: the HEAD was always
`spun_gesture`). Options, in order of preference:

1. Bound the kopfmotiv reach at the SUBJECT source for this genre -- add an interval-vocabulary
   / kopfmotiv-zone constraint to `FortspinnungModel.resolve_knobs` (or `fortspinnung_form.yaml`)
   so `generate()` never emits a kopfmotiv wider than the spun-seat budget. "Fix feasibility at
   source" -- but must not so narrow the subject that the fort zone loses its spin.
2. Render the HEAD with `spun_thread` too (it tolerates any reach via the ladder clamp),
   forfeiting the design's "statement gesture for the Vordersatz" distinction.
3. Retry the seed draw a bounded number of times when the kopfmotiv over-reaches (a planner-
   level re-draw, still deterministic per the retry index).

Ear-gate acceptance uses one operator-chosen seed, so this is not a blocker for the audition;
it is a robustness debt for the Form's general use.
