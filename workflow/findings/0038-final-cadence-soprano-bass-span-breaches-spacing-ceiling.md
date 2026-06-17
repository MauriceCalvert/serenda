---
id: 38
slug: final-cadence-soprano-bass-span-breaches-spacing-ceiling
severity: low
scope: planner/cadence_planner
rules: [D002, L003]
blocked_by: []
disposition: open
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
