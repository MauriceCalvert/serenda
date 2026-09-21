---
id: 508
slug: the-alternation-cell-displaces-by-an-octave-so-the-melody-lives-in-a-fifth
severity: medium
disposition: open
scope: composition_model.device_schedule_seat (the figure-shape draw), the mined alternation cell, realizer (which note of the snap gets the length)
rules: []
blocked_by: []
---

# A prelude drawn on the alternation cell is one octave-snap on every beat, with the dissonance on the long note

## Problem

Blind Bob on `prelude --affect klage --seed 1001` (Cm, 2/4, 41 bars, **0 errors**, 2026-09-20).
Verdict: not fit to be auditioned, and his single biggest obstacle is the FIGURE, not the harmony:

> The octave-snap figure is the entire piece, and it must go or be broken. It runs on every beat of
> thirty-nine of forty-one bars; **it manufactures a four-octave range out of a melody that lives in
> a fifth**; it systematically assigns consonance to the sixteenth and dissonance to the note that
> actually sounds, which is why forty bars of C minor produce no grief; and because both voices play
> it identically, the two lines never become two singers -- they are one keyboard ornament
> photographed from different heights.

The trace names the cell exactly:

```
FIGURE   alternation 16th cell (-7, 7, -7)
```

Seven diatonic steps down, seven up, seven down -- an OCTAVE displacement, on a 16th. Every block of
the piece is that one cell (`D.trade` at bars 1-10, 11-15, 21-28; `D.sequence.up` at 16-18), handed
between the voices and otherwise unchanged.

## The two claims, both falsifiable, both his

1. **The range is a lie.** The piece spans C2-D#6, but every pitch above the band is a 16th flick;
   the notes that sound long sit in about D#4-D5. So the register arc is being satisfied by
   ornamental displacement rather than by a line that travels.
2. **The snap puts the dissonance on the long note.** In the figure the short note takes the
   consonance and the long note takes the friction -- bar 14 beat 2 (F over D on the 16th, then G#4,
   a tritone against D3, held three quarters of the beat and abandoned at the barline), bar 18 beat
   2, bar 25 beat 1, bar 37 beat 1. Bar 31 is the clearest: F#5, the consonant third over the D2
   pedal, arrives as the flick; G4, a fourth over that bass, is what sustains, so the 4-3 "resolves
   before it happens" and the fourth is walked away from in bar 32.

Claim 2 is the one that can be checked in code without an ear: it is a rule about WHICH member of the
cell gets the length, against the harmony of its slot.

## What to measure, and what NOT to make the work item

The corpus question is a DIAGNOSTIC, not a target (operator, 2026-09-19): where Bach writes an
octave-displacing alternation in a prelude, which member of the pair carries the length, and does he
run one unbroken on every beat of forty bars? The answer says whether the defect is

* the mined CELL (an octave displacement admitted where Bach's is a third or a sixth),
* the DRAW (one shape taken for the whole piece with no second idea -- compare seed 1002, which
  draws an even-8th shape and reads quite differently), or
* the REALISER (the right cell with the length on the wrong member).

Bob's sentence is the spec: *give the upper voice a real note on the beat that lasts, and find out
whether there is a melody under the glitter.*

## Not a class-wide klage fault

`prelude --affect klage --seed 1002` draws a different shape entirely -- 22 bars, 122 notes, plain
8ths, 0 errors and 0 warnings, no snap -- so this is the alternation cell's behaviour, not the
affect's. Any seed that draws the shape gets it.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre prelude --affect klage --seed 1001 --no-pdf --out output\f0508
```

41 bars, 0 errors, 14 warnings. (This seed composes only since #0480's spelling fix landed; before
that it refused at engrave and nobody had read it.)

## Related

- #0480: the fix that made this piece composable at all. Its 14 warnings are all `chord_not_stated`,
  which is #0467's class, not this one.
- Bob also notes the piece ends on a bare octave. That is NOT per se a fault: #0399's corpus
  calibration found unison/octave is 87.5% of Bach's two-voice final upper pitches. His objection is
  that it is the fortieth consecutive octave, which is this finding.

## Operator ruling 2026-09-21

**THE LONG NOTE TAKES THE CONSONANCE, AND A SECOND FIGURE IS FORCED INTO EACH PIECE.** Both halves,
in one change.

Half one: the note that actually SOUNDS long takes the consonance; the quick flick may take the
clash. Today it is the wrong way round, which is precisely why forty bars of C minor produce no
grief -- the ear never hears the dissonance that is notionally there.

Half two: a second figure is required per piece. One octave-flicking ornament running forty bars is
the other half of the complaint, and fixing only the length rule leaves both the monotony and the
fake four-octave range in place.

Dropping the octave figure outright is REFUSED: it loses a figure Bach attests, and it would leave
the wrong-note-gets-the-length rule broken for every other figure.

Consequence, accepted: every prelude's figure schedule moves; ear check after.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
