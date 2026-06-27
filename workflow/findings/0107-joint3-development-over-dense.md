---
id: 107
slug: joint3-development-over-dense
severity: medium
scope: src/episode (joint-3 development texture), src/composition_model (imitative)
rules: [D005, D009]
blocked_by: []
disposition: open
---

# The joint-3 development runs all three voices busy at once — no textural relief ("lifeless noodling")

## Repro / evidence

`sinfonia` C major, seed 42 (the byte-identity / audition piece). Per-voice
note counts per bar in the development, read off the engraved score:

```
bar | flute | oboe | bassoon
 14 |   8   |  9   |   5
 15 |   4   |  6   |   4
 16 |   4   |  7   |   6
 17 |   5   |  9   |   9     <- all three at near-max
 18 |   7   |  9   |   8     <- all three at near-max
 21 |   7   |  7   |   4
 22 |   3   |  5   |   4
 23 |   5   |  8   |   6
```

By bars 17-18 every voice is in continuous sixteenths (8-9 notes/bar) at
once — there is no voice resting, sustaining, or stepping back, so the
texture has no relief and no figure/ground. Operator ear (2026-06-27,
auditioning the oboe d'amore wind trio): "all 3 are too busy." This is the
"joint-3 lifeless noodling" steer recorded earlier (operator 2026-06-24:
three-voice coverage is technically correct but lifeless; *life = direction +
conversation — lead handoff, phrase goals, motivic exchange — not more correct
notes*).

**Not caused by the clarinet -> oboe d'amore swap.** The same piece composed
with the old clarinet middle voice has byte-identical per-voice note counts in
these bars (the swap moved the middle voice's register, not the rhythmic
density). So this is a pre-existing trait of the joint-3 development generator,
surfaced by a fresh audition — not a regression.

## What a fix requires

A textural budget the development computes per phrase (D005), so not every
voice fills every bar: relief is composed, not incidental. Candidates — a
voice rests or holds while another leads; figure/ground roles rotate by
phrase (D009, phrase_index-aware) rather than all voices running figuration
together; the contrapuntal-function model's filler/walking roles thin the
non-leading voices in dense spans. The goal is direction and conversation, not
fewer-but-still-uniform notes.

## Notes

Couples with [[0108-render-mix-lead-not-tracking-active-voice]]: the
over-density makes the wrong-voice lead more audible (the ducked-but-busier
voice still dominates). Fixing the lead alone will not clear the mud; the
density is the larger half.
