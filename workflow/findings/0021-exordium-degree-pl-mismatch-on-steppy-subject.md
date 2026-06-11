---
id: 0021
slug: exordium-degree-pl-mismatch-on-steppy-subject
severity: medium
disposition: open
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
