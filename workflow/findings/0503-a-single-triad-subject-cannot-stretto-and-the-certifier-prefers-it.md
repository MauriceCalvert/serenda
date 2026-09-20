---
id: 503
slug: a-single-triad-subject-cannot-stretto-and-the-certifier-prefers-it
severity: high
disposition: open
scope: subject_generator.subject_dcp_stretto (the stretto viability criterion), the committed library's ranking
rules: []
blocked_by: []
---

# A subject that outlines one triad cannot stretto, and the viability test prefers exactly that

## Problem

Blind Bob on duetto C/1000 (2026-09-20), a piece whose two strettos BOTH sound their full lines
(the #0500 work had completed them at the time he read it):

> **The root cause.** The subject outlines a single triad for its entire length -- tonic,
> neighbour, passing note, tonic. So does the countersubject. ... Stacked against itself at the
> octave, the subject can only yield thirds, sixths, tenths and octaves. Bar 44's overlap gives
> 8ve, 9th, 10th, 10th, 7th, 8ve, 6th -- all over C. Bar 29's gives 8ve, compound 7th, compound
> 9th, 10th -- all over D minor. **No suspension is possible, because there is no dissonance to
> prepare.** A stretto subject needs successive notes that imply *different* harmonies; this one
> implies one.

and, on the realised device:

> Two voices arpeggiating the same chord a beat apart is **doubling with a delay, not
> counterpoint**.

## Why the library cannot see it, and actively prefers it

`subject_dcp_stretto` admits an offset when the overlap is at least half the subject and the
quality is at least 0.6, where quality is a CONSONANCE reading of the realised vertical. A subject
whose every note belongs to one triad is **trivially consonant against a delayed copy of itself at
every offset** -- so it certifies easily, at many offsets, with high quality.

That is the same trap #0497 found one level down. There the rungs rewarded a static TAIL, because
a pedal is consonant against anything. Here the viability test rewards a static HARMONY, because a
triad is consonant against itself. In both cases the measure of a device's viability is maximised
by the property that makes the device inaudible when it fires.

**So this is not a ranking tweak.** The stretto criterion is asking "can these two lines sound
together without clashing?" when the musical question is "do these two lines, sounding together,
produce counterpoint the ear can follow?" -- which needs dissonance that resolves, not its absence.

## What must be measured before any fix

1. **Bach.** Take the strettos in the corpus (the fugues and the inventions that have them) and
   measure the harmonic span of the subject: how many distinct chords do its notes imply, and what
   dissonances does the overlap produce and resolve? The claim to test is Bob's -- that a
   strettable subject's successive notes imply DIFFERENT harmonies.
2. **The committed library.** How many rows carry a subject confined to one triad, and what is
   their stretto quality relative to the rest? If the correlation is what this finding predicts,
   the number is the evidence.
3. Only then: whether the answer is a screen over the rows, a change to the viability criterion,
   or a constraint on the subject COMPOSER (`counterpoint.gesture_compose`) so single-triad
   subjects are not built in the first place.

Do not turn Bob's sentence into a ratio target (operator, 2026-09-19). The measurement decides
WHERE the fix goes, not what to optimise.

## Related

- #0497: the same trap at the tail (a pedal certifies easily and sounds like nothing).
- #0498: the pair stalling together; that is about RHYTHM standing still, this is about HARMONY
  standing still. They are siblings, not duplicates.
- #0500: the deployment defect. Completing the follower is necessary and, on this evidence, not
  sufficient -- Bob refused a piece in which both strettos sounded in full.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1000 --out output\f0503
```

Drawn subject `prize_C_21_20`: degrees [1, 1, 7, 1, 2, 3, 3, 1] over pitch levels
[0, 7, 6, 7, 8, 9, 9, 7] -- C, C, B, C, D, E, E, C, which is the tonic triad with a lower
neighbour and a passing note. Bars 29 and 44 are its two strettos.
