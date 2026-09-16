---
id: 410
slug: episode-dwell-ignores-the-voice-apex
severity: medium
disposition: open
scope: weave
rules: []
blocked_by: []
---

## Problem

The episode dwell tone is chosen anywhere in the dwell voice's PLANNING BAND, with no reference to the
register arch every entry honours, and with no continuity between copies beyond "nearest the previous
dwell". Two consequences, both audible:

1. **It can sit above the voice's own apex, and above the lead.** `weave_dwell.dwell_candidates(band=
   cx.bands[voice], ...)` reads the planning band; entries instead seat through `weave_place.seat_to_apex`
   against `cx.apex` (`weave_register.planned_apex`). On `flute_harpsichord` the harpsichord right hand's
   band ceiling is 84 while its arc apex is 78, so a dwell may land on C6 = 84 -- six semitones above the
   apex the arc planned for that voice, and above the flute, which is the lead.
2. **The dwell voice stops being a line.** Between copies the dwell jumps as far as the band allows:
   D4 -> C6 (22 semitones) into bar 17, A5 -> F3 (28) into bar 19, A3 -> B5 (26) into bar 20.

Bob, reading the score blind (2026-09-16): "the middle voice is not a voice ... at bar 17 beat 3 it
materialises on the highest note in the piece, far above the lead ... Mute it in bar 18 and you remove the
piece's top sound. That is not support." He fails it on recessive prominence for bars 17-22 and on direction.

This is the mirror of #0400, which fixed the band a bound hand plans in: with the low half of the keyboard's
union band gone, the dwell no longer sinks under the bass -- it floats to the ceiling instead. #0400's own
defect (the right hand pedalling under the left) is measurably gone; this one is the band's other end.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --consort flute_harpsichord --no-pdf --out output\sinfonia_fh_handband
```

Checker: 0 errors, 0 warnings (the crossing checks do not reach a distinct-body pair, and nothing bounds a
dwell to the apex). `.note`: track 1 holds C6 at bar 17 beat 3, B5/A5 through bars 18 and 20-22, while track 0
(the lead) runs below it; 6.25 whole-notes of the piece have the flute under the right hand, most of it dwell.

## Coverage

Every woven genre: the dwell law is shared by `weave_episode.episode_notes` and `weave_stretto.stretto_notes`.
The stepped wind trio hides it (its bands are narrow and its apexes near their ceilings); a consort whose
band is wider than its apex exposes it.

## Impact

The support voice becomes the top sounding line for up to a whole note at a time, above the voice carrying
the subject, and reads as filler rather than a line. The register arch the arc planner computes is not
honoured by the one voice that holds still.

## Fix sketch

Two candidates, to measure before choosing: (a) clamp `dwell_candidates` to the voice's planned apex, the
bound entries already respect (`planned_apex`), so the dwell cannot exceed the arc; (b) additionally bound
the step between consecutive dwells so the held voice stays a line. Needs an ear check: the dwell is also
what keeps the harmony sounding under a two-voice episode, so a clamp must not strand it below the texture.
