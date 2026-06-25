---
id: 63
slug: episode-upper-voice-clumsy-leaps-melodic-tritone
severity: low
scope: episode/figuration
rules: [R014, D005]
blocked_by: []
disposition: wontfix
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

## Investigation (2026-06-19) — a per-figure filter does NOT reach the bar-16 leap

Built the "cheap hard guard" the Direction proposes: a `_figure_has_tritone_leap`
tier in `figure_select._fill_gap` demoting any figure whose realised degree
path leaps the deg-4/deg-7 tritone, so a clean alternative is always preferred
(graceful fallback to the tritone figure only when nothing else fits). It is
**not byte-identical** (seed-42's BASS figuration changed, bars 22-24 — a real
tritone removal where the vocabulary offered an alternative), but the **bar-16
melody tritone survived unchanged**. Two reasons, both putting the named case
out of a per-figure filter's reach:

1. The `C5→F#5` leap lands on / departs from a **skeleton KNOT** (or a tiled
   gap), i.e. it is a figure-boundary / figure-vs-knot juxtaposition, not a
   single figure's interior move. The filter checks one figure's own degrees.
2. Even taken as one figure, the gap for that (interval, length) has **no
   non-tritone exact-fit alternative** — a vocabulary gap. The fallback keeps
   the tritone because leaving the gap shapeless is worse.

So the contained filter churns the EASY cases (where an alternative exists)
without fixing the operator's named one, and was **reverted** (churn without
the headline benefit, unverified by ear; the [[0058-joint-solve-misses-parallel-across-a-rest]]
"inert/partial complexity" rule). Same wall as
[[0062-exposed-weak-beat-second-unpoliced]]'s episode side: both the clumsy
leap and the exposed second sit at the **pinned-knot realised surface**, where
the real levers are (a) the joint solve gaining KNOT freedom to route around a
clash/leap (the deep #0023/#0028 pass, regression-prone, churns the batch), or
(b) extending the figure VOCABULARY so a clean alternative exists (Andante
table, v1.6 Phase D). Not a per-figure or per-voice selection filter.

## Notes

Low severity: one episode of one seed, a quality nick on an otherwise
"close to faultless" / "nice" batch. Filed as the concrete instance behind
the M0 "clumsy" note, to be ordered by ear in Phase B2 alongside
[[0061-episode-transposition-interval-constant-across-piece]].

## Disposition: wontfix (2026-06-25, Bob ruling)

Two independent reasons, either sufficient:

1. **The named repro no longer reproduces.** On current master,
   `full.yaml --seed 42` voice 0 bars 15-16 is `B5 A5 B5 / D5 E5 D5` then
   `F#5 E5 F#5 / F#5 E5 D5 / F#5 E5 D5` — a contained neighbour/stepwise line,
   no interval wider than a third, **no C5→F#5 ascending tritone**. The many
   cycles since M0 (cadence engine, joint solve, figuration changes) reshaped
   this episode; the specific clumsy passage the operator flagged is gone.
2. **The contained fix is the wrong tool and was already reverted.** This
   finding's own Investigation built the per-figure tritone filter, found it
   churns the easy cases without reaching the named boundary leap, and reverted
   it (churn without the headline benefit). The general class — a realised
   episode melodic tritone — is reachable only by the regression-prone joint-solve
   knot-freedom pass or the Andante figure-vocabulary extension, which the v1.7
   plan defers as the carried-debt horizon (CD-3), explicitly NOT to be pulled
   before texture is exhausted. Over-damping returns the bland pitch-circling the
   gesture work fought ([[interesting-over-academic]]).

So there is nothing to fix at this finding's tier: the instance is gone and the
class belongs to a deferred horizon, not a per-figure filter. If a future ear
flags a *new* concrete clumsy leap, file it fresh against the joint solve /
vocabulary work rather than reopening this M0 instance.
