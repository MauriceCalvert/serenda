---
id: 0316
slug: retrieved-final-register-seam-blind-octave-shift
severity: medium
disposition: open
scope: src/cadence/cadence_gesture_render.py
rules: [D010]
blocked_by: []
---

# The retrieved-final octave seat is blind to the preceding voice's register

`cadence_gesture_render.render_retrieved` seats a retrieved Bach final by anchoring the
gesture's LOWEST note (across both voices) to the bass instrument's floor
(`_octave_shift`, cadence_gesture_render.py:32) -- "so nothing sinks below the compass
while the spacing is preserved." That anchors the gesture in absolute register with no
reference to where the running texture HANDS OFF into it. When the retrieved gesture's
top line opens well below the running soprano's last note, the join is a plummet the
checker flags as a `physical_leap`.

## Repro

```bash
python tools/compose.py --genre invention --home-key Am --seed 1004 --bars 30 --tempo 80 --out d:/downloads/serenda/am1004
```

Trace / `.note`, bar 29 (movement offset 28.x; 1-bar anacrusis):

```
28: [error] physical_leap (soprano) -- leap B4 -> D2 = 33 semitones exceeds the instrument's physical ceiling of 24
```

The running upper voice ends on **B4** (offset 27.81); the retrieved final's HI line opens
on **D2** (offset 28.0) -- a 33-semitone drop across the seam. The gesture itself is a real,
appropriate, grid-clean Bach final (its own internal soprano ambit is bounded by
`CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES`); the defect is the JOIN, not the gesture.

## Root cause

`_octave_shift` chooses the whole-gesture shift purely from `min(gesture notes) -> bass
floor`. The preceding voices' register at `spec.bar - spec.bars` is never consulted, so the
retrieved gesture can seat an octave (or more) away from the line it continues. A retrieved
gesture whose top line dips low relative to its own close (the docstring's own stated case)
is exactly the one that seams badly against a soprano that was up high.

## Direction (analyse first; corpus-grounded, ear-gated)

Seat the gesture so its TOP line joins the preceding upper voice by step/small leap, while
still keeping the bass on a grounded low tonic within compass -- i.e. choose the octave
shift from the SEAM (the outgoing soprano's register and the gesture's opening top note),
not from the gesture minimum alone, then verify the bass floor is still respected (and drop
by whole octaves only if it is breached, as the deceptive-6 fit already does). This is a
register-continuity constraint at the retrieved-cadence boundary. Predict against a working
join and audition -- the seat is a musical choice, not just a checker pacifier.

## Provenance

Surfaced 2026-08-22 during the Am seed-1004 crash fix (finding 0314 UPDATE (3),
`s/0314b-figure`). PRE-EXISTING and independent of that fix (the grid-stampability skip
changes WHICH grid-clean final is drawn, not how any final is octave-seated); the same seam
leap can occur for any retrieved final whose top line opens far from the running soprano.
One of the ambient `physical_leap` / register faults the running-invention error-drive
(finding 0314 Task 3) will keep meeting until the seat is register-aware.
