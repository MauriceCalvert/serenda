---
id: 100
slug: sinfonia-unprepared-strong-beat-fourths-after-cs-suspension
severity: medium
scope: subject_generator/countersubject, checker (R015), episode (consort verticals)
rules: [D012, D008]
blocked_by: []
disposition: open
---

# Three-voice sinfonia carries unprepared strong-beat fourths (R015 hard errors) after the #0092 CS-suspension work

## Origin

Surfaced at the orchestrator's Bob gate for #0079 (consort register floor),
2026-06-25. #0092 (CS suspension reification + strong-beat-dissonance price)
was auditioned only on the **two-voice invention** before merge; its effect on
the **three-voice sinfonia** was not gated. Reconciling #0079 onto #0092 and
reading the combined sinfonia trace exposed three `unprepared_dissonance`
hard errors that are present in the #0092-only render too — i.e. #0092-era,
not introduced by #0079.

## Repro

`python tools/compose_cli.py briefs/sinfonia_probe.yaml --seed 42 --out output/x`
→ `output/x/sinfonia_C_42.trace` reports (post-#0079, on mainline):

```
Faults: 3 error(s), 15 warning(s)
19.1: [error] unprepared_dissonance -- voices (0,1): interval class 5 (86 vs 81) strong beat, neither prepared (R015)
25.1: [error] unprepared_dissonance -- voices (0,1): interval class 5 (79 vs 74) strong beat, neither prepared (R015)
31.1: [error] unprepared_dissonance -- voices (0,1): interval class 5 (77 vs 72) strong beat, neither prepared (R015)
```

All three are bare perfect fourths between the **upper voice pair (0,1)** on a
bar downbeat, neither step-approached nor suspension-prepared. 31.1 is bar 32
beat 1 — the final cadence region, where #0092 reifies a suspension-4-3 tell.

The same three offsets appear in the pre-#0079 render (mainline at the #0092
tip), confirming the cause is the CS-suspension/strong-beat-dissonance work
landing in the three-voice consort, not the register fix. #0079's register lift
reduced the sinfonia's total from **60 → 3** errors; these three are the
counterpoint residue it does not touch.

## Diagnosis (to confirm at build)

`strong_beat_dissonance_penalty` (lifted 0→25 by #0092) discourages **unprepared**
downbeat dissonance and licenses the **prepared** suspension — but it is a cost
term in the CS solve, not a hard guard, and in the three-voice texture the upper
pair can still land an unprepared fourth on the beat when the suspension is
voiced against the subject (the lower fixed voice) rather than the co-upper voice.
Either the SBD price is not reaching the (0,1) vertical in the K-voice consort
solve (cost-term inertness, [[episode-solver-two-cost-paths]]), or the cadential
4-3 is voiced such that the resolution leaves a bare fourth above. The fix is at
source in the consort CS / joint solve (D008 — no downstream patch), making the
strong-beat fourth either prepared (suspension/step) or avoided.

## Acceptance

A clean sinfonia compose (seed 42 + others) reports **zero** `unprepared_dissonance`
errors from R015, with the #0092 prepared suspensions intact (the cadence keeps its
4-3 lean) and #0079's register floors unchanged. Falsifiable fixture: a sinfonia
whose CS solve, before the fix, lands an unprepared strong-beat fourth in the upper
pair must be rejected by a test asserting the (0,1) downbeat vertical is prepared.

## Relation

#0092 (the CS-suspension work that surfaced this; its gate audited only the
two-voice invention), #0079 (the register fix this rode in behind), #0081 (consort
middle/floor — same three-voice consort subsystem). See
[[episode-solver-two-cost-paths]] (a cost term inert on one solve path).
