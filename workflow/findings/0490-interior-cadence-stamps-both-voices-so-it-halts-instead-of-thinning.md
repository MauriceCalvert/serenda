---
id: 490
slug: interior-cadence-stamps-both-voices-so-it-halts-instead-of-thinning
severity: high
scope: cadence.cadence_render_pipeline (the interior slot's two-voice stamp), data/genres/invention.yaml continuous_flow
disposition: open
rules: [D017]
blocked_by: []
---

# An interior cadence stamps BOTH voices with the same slow rhythm, so it halts the piece instead of thinning it

## The ruling this comes from (operator, 2026-09-19, by ear)

Asked whether a two-part invention is a continuous genre or wants joints, on a render of
`invention C/1000` (2-bar subject) composed with `continuous_flow: false` -- delivered at
`d:\downloads\serenda\invention_joints\`, harpsichord, Werckmeister III, A4=415, temperament
verified -- he ruled:

> **Yes, but lighter than this.** The arrival is right but a bar of 4 attacks is too much of a
> stop. Keep them and make the gesture thinner -- **the motor should thin, not halt.**

So: **the invention is NOT a continuous genre.** It wants an audible interior arrival. What it does
not want is the arrival this engine can currently build.

## Problem

D017 already requires it: an interior cadence must be *"light: barely audible and not breaking the
flow ... the arrival elided or covered so the running surface spins on"*. **The implementation has
never honoured that clause**, and `continuous_flow: true` on the imitative genres is a workaround
for the breach, not a statement about the genre.

At bar 20 of the audition render the two voices are:

```
19.0  v0 F#5 dur=0.5   |  19.0  v1 D4 dur=0.5
19.5  v0 G5  dur=0.5   |  19.5  v1 G3 dur=0.5
```

Four notes in the bar. Both voices take the SAME two minims, in lockstep: a two-voice homophonic
block dropped into a two-voice polyphonic texture. The bar before it has 18 attacks and the bar
after it has 22. That is not a light cadence, it is the texture changing genre for one bar.

The cause is `cadence_render_pipeline`: an interior slot builds `sop_raw` and `bass_raw` from the
drawn TEMPLATE, so the template replaces BOTH lines' surface for its span. The "comma" template is
the lightest one there is and it still stops both voices dead. Shortening the template (the
2026-07-12 fix, which cut the final's 1.5-bar stamp down to a 1-bar comma) reduces how LONG the
halt is; it cannot make it stop being a halt, because the halt is the stamp's two-voice lockstep.

## Corpus ground for the fix

Bach's invention DOES cadence internally: `data/mined/inventions/interior_cadence.yaml` -- raw mean
1.13 per movement, max 3, overwhelmingly PAC, usually at the `middle` station, with the mine's own
caveat that the degree-arrival detector under-fires on ELIDED interior cadences ("about zero in the
two-part inventions despite their known midpoint cadence"). So the true rate is a lower bound and
"none" is not what the corpus says.

And his own thinning device is measured, in a committed artefact:
`data/mined/inventions/episode_material.yaml` -- **18 of 89 invention episodes (20%) hold one voice
while the other attacks**, `held_beat_share` 0.068, with the direction of the bass under a held
voice recorded as `held_bass_steps`. One voice holds, the other keeps running. That is the shape
the ruling asks for, it is Bach's, and it is already mined.

## Fix sketch

The interior arrival must be CARRIED by the running surface, not stamped over it: the cadential
harmony arrives (the structural tones sound where the grid says), ONE voice takes the long note,
and the other keeps its figuration through the bar. The attack count should roughly halve at the
arrival, not fall by four fifths. Measure first what Bach's own surface does across an interior
cadence bar in the inventions -- the mined `held_bass_steps` and `held_beat_share` are the starting
point, and the attack-rate ratio across the arrival bar is the number the fix is held to.

`confirm_key_seams: true` (the elided applied-dominant pivot carried by the running figure) is the
half of this that already exists and is already on for the invention; it announces the key and
marks nothing rhythmically, which is why blind Bob heard the piece as never breathing. This finding
is the other half: the same arrival, given a rhythmic event the ear can land on, without a stamp.

**Only then does `continuous_flow` come off the invention.** Flipping it first is what produced
this audition, and the operator has judged that result: right idea, wrong gesture.

## Repro

```
genre: invention
home_key: C
subject_length_bars: 2
continuous_flow: false
consort: harpsichord
```

```
.venv\Scripts\python.exe tools\compose.py <that brief> --seed 1000 --out output\f0490 --no-pdf --render
```

37 bars, 0 errors, 4 warnings. Interior cadences at bar 20 (G, PAC, s3, comma) and bar 27 (Dm, PAC,
s3, comma); a third at bar 12 demoted by the budget. Attacks per bar 18-30:
`17 18 4 20 17 18 17 20 21 4 20 17 20` -- the two 4s are the stamps.

## Bob, independently

Blind, on the CONTINUOUS build of the same cell (`output/bob_s2b_invention_C_1000_2bar.md`,
2026-09-19), his first and loudest fault: *"The piece never breathes ... zero rests exceeding a
semiquaver in either part ... thirty-six bars of unbroken semiquaver motor with no punctuation at
all."* His fix names the same device the operator did: *"a held note against motion, a rest, a
break in the semiquaver stream."*
