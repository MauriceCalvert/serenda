---
id: 0191
slug: t6-form-type-deep-scans-deferred
severity: low
disposition: implemented
scope: src/corpus/tools/canonical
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

## Resolution (2026-07-31)

All three scans ship. Paths above are stale — `piececlass.py` is now
`src/corpus/tools/canonical/interpret_class.py` (pure) + `interpret_classes.py` (the feature read),
`tPieceClass` is `tMovementClass`, and `tPieceMetric` is `tMovementMetric`.

**Two new scans, one reused role.** `interpret_form_scan.py` (pure) holds scans 1 and 2. Scan 3 is
NOT a scan: head-recurrence in the home key is the `ritornello` role finding #0190 now writes into
`tTheme`, so T6 counts those rows instead of scanning again (A007). That is why the two findings
were done together.

1. **bass-ostinato** — the lowest stream compared BAR BY BAR, so a period stated in bars needs no
   bar length and nothing inherits the error of a partial opening bar. Period 3..8, at least 3
   laps, at most one differing note per lap. `tSequenceCand` genuinely cannot serve, as the
   finding says: `decorate_figures.sequence_candidates` requires `transposition <> 0`.
2. **onset-bipartite** — a medial bass ARREST within 10% of the halfway point WITH a head
   restatement across it. The arrest is read here at 2.5x the median duration, half T4's 5.0,
   exactly as the finding directs ("read it here, don't re-enable it in T4") — T4's gate stays
   calibrated for D017. Both halves are required: an arrest alone is any long note, a restatement
   alone is any sequence.
3. **head-recurrence** — `tTheme.role = 'ritornello'` counted, `MIN_RETURNS = 3`.

**Where they are read.** After EVERY occasion branch, before the `through_composed` fallback, each
at 0.55 — above the fallback so a fired scan wins, below `_VERIFY_TAIL` (0.6) so every one still
gets a human read. The occasion prior is untouched, which is the point: a titled gigue whose bass
happens to repeat is still binary. Two scans also CORROBORATE a stated occasion by raising
confidence only (`ciacona` + ostinato 0.8 -> 0.9; `concerto` + 3 returns 0.55 -> 0.75).

**Two real defects the reject fixtures caught**, both in `bass_ostinato`, neither visible from the
positive case:

- Searching only the 3..8 window reported a **held pedal as a three-bar ground** and a two-bar
  vamp as a four-bar one, because a pattern of period 2 also agrees at 4, 6 and 8. Fixed by
  searching from period 1 and taking the SMALLEST agreeing period, then measuring THAT against the
  window.
- A flat one-note drift budget made **every** line agree at period 1 (one note per bar, one note
  differing = 100% different), so with the fix above every genuine ground would have been refused
  as a pedal. The budget is now capped below the lap's own length.

**Tests.** `tests/corpus/interpret_form_scan_test.py` — 13 checks, 9 rejects (pedal, two-bar vamp,
through-composed bass, two laps, two-note drift, metre-less movement, arrest-without-entry,
entry-without-arrest, doubted length, no bass). `interpret_class_test.py` gains 5 checks covering
the tail branches, the sub-threshold reject and occasion precedence.

**Honest limits, stated rather than parked (D014):**

- Both scans return False where they cannot be measured — no bars, no median. A False therefore
  means *absent OR unmeasurable*, and at 0.55 in a tail branch that conflation is priced in.
  Nothing upstream may depend on it, and the module docstring says so.
- The ground scan is still expected to fire on almost nothing, for the reason this finding gives:
  ground form is a property of the cycle. It ships for its rejects.
- **Not measured against the built corpus.** These are authored heuristics with fixture-level
  proof; how far they actually move the ambiguous 71% is a question for a rebuild + a count, not
  for this commit. The scans are inert until phase 9 is re-run.
