---
id: 79
slug: consort-voices-written-below-instrument-floor
severity: medium
scope: planner/register, episode/figuration
rules: [D010, D011, A006]
blocked_by: []
disposition: open
---

# Consort lines are written below their instrument's floor (the prevent side of #0074)

## Origin

Surfaced the instant the #0074 per-voice compass clamp landed
(2026-06-23). With the global union band gone, the three-voice sinfonia
consort (alto / tenor / bass recorders) reports **35 `range` errors** on
seed 42 — and every one is a voice dipping *below its instrument's
floor*, never above the ceiling. The notes were always there; the union
band masked them. #0074 is the detector (driver gate); this is the
generator-prevention side it exposes (D010: guards detect, generators
prevent).

## Current behaviour (the defect)

The register / octave selection that places each consort voice does not
clamp the voice to the *floor* of the instrument actually scored to it.
Measured on `output/p2a_sinf/sinfonia_C_42` (forces = recorder_alto
[65,88], recorder_tenor [60,83], recorder_bass [53,76]):

- voice 0 (alto, floor 65): pitches 59, 60, 62 — a third below the floor.
- voice 1 (tenor, floor 60): pitches 47–59 — up to a seventh below.
- voice 2 (bass, floor 53): pitches 35–38 — a sixth below.

All three voices drift under their instrument. The keyboard genres are
unaffected (one body, the union compass is the whole keyboard), so this
is specifically a consort defect: the per-voice planning bands either use
a register frame wider than the scored instrument, or an episode/entry
transposition pushes the line under the floor with no compass re-anchor.

## Requirement

The generator keeps every consort voice inside its scored instrument's
compass at the point the register/octave is chosen (D010 prevent), voice-
agnostically (D011), reaching the instrument through the scoring model
(A006) — not a downstream transpose-up fix (D008, and "functions that fix
are illegal"). The #0074 gate must then report **zero** range faults on a
clean consort compose.

## Repro

`python tools/compose_cli.py briefs/sinfonia_probe.yaml --seed 42 --out
output/x` → 35 range errors, all below-floor (trace `kind:range`).

## Acceptance

A clean consort compose (sinfonia, several seeds) reports zero range
faults from the #0074 gate; the falsifiable fixture is a consort whose
planned register, before the fix, placed a voice below its floor — the
generator must now lift the plan into compass, and a test asserts the
chosen register/octaves for each voice lie within
`scoring.assignments[v]` range. Keyboard genres stay byte-identical.

Related: #0074 (the gate that exposes this), #0075 (the full reach
model), voice_instrument_model.md §5, playability.md §8.
