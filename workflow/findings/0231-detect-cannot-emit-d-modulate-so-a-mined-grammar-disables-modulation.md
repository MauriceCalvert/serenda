---
id: 0231
slug: detect-cannot-emit-d-modulate-so-a-mined-grammar-disables-modulation
severity: high
disposition: open
scope: src/analysis/device/detect_devices.py, data/grammars/device_schedule/base_recipes.yaml
rules: [E007, D003]
blocked_by: []
---

# The DETECT pass cannot emit `D.modulate`, so any grammar mined through it silently removes the key journey

## Repro

Regenerate the device-schedule grammars from a phase-6 DETECT run against `canonical.db`, drop
them in, and compose the 60-point sweep (10 seeds x 6 keys, `prelude_fortspinnung`,
`total_bars=30`):

```
                        committed   regenerated
  parallel_perfect          4            2
  physical_leap            13           10
  TOTAL errors             17           12
  cross_relation (warn)    11            1
  pieces visiting >1 key   54            0
  mean distinct keys      2.2          1.0
  figure family spun_gesture  126        0
```

**Every fault count improves, and every prelude loses its modulation.** `1007/C` goes C-G-D ->
C throughout; `3331/Em` goes Em-Bm -> Em; `777/D` goes D-A -> D. Zero of sixty pieces are
byte-identical to the baseline.

## Root cause

* `analysis/device/detect_devices.py` emits exactly SEVEN device names, and `D.modulate` is not
  among them. Its own docstring records why: *"D.trade / D.imitate / D.modulate need timing or a
  2nd voice ... and are the item-3 DB follow-on."* `D.trade` and `D.imitate` were later built in
  `detect_texture`. **`D.modulate` never was.**
* `src/analysis/docs/detect_pass.md` S3 DESIGNS it -- "a sustained shift of the harm key-area, a
  tonicisation held >= 2 bars" -- and nothing implements it.
* `data/grammars/device_schedule/base_recipes.yaml:51` makes `D.modulate` the **only** device
  carrying `harmony: {op: modulate, step: fifth}` and the **only** one mapping to
  `figure_family: spun_gesture`.

So the deterministic producer is structurally incapable of emitting the one device that drives
the key journey. `D.modulate` appears 35 times across four committed grammars and 0 times in all
five regenerated ones.

## Why this is HIGH, and why the fault counts are a trap

The committed grammars were mined from the **model** discovery, which covered all eight core
devices; phase 6 is the **DETECT** pass, which covers seven. **DETECT and model-discovery are not
interchangeable in vocabulary, and nothing in the tree says so** -- so the next person to
regenerate gets a grammar that composes cleaner, simpler, wrong music, and every automated
signal agrees with them.

The lower `cross_relation` count (11 -> 1) is the fingerprint of the loss, not evidence of
better music: a piece that never modulates cannot produce a cross-relation. That is exactly the
"quiet, plausible, wrong answer" class this corpus's other gates exist to stop, arriving through
the one door that has no gate.

## Fix

Build the detector to its existing spec, reading the Tier-2 layer `canonical.db` already carries
(`tKeyArea`, 25,210 rows; `tHarmony`, 676,267). Then re-run the DETECT-vs-model agreement number
`detect_pass.md` S3 promises, so an ill-posed detector "fails visibly, not silently".

Until it lands, **a regenerated grammar must not be committed**, and
[#0204](0204-device-schedule-grammars-stale-metre.md) cannot be closed by regeneration however
good its bar counts are.

## Reject fixture (E007)

A piece that stays in one key must NOT produce a `D.modulate` label, and a piece with a
sustained key-area shift held >= 2 bars MUST. Both are checkable against `tKeyArea` without
composing anything.

## Provenance

Found 2026-08-01 attempting #0204's regeneration. The regeneration itself was completed to a
scratch directory and measured; `data/grammars/device_schedule/` was never written and is
byte-identical to HEAD.
