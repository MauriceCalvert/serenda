---
id: 0011
slug: inversion-forward-line-hard-register
severity: medium
disposition: implemented
scope: planner/entry_planner.py
rules: [L003, L025, D010]
blocked_by: []
---

# Inversion mirror line crashes on a register missing its pitch class

## Repro

`python tools/compose_cli.py briefs/v1_2_klage_am.yaml --seed 99 --out
output/_m3_smoke` (after the #0010 fix):

```
ValueError: No octave places degree 1 in register (76, 84) for key 'Dm'
```

from `_inversion_octaves -> assign_octaves` while the realisation
gate evaluates an inversion candidate for the Dm development entry.

## Cause

`_inversion_octaves` computed its FORWARD reference line (the line
the mirror reflects) with `assign_octaves`, which treats the arc
register as a hard constraint for the first note and raises when no
octave of the opening degree lands inside it. A register narrower
than an octave can exclude an entire pitch class — (76, 84) contains
no D — so minor-key journeys (first exercised by the v1.2 Klage
brief) crash in the gate. L003: registers are soft hints. Beyond the
crash, the greedy `assign_octaves` line re-invents the contour — the
distortion `pl_anchored_octaves`' docstring names as the source of
manufactured parallels — and the mirror targets inherited it.

## Resolution

The forward reference line now comes from `pl_anchored_octaves`
(the pair's explicit pitch levels, register as a soft hint, never
raises); the mirror reflects the pair's true contour. Regression
test:
`tests/entry_renderer_test.py::check_inversion_octaves_survive_register_without_tonic`.
