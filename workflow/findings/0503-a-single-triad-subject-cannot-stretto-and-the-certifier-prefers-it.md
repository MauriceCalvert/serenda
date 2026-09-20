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


## MEASURED (2026-09-20 drain): the harmonic span is the FRAME's, not the row's

The finding's step 2 -- "how many rows carry a subject confined to one triad, and what is their
stretto quality relative to the rest?" -- is answered by the library's own data, and the answer is
not a ranking result. **Every committed row records its implied harmony in `harmonic_skeleton`, and
its length is fixed by the frame**: one bar at `bar` harmonic rhythm is ONE chord, by construction.

| frame | rows | distinct chords in the skeleton | rows with a certified stretto | mean stretto quality |
|---|---|---|---|---|
| `4-4_1bar_bar_2v` | 533 | **1 for all 533** | 126 (24%) | 0.903 |
| `4-4_1bar_bar_2v_line` | 513 | **1 for all 513** | 27 (5%) | 0.927 |
| `4-4_1bar_bar_3v` | 417 | **1 for all 417** | 92 (22%) | 0.894 |
| `4-4_2bar_bar_2v` | 500 | **2 for all 500** | **3 (0.6%)** | 0.760 |
| `4-4_2bar_bar_2v_line` | 500 | **2 for all 500** | **0** | -- |
| `4-4_2bar_bar_3v` | 199 | **2 for all 199** | **2 (1%)** | 0.700 |

**So there is no variation to screen for.** Bob's "a stretto subject needs successive notes that
imply DIFFERENT harmonies" cannot be satisfied by ANY row of a 1-bar frame: the frame gives the
subject one bar and the harmonic rhythm gives that bar one chord, so every subject in it implies
exactly one harmony. A screen over rows, a change to the ranking, and a constraint on the subject
composer are all equally powerless inside these frames -- they can only reorder rows that share the
property.

**And the anti-correlation is exactly as this finding predicted, at frame granularity.** The 1-bar
frames certify strettos 24 to 40 times more often than the 2-bar frames and at markedly higher
quality (0.89-0.93 against 0.70-0.76). That is the consonance test doing what Bob described: a
subject confined to one triad is trivially consonant against a delayed copy of itself, and a subject
that moves between two harmonies is not.

It also explains #0497's dead end from the other side. That finding measured "no committed 2-bar
frame holds a single `grail`" and read it as a sweep depth problem. It is not: `tour_de_force` and
`grail` both require a viable stretto, and a 2-bar subject at bar harmonic rhythm almost never
certifies one -- 5 certified stretto offsets across 1,199 two-bar rows. The rungs are unreachable
there for the same reason the music is better there.

### What this points at, and what it rules out

RULED OUT: any fix confined to choosing among the committed rows. The property is upstream of the
row.

POINTED AT: **a frame whose harmonic rhythm is finer than its bar.** `subject_dcp_frame.
frame_dirname`'s own docstring example is `4-4_2bar_half_bar_2v`, so the shape is supported and has
simply never been swept -- every committed frame is `bar`. A 1-bar subject at HALF-BAR harmonic
rhythm would carry two chords in the length that certifies strettos freely, which is precisely the
combination the engine has never had: the shortness that makes the device fire and the harmonic
motion that makes it audible.

That is a sweep and a ruling, not a session's own call, and it is the same fork #0497 and #0496
already put to the operator. This measurement narrows it to one concrete experiment: sweep
`4-4_1bar_half_bar_2v` and count how many rows certify a stretto at what quality. If the count
survives the finer harmonic rhythm, the whole cluster (#0496, #0497, #0498, #0503) has its answer;
if it collapses, the anti-correlation is intrinsic and the genre must choose.

**No ratio here is a target** (operator, 2026-09-19). The quality numbers are how the certifier
scores today, quoted to show what it rewards -- not a dial to turn.
