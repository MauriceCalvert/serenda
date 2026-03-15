# Budget Closure Walkthrough

This document closes the arithmetic on paper at every layer — plan →
generator → renderer — for a representative metre and phrase structure.
If the arithmetic does not close, the layer boundaries are wrong.

---

## Setup

Metre 4/4. Durations are in whole notes throughout: `bar_length = Fraction(1)`.
Subject: 8 quarter notes, each `Fraction(1, 4)`, `sum(subject_durations) =
Fraction(2)`, `entry_bars = ceil(2 / 1) = 2`. CS: 4 quarter notes,
`sum(cs_durations) = Fraction(1)`. Genre: invention, 22 bars.

---

## Layer 1 — Plan (`_validate_coverage`)

`_validate_coverage` works in bar units, not beat units. For an entry at
bar 1 with `entry_bars = 2`, it records coverage of bars 1 and 2. For an
episode at `start_bar = 5` with `bars = 4`, it records coverage of bars 5–8.
This layer is internally consistent: it never converts to beat fractions,
so no rounding error can arise here. **No finding.**

---

## Layer 2 — Generators (`entry_planner`, `episode_planner`)

These produce Spec objects, not Notes. No beat arithmetic is performed here.
**No finding.**

---

## Layer 3 — Entry renderer (`render_entry`)

### F1 — `end_offset` formula wrong (HARD — spec bug) — FIXED

Step 9 used `end_offset = spec.bar * bar_length`. Correct formula:
`(spec.bar - 1 + spec.entry_bars) * bar_length`.

For `spec.bar = 1`, `entry_bars = 2`:
- Wrong formula: `end_offset = 1 * 1 = Fraction(1)`.
- Correct formula: `(0 + 2) * 1 = Fraction(2)`.

The wrong formula gives `end_offset = Fraction(1)`. Notes at onsets
`Fraction(1)`, `Fraction(5, 4)`, `Fraction(3, 2)`, `Fraction(7, 4)`
(the subject's second bar) are all >= `Fraction(1)` and are dropped by
R016. Only the first bar of the subject survives.

Fixed in `entry_renderer.md` step 9 (2026-03-11).

### F2 — Diminution and fragmentation trailing silence (dissolved)

With the corrected `end_offset = Fraction(2)` (2 bars), diminution produces
8 eighth notes summing to `Fraction(1)`; fragmentation retains 4 notes also
summing to `Fraction(1)`. Both leave `Fraction(1)` of silence at the end of
the 2-bar window.

This is correct behaviour. Rests are implicit in the Note model: a gap
between a note's end and the section boundary is silence, encoded by the
absence of a note at that offset. Trailing silence after a diminished or
fragmented subject is musically valid and requires no padding. Not a finding.

### F3 — `validate_pair` non-strict inequality (dissolved)

`validate_pair` asserts `sum(cs_durations) <= entry_window` (non-strict). A
CS spanning `Fraction(1)` in a `Fraction(2)` entry window leaves trailing
silence. This is correct: the CS finishes and the voice rests. The non-strict
inequality is right as written. Not a finding.

### F4 — Budget assertion absent from `render_entry` (dissolved)

This was predicated on a budget-equality invariant. No such invariant exists
in the model. Not a finding.

---

## Layer 3 — Episode renderer (`render_episode`)

The episode `end_offset = (spec.start_bar - 1 + spec.bars) * bar_length`
is correctly stated in the spec. **No finding for end_offset.**

### F5 — `fill_weak_beats` trailing silence (dissolved)

Fragment [degree 1 at offset 0, degree 3 at offset `Fraction(1, 2)`] in 4/4.
`fill_weak_beats` places a passing tone at offset `Fraction(1, 4)`. Offset
`Fraction(3, 4)` has no following strong note within the bar and is left
silent. This is correct: the voice rests for the final weak beat. Not a
finding.

### F6 — 1-bar episode imitating voice produces 0 notes (dissolved)

`episode_planner` sets `imitation_offset = bar_length` for 1-bar gaps so
the imitating voice never enters and produces no notes. A voice that is
entirely at rest in a section produces no Notes. This is correct behaviour.
Not a finding.

### F7 — Budget assertion absent from `render_episode` (dissolved)

Same reasoning as F4. Not a finding.

---

## Layer 3 — Cadence renderer

Template durations in `templates.yaml` are in whole notes. For a 1-bar
HC in 4/4: soprano degrees [2, 1] at durations [`Fraction(1, 2)`,
`Fraction(1, 2)`] → `sum = Fraction(1) = bar_length`. Arithmetic closes.
**No finding.**

---

## Summary

| # | Layer | Status | Description |
|---|-------|--------|-------------|
| F1 | entry_renderer | FIXED | `end_offset = spec.bar * bar_length`; corrected to `(spec.bar - 1 + spec.entry_bars) * bar_length` |
| F2 | entry_renderer | dissolved | Trailing silence after diminution/fragmentation is correct; rests are implicit |
| F3 | entry_renderer | dissolved | `validate_pair` non-strict inequality is correct |
| F4 | entry_renderer | dissolved | No budget-equality invariant exists |
| F5 | episode_renderer | dissolved | Trailing silence in `fill_weak_beats` is correct |
| F6 | episode_renderer | dissolved | Zero-note imitating voice is a rest-only section; correct |
| F7 | episode_renderer | dissolved | No budget-equality invariant exists |

**Net status: closed (2026-03-11).** One genuine spec bug (F1) fixed.
Findings F2–F7 dissolved once the implicit-rest model was properly
understood: a gap between note end and section boundary is silence by
design, not a budget shortfall. A draft law requiring sum-of-durations
equality was identified and rejected before reaching the codebase, as it
asserted a non-invariant in a model where rests are encoded implicitly by
note onsets and durations.
