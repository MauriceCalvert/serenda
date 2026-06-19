---
id: 63
slug: episode-upper-voice-clumsy-leaps-melodic-tritone
severity: low
scope: episode/figuration
rules: [R014, D005]
blocked_by: []
disposition: open
---

# An episode's upper-voice figuration leaps wide and makes an ascending melodic tritone, so the line reads as clumsy

## Origin (M0 sixth listening, 2026-06-19)

Operator audition of `output/v1_6_m0/full_C_42.wav`: *"bars 14 to 16 are
clumsy."* The bars are `Episode bars 14-17 G` (the G-major episode). No
hard fault or warning sits there — this is a melodic *quality* complaint,
not a vertical-counterpoint defect.

## Repro

`python tools/compose_cli.py briefs/full.yaml --seed 42 --out output/x`

`output/x/full_C_42.note`, voice 0 (upper) across bars 15-16:

```
bar 15: G4 A4 F#4 B4 A4 G4
bar 16: D5 B4 C5 F#5 E5 D5
```

The concrete locus: bar 16 beats 2->3, voice 0 `C5` (72) -> `F#5` (78), an
**ascending melodic tritone** (augmented fourth, +6 semitones), the peak of
the phrase, reached by leap and left by step down. Around it the upper line
zig-zags by wide intervals (D5-B4-C5-F#5-E5-D5) rather than spinning out —
the cumulative effect the operator hears as clumsy.

## Root cause

R014's leap diet constrains the **skeleton** degrees, but the figuration
engine (Phase F) shapes the realised surface within each slot and can place
a melodic tritone between consecutive realised notes — here at the boundary
of two `partial_fill_sixth_down` figures (trace `L2e Episode bar 16`). The
figure attributes that would prevent it are loaded but unconsumed: a leapy
figure carries no `requires_compensation` obligation, and no rule forbids a
realised melodic augmented fourth in a voice. So the surface can leap a
tritone and stack wide intervals where an idiomatic episode would step.

## Direction (D005 / figuration calibration)

This is the v1.6 Phase B2 tier (figure-attribute consumption): forbid a
realised melodic tritone between consecutive notes of one voice (a cheap
hard guard), and wire `requires_compensation` / `compensation_direction`
so a leapy figure obliges the next gap to recover by step (R014 tier 8 at
figure level). Both shape the *line*, not the vertical.

**What the goal requires that "ban the tritone" does not address:** the
broader complaint is wide-interval zig-zag, not one bad leap — a single
tritone veto removes the worst note but leaves a line that still does not
spin out. The real lever is the compensation attribute making leaps pay
their debt by step, which is a calibration the ear must rank against the
liveliness the leaps also provide; over-damping returns the bland,
pitch-circling subjects v1.5's gesture work was fighting. Order this by the
M0 verdict against the other Phase B items.

## Notes

Low severity: one episode of one seed, a quality nick on an otherwise
"close to faultless" / "nice" batch. Filed as the concrete instance behind
the M0 "clumsy" note, to be ordered by ear in Phase B2 alongside
[[0061-episode-transposition-interval-constant-across-piece]].
