---
id: 9
slug: entry-treatments-restricted-v1
severity: medium
disposition: implemented
scope: planner
rules: [D013, R015, L025]
blocked_by: []
---

# Entry treatments restricted to statement in v1; realisation-aware gates needed for inversion/stretto

## Repro

With inversion/stretto entries enabled (set
`entry_planner.V1_ENTRY_TREATMENTS` to the full vocabulary and run the
v1 brief), the piece checker reports parallel octaves and strong-beat
fourths inside those entries:

- **Inversion:** the generator validates inversion consonance at
  degree-class level, but explicit octave realisation flips classes
  (a validated fifth sounds as a fourth two octaves displaced), and
  cs1 — built contrary to the subject — moves largely PARALLEL to the
  inverted subject, producing parallel perfects at common offsets.
- **Stretto:** the generator's stretto gate is parallel-only
  (count_clean_stretto_offsets); consonance of the overlap is never
  checked, so stretto entries land unprepared strong-beat dissonance
  (R015).

## Current state

`entry_planner.V1_ENTRY_TREATMENTS = {"statement"}` filters the
treatment table; the variety burden rests on episodes (skeleton
fragmentation/inversion/sequencing), which is musically conventional
for a two-voice invention. The table itself is unchanged and logged
when it would have chosen otherwise.

## Resolution path

Re-enable per treatment once a realisation-aware gate exists: render
the candidate entry (the machinery exists — _build_entry already
renders candidates) and require zero checker faults across the anchor
search; for stretto, additionally gate the generator pair on overlap
consonance at the chosen offset. Fugue a 2 (v1.1) needs the stretto
path, so this blocks v1.1's exposition work.

## Resolution

Implemented 2026-06-10 (v1.1 tension pass, item 2): the restriction
constant is gone; `treatment_for` proposes from the full table and
`_build_entry` admits the proposal only if some anchor candidate
renders fault-free, falling back to statement otherwise (logged). In
the v1.1 batch the gate admits stretto entries at bars 22/27 in 4-5
of 5 pieces and inversion entries at 13/17 in 3 of 5, with statement
fallbacks where realisation failed — visible per piece in the .trace
L2d lines.
