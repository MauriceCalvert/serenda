---
id: 407
slug: toccata-close-bass-approach-runs-into-the-treble
severity: low
disposition: superseded
scope: cadence.cadence_gesture_render, planner.register_driver_step, close.close_append
rules: [D012]
blocked_by: []
---

# The toccata-prelude close's bass approach runs into the treble's register

(Filed as #0405 in the B1a log entry of 2026-09-16; renumbered #0407 on integration -- a parallel
session's #0405 landed on master first.)

Filed 2026-09-16 from the blind Bob reads of the toccata-prelude line (prelude break plan step B1a,
`toccata_prelude`), two of three seeds:

- C/2 bar 22: *"the left hand climbs a sixth into the right hand's register, strikes the same A4
  (beat 1.5), and runs down within a third of it: for half a bar there is one hand, not two … the
  cadence is squeezed into beats 2–3; the piece stops on a bare octave, C5 held six beats over a
  B–C–G flick, then a lone C3 for the last bar."*
- G/3 bar 22: *"the bass climbs to A3 and starts chattering in sixteenths; the hands close to a
  ninth … the cadential bass 3–2–1–7–1 is present but octave-flipped (B2→A3), so the step is
  inaudible."*

## Problem

The appended close (`close.close_append`) is a RETRIEVED Bach final seated by the S5 close handover:
`register_driver_step._stamp_close_handover` stamps the register frame's GATHER target onto the
retrieved final, and `cadence_gesture_render._octave_shift` centres the RESOLVING sonority (the last
chord) on it. On C/2 the frame's gather target for the bass is 47 (B2) and bar 23's final C3 sits
there — but the final's bass APPROACH in bar 22 (its own descending line, C4 A4 F4 E4 D4 C4 B3 C4 G3)
lies an octave above that anchor, under a treble that holds C5: the two hands meet at A4, and the
cadential step 3–2–1–7–1 is octave-flipped. Under the swap dialogue the pre-close bass is the
moving peer, higher than a leaping bass, so the same approach line reads as continuity; under the
leaping bass, whose strikes at bars 20–21 sit at D3–D4, the approach enters above the body's bass
and the treble's close register.

**Not toccata-specific after all (2026-09-16, later the same night):** Bob's blind read of `prelude`
Eb/5 (break plan A2–A5 state) names the same fusion at its close — *"24 the right hand falls into the
left hand's octave and both scrabble; 25 a tonic arpeggio, final chord on beat 3"* of a 3/4 bar. So
the approach line's register AND the final's beat placement in triple metre are the close engine's
own, under the swap dialogue too; scope widened accordingly. The leaping bass is correct to its plan (Chaz: every strike a root/third/fifth of its slot).

## Repro

```
compose.cmd --genre toccata_prelude --seed 2 --out output\f0405
```
Bar 22, track 1: `C4 A4 F4 E4 D4 C4 … C3`; track 0 holds C5 from beat 3. Same shape G/3 bar 22.

## Fix sketch

Measure first: over the motion slice, where does the final's bass approach sit relative to the
body's last bass bar and to the treble's close register (Bach's closes drop, they do not climb)?
Then either seat the WHOLE retrieved final (approach + resolution) so that its approach line stays
at or below the body's last bass bar, or centre the approach rather than the resolving sonority when
the resolution is a lone bass note an octave under it. Not a per-genre offset.

## Resolution -- SUPERSEDED by #0417 (operator ruling, 2026-09-21)

No code here. #0417 says it in its own text: *"Coordinate with #0407 (a retrieved final's bass
approach seated into the treble): the opposite symptom at the same seam, possibly the same missing
input -- the body's last bass register."*

They are one defect seen from two ends -- at the toccata-prelude's close the left hand climbs INTO
the right hand's register, and at the final cadence the bass DROPS up to an octave and a half into
its first note. Both are the retrieved final being seated without knowing where the body's bass
just was. Split across two sessions, the second would redo the first.

The symptom recorded here -- half a bar of the left hand sounding above the right at the close --
is a required test case for #0417's fix, not a separate repair. This file is kept verbatim in
archive/ and `FindingStore` still resolves `#407`.
