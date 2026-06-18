---
id: 39
slug: humanisation-melody-velocity-saturates-at-ceiling
severity: low
scope: humanisation/dynamics
rules: [D008]
blocked_by: []
disposition: implemented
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

## Resolution

`apply_dynamics` (`src/humanisation/dynamics.py`) no longer hard-clamps
each note independently. It computes the raw expressive velocity for
every note (envelope × anchored base + the additive offsets, lerped by
intensity) and then fits the whole set into the instrument window with a
new `_fit_to_window`:

- **Global, not per-voice.** One mapping for all voices, so the
  inter-voice balance the `voice_balance_*` offsets create is preserved.
  A per-voice fit would hand every voice the full window and erase the
  balance.
- **Slide-if-fits, compress-only-if-wider.** A relief whose spread
  already fits `[velocity_min, velocity_max]` is *slid* in unchanged
  (never stretched — stretching would amplify the shaping back into the
  blatancy finding 0039's sibling work removed). Only a spread wider than
  the window is linearly compressed. Order is always preserved, so the
  louder-intended note stays louder.

Verified on seed 42 (`briefs/v1_freude_c.yaml`, intensity 0.35): soprano
notes pinned at the ceiling fell from 11/142 to 1/142, the soprano line
now spreads 81–90 (was an 80–90 plateau), and the bass still sits below
it (70–78) — balance intact. New falsifiable check
`check_overflowing_dynamics_keep_their_order_not_flat_topped` builds an
ascending high line that overshoots the window and asserts the
velocities stay strictly ordered; the old per-note clamp produced two
equal ceiling values and fails it.
