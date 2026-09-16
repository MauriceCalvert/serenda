---
id: 408
slug: exordium-dodge-never-prices-a-voice-crossing
severity: medium
disposition: open
scope: exordium.exordium_span_octave, exordium.exordium_safe_octave
rules: [L004, D003]
blocked_by: []
---

# The exordium's octave dodge never prices a voice crossing

Filed 2026-09-16 from Bob's blind read of `duetto_G_1005`, the piece #0395 made composable. Bob's
worst fault in that piece is the counter-subject's entry, and the cause is a parameter never passed.

## Problem

`exordium_span_octave.dodge_octave` calls `_find_safe_octave` without `voice_below`:

```python
return _find_safe_octave(
    degrees=rev.degrees, pitch_levels=rev.pitch_levels, durations=rev.durations,
    other_events=overlapping, home_key=key, default_octave=octave,
    start=rev.onset, floor=voice_floor, ceiling=voice_ceiling,
    band_is_hard=is_own_body,
)
```

`voice_below` defaults to `False`, and it is the ONLY thing that enables the crossing charge:

```python
crossing: int = 0
if voice_below:
    crossing = _count_crossings(...)
```

So on the exordium path `_count_crossings` never runs and `_CROSSING_PENALTY` (500) never applies.
`_count_crossings` and that constant are dead code for every imitative genre's exposition. The one
remaining vertical guard is `_has_collision_with_events`, which fires only when two sounding pitches
are **closer than** `MIN_VOICE_SEPARATION_ST` (3) semitones -- so an exact minor third between the
voices, in either order, is free.

The result is a seat that is not merely crossed but inverted at the moment the ear is still deciding
which voice is which.

## Evidence (verified from the `.note`, not from the ear alone)

`duetto_G_1005`, the exposition. The recipe `standard_exposition` seats three events: subject (voice
0, onset 0), answer (voice 1, at `subject_end`) and `counter_subject_with_answer` (voice 0, at
`subject_end`). Only the third overlaps another voice, so it is the only event the dodge ever prices
(established in #0395).

| where | upper voice (track 0) | lower voice (track 1) |
|---|---|---|
| bar 1, beat 4.5 | D5 (74) | silent |
| bar 2, beat 1 | **E3 (52)** | **G3 (55)** |

The upper voice falls 22 semitones across the barline and sounds a minor third BELOW the lower voice
at the counter-subject's entry. The gap is exactly 3 semitones, so `_has_collision_with_events` does
not fire; no crossing charge exists to fire.

Bob, blind, on the same bar: "The two lines are jammed into three semitones at the bottom of the
texture at the precise instant the listener is trying to work out who is who." He rates it the piece's
most damaging fault.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key G --seed 1005 --no-pdf --out <dir>
```

Read bars 1-2 of both tracks in the `.note`. (Needs #0395's fix, `58cea384`, or the seed does not
compose at all.)

## NOT claimed here

Bob reports the same plunge at bars 6, 12, 18, 24, 30, 36 and 42. The exordium renders only the
exposition, so those are a different path (development entries / episodes) and their cause is
**unattributed**. Whether they share a root with this one is for the session to establish, not to
assume. The repetition and register faults he lists elsewhere in that piece are likewise not filed
from one piece.

## Fix sketch

1. **Decide what the exordium wants, before passing anything.** `voice_below` is a hard directional
   contract ("this voice must stay below the others", L004). The exordium's voices are not ordered
   that way a priori: the counter-subject sits above the answer here, and the answer below the
   subject. So the fix is probably NOT "pass `voice_below=True`" -- it is to give the dodge the
   register RELATION the exposition intends for that pair, which the caller knows (`ctx.layout` /
   the scoring's top and bass) and the dodge does not.
2. **Measure before choosing a weight.** How often does a Bach two-part exposition cross its voices at
   the counter-subject's entry, and by how much? Crossing is idiomatic in places; a blanket 500-point
   charge would be a knob chosen by taste. `data/mined` has no table for this.
3. **A must-reject fixture either way**: a candidate octave that inverts the pair at the entry must
   not be the cheapest seat when an uncrossed one exists.
4. Whatever is chosen changes which octave the dodge picks, so it **changes notes** in every imitative
   genre's exposition -- prediction, confirming compose, byte-identity check over the seeds that
   compose today, then the ear.

## Why its own session

It changes the exposition's register for every imitative genre, so it needs its own prediction and an
ear verdict. #0395 (the same function, a line leaving MIDI) is a different root: that one was a crash,
this one is a seat that sounds wrong. #0395's screen neither caused nor cured it.
