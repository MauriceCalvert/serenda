---
id: 39
slug: humanisation-melody-velocity-saturates-at-ceiling
severity: low
scope: humanisation/dynamics
rules: [D008]
blocked_by: []
disposition: open
---

# Humanised melody velocity saturates at the profile ceiling, flattening the soprano's phrase shaping

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 \
    --out output/humanise_pipeline/humanised --humanise harpsichord/baroque
```

Inspect the rendered `.mid`:

- The soprano (voice 0) line spends most of the piece pinned at velocity
  90 — the harpsichord profile's `velocity_max`. Reading the first bar:
  the opening notes climb 84 → 87 → 90 and then sit at 90 for a long run
  of melody notes, while the bass voice carries the lower, varied
  velocities.
- The phrase envelope, metric weight, contour and balance offsets are
  summed onto the base velocity and only *then* clamped to
  `[velocity_min, velocity_max]` (`src/humanisation/dynamics.py`,
  `apply_dynamics`). For the high melody voice the additive terms
  (contour for pitch height + `voice_balance_melody` + downbeat metric)
  routinely exceed the headroom, so the clamp erases the phrase
  envelope's contribution exactly where it should be most audible.

## Why it is a defect

The phrase envelope is meant to shape the melody's dynamic arc; clamping
after summation discards that shaping for the very voice it most matters
for (Bob's "flat-top" note in the 2026-06-17 checkpoint). The narrower
the instrument window (harpsichord 70–90), the worse it bites.

## Candidate fix (fix at source, not downstream — D008)

Normalise the combined velocity into the profile window before emitting,
rather than hard-clamping the overflow: e.g. compute the raw expressive
velocity, then map the voice's per-piece range onto
`[velocity_min, velocity_max]` so relative shaping survives compression.
A pre-clamp soft-knee is the minimal version. Decide whether
normalisation is per-voice or global before implementing.
