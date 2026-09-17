---
id: 477
slug: humanisation-gives-a-metre-with-no-weight-row-a-flat-default
severity: medium
disposition: open
scope: humanisation.analysis_metric, data/humanisation/metric_weights.yaml
rules: [L021, L030]
blocked_by: []
---

# Humanisation gives a metre with no weight row a flat default, silently

## Problem

`humanisation.analysis_metric._metric_weight` reads `table.get(metre, {})`. A metre with no row in
`data/humanisation/metric_weights.yaml` therefore matches no beat and no subdivision, and EVERY note --
downbeats included -- takes `HUMANISATION_DEFAULT_METRIC_WEIGHT` (0.15). The performance pass then has no
metric hierarchy to lean on: flat accent, flat articulation, and a uniform velocity drop. Nothing refuses
or logs it. That is a degrading fallback (L021/L030) in the one sanctioned non-deterministic pass.

The table holds 4/4, 3/4, 2/4, 6/8, 3/8, 12/8 and 2/2 (and 9/8, added 2026-09-17 with the 9/8 prelude).
Reachable metres without a row today: **3/2** (the `hornpipe` genre's declared metre). The peer-rhythm
profile also admits 6/4, 12/16 and 9/16, which no shipped genre draws yet.

## Repro

Compose any hornpipe seed with humanisation on; every note's metric weight is 0.15. Read-only proof:
`metric_weights.yaml` has no `"3/2"` key and `data/genres/hornpipe.yaml` declares `metre: [3, 2]`.

## Impact

Every rendered hornpipe (and, until 2026-09-17, every 9/8 `prelude_arch` piece) is humanised without a
metre. Audible, not a crash; it hides behind "the performance sounds a bit flat".

## Fix sketch

1. Author the 3/2 row on the table's own Lerdahl & Jackendoff pattern (three minim beats; the beat level
   of the 3/4 row, scaled to minims), as the 9/8 row followed 12/8's.
2. Make a missing row a refusal: `_metric_weight` asserts the metre is in the table, naming the file and
   the row to author. Keep the off-grid default (a note on no named grid) -- that one is a real weight.
3. A roster check: every metre a shipped genre can draw (the resolver's palettes) has a row, so the
   next new metre fails a test, not a render. Ear-gated for the hornpipe (the performance changes).
