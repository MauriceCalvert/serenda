---
id: 0231
slug: detect-cannot-emit-d-modulate-so-a-mined-grammar-disables-modulation
severity: high
disposition: implemented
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

## Resolution (2026-08-01)

`src/analysis/device/detect_modulate.py` (31 statements) built to detect_pass.md S3, matching
`detect_texture`'s shape exactly; `detect_devices` registers it and phase 6 picks it up with no
other change. **DETECT now emits EIGHT devices**, and `device_relations._CORE_DEV` already
listed `D.modulate` among its eight -- the consumer had been waiting for a producer.

It reads the decorated `harm` labels, NOT `tKeyArea`, so it stays pure over a `DecoratedPiece`
and does not strand `detect_eval`'s decorated-only contract. `tKeyArea` is the ORACLE it was
measured against.

Both design decisions were settled from the corpus rather than taste. **"Sustained" = 2 bars**
is confirmed: 9,684 of canonical's 25,210 key areas (38.4%) last exactly ONE bar -- the single
commonest length -- so a 1-bar threshold would label the passing tonicisation that is the
corpus's modal key area. **The frame is the movement's HOME key, never the previous area**,
because `base_recipes.yaml` gives `D.modulate` `{op: modulate, step: fifth}` against `D.close`'s
`locus: home` -- a DEPARTURE -- and a previous-area frame would emit it on the return home,
which is a resolution.

Measured over 77 movements: 80 spans / 204 bars on 33 of them (4.5% of body bars), lengths
{2:52, 3:17, 4:9, 5:1, 8:1}. The keys named are dominant- and subdominant-dominated, which is
right for Bach. It UNDER-fires against `tKeyArea` (R=0.059), and that is the right failure
direction for a grammar miner -- `tKeyArea` calls 52.8% of all body bars away-from-home, with up
to 13 distinct keys in one movement.

### The obvious detector was wrong, and the oracle would have endorsed it

The symmetric rule -- require the local key to sound its own tonic triad, applied to home too --
scores HIGHER raw precision against `tKeyArea` (0.730 vs 0.691) **and labels a plain I-V-V-I as
a modulation to the dominant**. It agrees with the oracle because the oracle makes the same
mistake: `tKeyArea`'s profile window also drifts onto the dominant in V-heavy bars. Trusting
that single precision number would have shipped it. The discriminating measurement was the
single-key-area count: the chosen asymmetric rule fires on 1 of 46 such movements, the symmetric
one on 4.

### Falsifiability (E007)

Six checks, hermetic -- no corpus, no composing. The positive reject fixture was **written and
run BEFORE implementing**, on the unmodified tree, and failed with `assert set() == {2, 3}`:
this finding's gap, reproduced. The negative fixture ("a piece in one key emits nothing") cannot
fail against un-built code, since a detector that emits nothing passes every negative test, so
it was falsified against a plausible WRONG implementation instead -- the symmetric variant fires
on the `_SOLO` I-V-V-I fixture and the check rejects it. A one-bar-touch fixture makes
`MODULATE_MIN_BARS` falsifiable rather than decorative.

182 analysis checks pass; lawcheck exit 0; `data/grammars/` byte-identical to HEAD, so no
composed note can have changed.

### Two things this does NOT do

The **DETECT-vs-model agreement number** this finding asks for is UNMEETABLE today, and that is
worth stating rather than quietly omitting: `detect_eval` requires a model discovery JSON and
the decorated `.txt` set it labelled, and both were deleted with the corpus rebuild for carrying
dead `bach.db` ids. It needs a ground truth re-established over `canonical.db` first -- an agent
step, not a deterministic one. The `tKeyArea` comparison substitutes, and is arguably the better
oracle for being external to the DETECT pass rather than a second reading of the same text.

And it does not fix [#0232](0232-detect-guesses-the-home-key-instead-of-reading-the-anchored-one.md),
filed from this work: DETECT GUESSES the home key and disagrees with the corpus's anchored one
on 17 of 77 movements, which produce 60% of this detector's output. That poisons every device
label, not only this one, and fixing it moves every label corpus-wide.
