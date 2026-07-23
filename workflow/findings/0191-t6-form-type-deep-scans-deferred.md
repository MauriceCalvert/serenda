---
id: 0191
slug: t6-form-type-deep-scans-deferred
severity: low
disposition: open
scope: analysis/interpret
rules: [E007]
blocked_by: []
---

# T6 form_type is occasion-prior; the three structural scans that reach the ambiguous 71% are deferred

## Context

Spec T6 (`tPieceClass.form_type` in `docs/Tier3_Design/bach_clean_decoration_interpretive.md`)
wants fugue / binary / ritornello / ground / through_composed. A T6 corpus study proved
**every precomputed structural signal is too weak to stand alone**:

- the T5 subject/answer detector is promiscuous -- `entries_all` fires for 66% of the
  corpus, `has_answer` for 735/882; a structural fugue test scores precision ~0.24;
- `home_return` (mode-insensitive) fires on ~75% of all tonal pieces -- necessary, nowhere
  near sufficient for binary;
- binary's defining **medial cadence was suppressed in T4** (no-interior-cadences ruling),
  so `tCadence` cannot find the bipartite seam (gigue 0%, sarabande 44%);
- `tSequenceCand` holds only transposed sequences (period <=3.5 wholes, no
  `transposition=0`), so it **cannot** detect a 4-8-bar bass ostinato (ground);
- `tNote.bar` / `tPieceMetric.span_bars` are unreliable (#0155) -- all length math must use
  `rawOffset`.

So the shipped `classify_form` (`analysis/interpret/piececlass.py`) is **occasion-prior +
light corroboration**: occasion (an authored clean-time bundle) leads, structure adjusts
confidence, and the ambiguous 71% (prelude/suite/concerto/tempo-named/partite/variation)
fall to `through_composed` or a low-confidence structural guess -> the verify tail.

## Fix (reach the ambiguous 71%)

Add three offset-based scans (none exist in Tier-1..T5), each with an E007 reject fixture:

1. **bass-ostinato** (ground): autocorrelate the lowest voice for a period P in [3,8] bars
   recurring >=3x with <=1 differing note/period. (`tSequenceCand` cannot serve.)
2. **onset-bipartite** (binary): a real medial cadence + a near-repeat of the opening L/2
   offset window. Needs the interior cadence that T4 suppressed -- read it here, don't
   re-enable it in T4.
3. **head-recurrence** (ritornello): the `tTheme.role='head'` span recurring in the HOME
   key >=3x at episode-separated offsets (relates to finding 0190's ritornello role).

Note: the corpus has **no true ground movement** (Goldberg is tagged `variation`, split into
30 internally-binary movements); ground form is a property of the cycle, so its scan ships
mainly for its reject fixture.
