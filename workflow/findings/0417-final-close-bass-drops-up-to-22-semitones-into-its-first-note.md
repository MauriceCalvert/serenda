---
id: 417
slug: final-close-bass-drops-up-to-22-semitones-into-its-first-note
severity: medium
disposition: open
scope: planner.cadence_planner_octaves (_bass_octave_seating, the final grounding)
rules: [R014]
blocked_by: []
---

# The final close's bass drops up to 22 semitones into its first note

Filed 2026-09-16 from the #0402 Bob -> Chaz checkpoint. Bob, reading blind, named it in both
sarabandes he was given.

## Problem

The bass leaps DOWN into the final cadence's first note, by up to an octave and a half:

| piece | into the close | leap |
|---|---|---|
| sarabande Am/1000 | C4 (bar 30) -> D2 (bar 31) | -22 semitones |
| sarabande Am/1003 | C4 (bar 22) -> D2 (bar 23) | -22 semitones |
| sarabande Am/1022 | C3 (bar 26) -> D2 (bar 27) | -10 semitones |
| bourrée Am/1003 | C3 (bar 16) -> D2 (bar 17) | -10 semitones |
| bourrée Am/1008 | C3 (bar 16) -> D2 (bar 17) | -10 semitones |

The close always lands its pre-dominant on D2; the leap's size is whatever register the body's bass
was left in. Measured on master `9c932ab1` plus the #0402 build. Bob first heard it on the `a3c63223`
composes, where both sarabandes dropped 22 semitones.

**Not caused by #0402.** #0402 changed only the close's SOPRANO; the bass was byte-identical between
`a3c63223` and the #0402 build.

## Repro

As #0416 — the same five composes. Read the lower voice (track 1) across the bars in the table.

## Suspected root

`cadence_planner_octaves._octaves_for` grounds a FINAL close's bass low by design (cadence_notes.md
P1.3): `_bass_octave_seating` widens the bass register down to the instrument floor and aims the FIRST
bass note there, so the sustained tonic resolves low. The aim is on the close's first note, the
degree-4 D, which is where the body's bass is left behind — so the grounding is paid for as one leap at
the seam rather than by the clausula's own descent. As with #0416, nothing has bounded a seam leap since
the physical leap ceiling was excised (`c87fa7b3`).

## Fix sketch

1. **Measure first:** over Bach's two-voice finals, the bass interval from the last body note into the
   cadence's pre-dominant, and how low the final tonic lands relative to the body's last bass bar.
   #0407's own sketch notes that Bach's closes drop; the question is whether they drop BY A LEAP at
   the pre-dominant or across the clausula.
2. If the corpus puts the drop inside the clausula, aim the grounding at the final TONIC (the note the
   P1.3 rule is about) and let the pre-dominant and dominant be seated from the body's register — a
   seat change, not a post-hoc octave shift.
3. Coordinate with #0407 (a retrieved final's bass approach seated into the treble): the opposite
   symptom at the same seam, possibly the same missing input — the body's last bass register.

## Why its own session

It needs a corpus measurement, it changes the register of every final close's bass in every genre that
draws a template final, and #0407 must be read alongside it.
