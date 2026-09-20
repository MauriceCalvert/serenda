---
id: 504
slug: episode-arpeggio-peaks-one-note-above-the-voice-compass
severity: low
disposition: open
scope: episode (the certified-arpeggio realiser and its register seat), planner.register (the apex the frame plans)
rules: [L003, E010]
blocked_by: []
---

# An episode's certified arpeggio peaks one note above the voice's compass

## Problem

This is the RESIDUE of #0481, split out once that finding's dominant cause turned out to be
something else. #0481 was filed as "an episode's figuration sounds above the voice's compass",
measured at 122 range errors in 16 of 200 pieces. Root-causing its own worked case showed the
faults were in the CLOSE, not an episode: the retrieved Bach final could not be seated inside the
compasses at any whole-octave shift. Fixing that (2026-09-20) took a comparable 160-piece sweep
from 122 errors in 16 pieces to **one error in one piece** -- and that one IS the episode class
#0481 described, so it is recorded here rather than left inside a finding whose diagnosis has been
corrected.

An episode's `plain certified arpeggio` reaches one note above the voice's compass. The apex the
register frame planned is also exceeded, so two bounds are missed, not one. `range` is a hard error
(E010), so the piece is unfit for audition on a single note.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1009 --no-pdf --mechanical --out <dir>
```

`bar 36 beat 1.5: [error] range -- soprano: F#6 is outside this voice's range F1-F6`.

The bar is the head of `L2 Episode bars 36-37 C -> C device=dominant_prep`, realised as
`rep 0, kadenz skeleton, 4 of 4 skeleton notes: plain certified arpeggio`. Voice 0 sounds
D6 **F#6** D6 A5 D5 F#5 A5 F#5 D5 -- a D-major arpeggio whose second note, MIDI 90, is one
semitone over the F6 ceiling (89). The frame plans `apex v0=85` (the trace's `R1 Register frame`),
so the realised peak is 5 semitones above the plan as well as 1 above the compass.

## Coverage

1 note, in 1 of 160 pieces (invention, duetto, sinfonia and canon x C, G, Am, Dm x seeds
1000-1009), measured 2026-09-20 on the #0481 fix. It is the only `range` error left in that set,
and the only error at all in that piece -- so it costs one otherwise-clean piece.

## Fix sketch

The arpeggio's octave is chosen where the certified skeleton is seated, and nothing holds the
REALISED peak to the voice's compass or to the frame's planned apex. Hold it at source (never by
transposing the result afterwards, D008; never by dropping a figure, L030 -- refuse the seat and
choose another). The register frame's apex is the tighter of the two bounds and is the one the
piece was planned against, so an arpeggio that overshoots it is already off-plan before it is out
of range.

Note `episode_planner_octaves._assign_octaves` calls `nearest_register_octave` WITHOUT its
`compass` argument, although that parameter exists and is used on the dominant-pedal path (#0438).
That is the obvious first place to look; whether the fault is there or in the arpeggio realiser
downstream of it has NOT been traced, and this finding does not claim it is.

## Why its own session

It is a different subsystem from the close #0481 fixed, at a hundredth of the rate, and the fix
reaches every episode's register seat -- the neighbourhood of #0466 (hand spacing lurching between
entries and episodes) and #0439 (the operator's ear on invention episodes), either of which may
share the seat. Low severity: one note, one piece in a hundred and sixty.
