---
id: 0164
slug: fortspinnung-head-kopfmotiv-cap-rejects
severity: low
disposition: implemented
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

## Resolution (2026-07-19) -- option 3, the localized deterministic re-draw

The operator chose to ship the localized re-draw (superseding the overnight skip above). Fixed
feasibility at the DRAW, not by narrowing the subject grammar and not by touching the shared
generator's selection core:

- `figuration.melody_core.head_from_subject.kopfmotiv_seats(pair) -> bool` -- a NON-throwing
  seatability pre-check (reach <= `_KOPFMOTIV_REACH_CAP`), sharing the interval extraction with
  `cell_from_subject_pair` via a new `_kopfmotiv_intervals` helper (A007).
- `composition_model.fortspinnung_subject_draw.draw_seatable_subject(...)` -- a bounded (L011),
  deterministic (A005, seed offset, no RNG) re-draw: the natural draw if its kopfmotiv seats,
  else the next seed-offset draw that does; asserts with a fix-naming message if none seats in
  the budget (never a silent fallback, L021). `FortspinnungModel.generate_pair` now calls it.

Key property: the offset reshapes ONLY the drawn subject (the caller keeps `brief.seed` for the
rest of the pipeline), and the FIRST draw wins for every already-seating seed -- so a seating seed
is byte-identical to the pre-fix first-draw-wins selection, and only an over-reaching seed
re-selects. No change to the shared subject generator; no change to fugue/invention/other genres.

### Falsifiable checks (all green)
- `tests/head_from_subject_test.py::check_kopfmotiv_seats_accepts_in_budget_rejects_over_reach`
  -- reach 5 seats, reach 6 does not (the exact pair `cell_from_subject_pair` throws on).
- `tests/fortspinnung_subject_draw_test.py` -- re-draws an over-reaching seed to a seating one;
  draws a seating seed EXACTLY once at its own seed (byte-identity guard); asserts on exhaustion.
- Compose confirmation: `fortspinnung_form Em/1003` FAILED on master (`kopfmotiv reach 6 diatonic
  steps exceeds the spun-seat budget`) and now composes 0-error (32 bars, 508 notes); the `.trace`
  logs the re-draw. A minor-seed spot-sweep (Em/Am/Dm 1000-1004) composes 0-error with 0 re-draws
  on the already-seating seeds (byte-identity preserved). The re-draw budget (12) sits above the
  observed worst case (an Em seed needed 5 re-draws).
