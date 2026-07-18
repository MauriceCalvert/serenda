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

## Skipped 2026-07-19 (overnight run) -- a shared-generator change + a design choice, low value

Skipped: low-severity robustness debt (the finding itself: "not a blocker for the audition") whose
clean fix is a nontrivial change to the MANDATORY shared subject generator plus a design choice the
operator should own -- not worth the blast-radius risk unattended.

Scoped both options concretely:
- **Option 1 (canonical, "fix at source" per the cap's own message):** thread a fortspinnung
  kopfmotiv-reach cap (the figuration `head_from_subject._KOPFMOTIV_REACH_CAP` = 5, passed via a brief
  knob from `FortspinnungModel.resolve_knobs`/`fortspinnung_form.yaml`) into `subject_generator.
  generate`'s statement-clean filter, so the deterministic retry sequence returns the lowest-index pair
  that is BOTH statement-clean AND reach<=5. The EFFECT is localized (the 54 already-composing minor
  seeds keep their winner -- it already passes reach<=5, else it too would crash; only the 6 rejecting
  seeds re-select a fitting pair), so it is falsifiable (6 compose, 54 byte-identical) and Bob can clear
  the re-selected subjects. BUT the CODE sits in the shared generator's multi-pass core (`_select_pair`
  / `_run_attempts`, which already juggles the #0098 consort re-span and the stretto-rank path), so a
  bug there silently mis-selects subjects across every genre. That blast radius on the mandatory
  component is not something to take on unattended.
- **Option 3 (localized re-draw):** re-draw in `FortspinnungModel.generate_pair` with a deterministic
  seed offset until the kopfmotiv fits (bounded, L011, throw if none). Localized and low-risk, but it
  is a consumer second-guessing the generator's seed->subject mapping (a wart), and "which design"
  (source-filter vs re-draw) is itself a small design decision the operator should make.

Either way the re-selected subjects are a musical-surface change on the 6 seeds that wants the
operator's ear, and the value is a robustness debt, not a blocking fault. Left open for an
operator-chosen design + audit.
