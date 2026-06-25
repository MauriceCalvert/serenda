---
id: 38
slug: final-cadence-soprano-bass-span-breaches-spacing-ceiling
severity: low
scope: planner/cadence_planner
rules: [D002, L003]
blocked_by: []
disposition: implemented
---

# The final cadence's soprano-vs-bass span breaches the spacing ceiling at the climactic close

## Repro

```
# brief: genre=full, home_key=C, seed=3331, tension_curve=arch, tempo=120
# override: data/rules/sg_tunables.yaml::subject_max_span_diatonic=10
# artefacts: output/lab/run-0025/ (and the #0035 re-compose)
```

- `result.json` / trace: `29.3: [warning] spacing -- voices (0, 1): voices
  0/1 are 31 semitones apart (ceiling 30)`.
- `.note`, bar 29 beat 3 (offset 28.5): v0 D5 (74), v1 G2 (43) -- both are
  the **final cadence's own notes** (the cadence occupies bars 29-30).
- The cadential soprano climbs B4 -> C5 -> D5 while the bass descends to a
  low dominant pedal G2; the gap widens to 31, one semitone over the
  30-semitone ceiling.
- Persists unchanged across the #0035 fix (which moved the peroration and
  freed the dominant-prep bar): #0035 does not touch the cadence's own
  voicing, confirming the breach is intra-cadence, not an entry tail.

## Cause

`cadence_planner._octaves_for` couples the soprano a tenth-plus
(`bass_first + 16`) above the bass's *first* note. That coupling is a
single-note target: it does not bound the *running* span across the
cadence. When the cadential soprano line rises to its apex (D5) at the
same time the bass sits on a low dominant pedal (G2 -- the arc's end
register pulls the bass down and the V pedal holds it there), the gap
exceeds the ceiling mid-cadence even though the first-note coupling was
satisfied. The octaves are deterministic and assigned per-note by
`assign_octaves` to follow each voice's line within its register; nothing
re-gathers the two lines toward each other across the close.

This corrects the hypothesis in [[0035-terminal-pac-no-dominant-prep-when-close-stretto-packed]],
which attributed the same 31-semitone breach to "the stretto octave
assignment carried unchanged into the cadence." The cadence does not
inherit any entry's octaves; it computes its own.

Fix direction (pending audit of docs/Tier4_Specs/cadence_renderer.md and
cadence_planner.md, per CLAUDE.md "Designing"; do not move any default
before an audition): bound the *running* soprano-bass span across the
final cadence, not only at the first note -- e.g. lift the bass pedal an
octave when the soprano apex would otherwise breach, or lower the soprano
apex octave where its line tolerates it (L003: register is a soft hint;
L025: the octave must stay explicit and deterministic, so the choice is a
declared per-note assignment, never a proximity guess). State which
mechanism after the audit and audition the final sonority's voicing
before changing the default.

## Sibling (not in scope here)

The same D002 "preparation is a reserved obligation, not discretionary
fill" pattern also surfaces before **intermediate** full cadences: seed
42 (genre=full) skips the dominant prep before a DC at bar 26 because a
development entry crowds it (`harmonic_planner._apply_dominant_prep`:
"no episode bar before DC at bar 26 -- dominant prep skipped"). That is a
different code path -- development entry placement in
`entry_planner.plan_entries`, not the peroration -- and a different
cadence than the terminal PAC #0035 fixed. Tracked here so the queue
records it; a separate finding should carry the repro when it is worked.

Related: [[0035-terminal-pac-no-dominant-prep-when-close-stretto-packed]]
(the terminal-PAC prep skip; this is its split-off secondary symptom),
[[0018-register-apex-breaches-tessitura]] (register-bound breaches).

## Resolution

Mechanism chosen (per the finding's "state which mechanism after the
audit"): **lift the dominant pedal an octave** -- the option the finding
itself flagged as preferred, because it keeps the cadential soprano's
melodic climax intact (lowering the soprano apex would shatter the line).

`cadence_planner._octaves_for` is restructured to bound the RUNNING span
at source rather than only the first note:

1. The soprano is assigned FIRST, free at its arc register (it is the
   arc-driven outlier that must climb to the cadential apex).
2. The bass is assigned next. Only when its arc register would let it
   descend more than `PIECE_MAX_SPACING_SEMITONES` below the soprano apex
   (the breach condition) is it re-seated in a window floored at
   `sop_max - ceiling` and capped below the soprano's lowest note
   (no crossing, L004), wide enough to hold the bass line. When the
   instrument range genuinely cannot close the gap, the arc register is
   kept (best effort) and the checker reports the residue -- no crossing,
   no assert. Register stays a soft hint (L003); octaves stay explicit
   and deterministic (L025), so no post-realization adjustment (X001).

The lift fires only on cadences that would breach: on the #0035 re-compose
(seed 3331, full, span override 10) the bar-29 dominant pedal rose G2->G3,
the soprano apex D5 over G3 is 19 semitones, and the `spacing` warning at
bar 29 is gone (9 -> 8 warnings; no new fault, hard-fault count unchanged
at 1.0 -- the bar-13 #0023 parallel is out of scope). The two interior
cadences (bars 14, 20) do not breach and are not lifted. The diagnosis in
this finding is confirmed: the gap was intra-cadence and the soprano
climbs while the bass descends -- not stretto octaves carried in.

Falsifiable test
(`formal_planner_test.check_final_cadence_voices_stay_within_spacing_ceiling`):
the cadenza_trillata close on a 30-bar arch is asserted within the ceiling
and free of crossing; with the lift disabled the span is 31 and the assert
fails. Full suite green (484 passed).

Operator audition outstanding (the lifted pedal changes the close's
voicing): the breach correction is deterministic and law-clean, but the
register choice is yours to confirm by ear, per the no-defaults-without-
audition rule.
