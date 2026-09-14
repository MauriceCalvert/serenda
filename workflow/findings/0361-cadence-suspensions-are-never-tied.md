---
id: 361
slug: cadence-suspensions-are-never-tied
severity: medium
disposition: open
scope: cadence.cadence_voice_geometry
rules: [R015]
blocked_by: []
---

## Problem

The cadence renderer is the ONLY suspension producer in the system that never calls
`tie_suspensions`. Every cadence suspension -- the existing 4-3 and 7-6 as much as the new
9-8 -- is therefore RE-STRUCK on the beat rather than held over it, so the checker credits
it through the APPOGGIATURA branch of `_dissonance_justified` (attacked, resolves down by
step) and never through the suspension branch (sustained in). The spec says "suspension";
the surface carries an accented appoggiatura.

`theory/harmony_realise.tie_suspensions` exists precisely for this and merges the
re-articulated equal-pitch strong-beat pair into one sustained note. It is routed by three
renderers -- `entry/entry_renderer.py:89`, `episode/render_finalise.py:187`,
`exordium/exordium_span_assembly.py:57` -- and by `harmony_realise.py:106`. The cadence path
(`cadence/cadence_render_pipeline.py` -> `cadence_voice_geometry._insert_suspension`) is
absent from that list: `_insert_suspension` splits one note into (preparation, resolution)
halves and nothing downstream rejoins the preparation to the identical pitch preceding it.

Surfaced by Bob (isolated perceptual read, 2026-09-14) on `bourree_C_2010`, with no knowledge
of the change or the goal:

> "the A is *struck again* at the very moment the bass moves under it. A re-articulated
> dissonance does not lean; it collides." ... "Prepared in pitch, not in articulation --
> which is the half that the ear actually registers."

## Repro

From an external worktree:

```
.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --consort harpsichord --seed 2010 --out output\tie
```

`output\tie\bourree_C_2010.trace` shows `[final s5 final_ninth tells=suspension-4-3 susp=9-8]`.
In `output\tie\bourree_C_2010.note` the cadence reads:

```
16,    69, 0.5,  0, 17, 1.00, A4      <- preparation, consonant 3rd over F2
16,    41, 0.5,  1, 17, 1.00, F2
16.5,  69, 0.25, 0, 17, 3.00, A4      <- SAME PITCH, RE-STRUCK, as the bass moves to V
16.5,  43, 0.5,  1, 17, 3.00, G2
16.75, 67, 0.25, 0, 17, 4.00, G4      <- resolves down by step
```

The two A4s are contiguous and equal-pitched: exactly the pair `tie_suspensions` merges
everywhere else in the system.

## Why it is its own session

The fix changes EVERY existing cadence suspension, not only the 9-8 -- so it moves
currently error-clean, ear-gated output across the four periodic dances and `prelude_arch`,
and it must be ear-gated before it lands (the harpsichord has no sustain, which is the
standing argument FOR re-striking; `realizer/spun_suspension.py` makes that argument in its
own docstring). Deciding it needs an A/B the operator listens to, not a code judgement.

Note the two readings genuinely conflict and the conflict is the work: `spun_suspension`
documents the re-struck preparation as "the idiomatic realisation" on a plucked keyboard,
while `tie_suspensions` documents tying as the single source of truth "so the gate verdict
and the rendered surface agree". Both cannot be right for the same figure.
