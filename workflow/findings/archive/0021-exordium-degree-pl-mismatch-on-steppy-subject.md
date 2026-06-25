---
id: 0021
slug: exordium-degree-pl-mismatch-on-steppy-subject
severity: medium
disposition: implemented
scope: exordium, subject_generator/subject_writer.py
rules: [L025]
blocked_by: []
---

# Exordium crashes on a degree/pitch-level mismatch for some leap-diet subjects

## Repro

With the OD-2 candidate vector S=60/L=20 (subject_step_weight=60,
stepwise_bonus=60, leap_bonus=20):

```
$env:SERENDA_SG_TUNABLES = (Resolve-Path output\leap_sweep\tunables_S60_L20.yaml).Path
python tools/compose_cli.py briefs/v1_2_klage_am.yaml --seed 2026 --out X
```

AssertionError in subject_writer.degrees_to_midi_with_octave (line
140): "Pitch level inconsistency: degree=4, pitch_level=-1,
opening=(1, oct 4), expected degree=7".

All other (vector, seed) combinations in the OD-2 audition render
fine, including S=60/L=20 on the other four seeds. The default
(zero-weight) pipeline does not reach the defect.

## Cause (untraced)

Somewhere in the exordium path a line's degrees and pitch_levels
disagree by a fourth: pl -1 from opening degree 1 must be degree 7,
but the caller hands degree 4. Suspect a transform that adjusts
degrees without the matching pitch-level move (answer derivation or
a CS kopfmotiv transform) — the new steppier subject shape exposes a
bookkeeping path the v8 subjects never exercised. The loud L025
assert is doing its job; the books are wrong upstream of it.

## Impact

Blocks any future weight landing near S=60 for minor briefs; does
not affect the current defaults or the recommended OD-2 vector
(S=40/L=10, which renders all five seeds). Diagnose before ruling 3
calibration moves beyond the audited shortlist.

## Resolution

Implemented 2026-06-12 (v1_5_plan N2). Root cause was NOT in the
exordium: the CS CP-SAT model (subject_generator/solver.py, the
Step 6+7 span table) SKIPPED the degree<->pitch-level linkage for
transitions wholly inside the fixed prefix (the transformed CS
kopfmotiv), because prefix intervals may exceed the zone's leap cap
and the generic span table would have made the model infeasible.
With the link absent, the objective parked the prefix pls on any
shape it liked (typically a fake scalar descent) — mod-7-consistent
by luck on most seeds, octave-true never guaranteed, and on the
repro shape plainly inconsistent (degrees [1,4,7,5] with pls
[0,-1,-2,-3]). The exordium's L025 assert was the first consumer
strict enough to catch it.

Fix: prefix-internal transitions now get a dedicated bidirectional
pl linkage to the KNOWN degree pair with the leap cap waived
(the prefix is given data; its intervals are facts). Repro composes
clean, CS books balance (pls [0,3,-1,-3,...] follow [1,4,7,5]).
Four of five batch seeds byte-identical to the approved output/v1_4;
Am_2026 legitimately changed — its CS prefix was one of the
silently-corrupt ones, and its inflated smoothness (the fake scalar)
honestly drops. Warnings 19 -> 5 on that seed. Suite 411 green.
