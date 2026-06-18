---
id: 40
slug: lab-piano-roll-clips-final-notes-at-right-edge
severity: low
scope: lab/static
rules: []
disposition: implemented
blocked_by: []
---

# Lab piano-roll clips the final notes against the right edge (pair view)

## Repro

In the library widget, audition subject `full-C-3331` (seed 3331):

- Click **subject** — the subject line renders; every note is fully
  visible.
- Click **pair** — the subject and countersubject render together. The
  last notes of both voices sit flush against the right border of the
  roll and read as "falling off" the right-hand side.

The piece is 3 bars (`maxOff = 3`). Both voices have a note onset at
offset 2.75, duration 0.25, ending exactly at offset 3 = `maxOff`:

- subject (track 0): midi 55, end 3.0
- countersubject (track 1): midi 43, end 3.0

Live measurement of the rendered `fillRect` calls: rightmost note edge =
789 px = the canvas client width `W`; right margin = 0 px.

## Cause

`drawRoll` (tools/lab/static/index.html) maps the musical extent
`[0, maxOff]` onto the plot width with a **left gutter only and no right
margin**:

```js
const GUT = 34, PW = W - GUT;
const sx = o => o / maxOff * PW;     // maxOff -> full plot width
const x  = o => GUT + sx(o);
```

A note ending at `maxOff` therefore lands at `x = GUT + PW = W`, the
canvas's right pixel boundary. The roll is then rasterised at
`cv.width = W * devicePixelRatio` (truncated to an integer), and the
note's right edge is drawn to device-x `W * devicePixelRatio`, a
one-past-the-end column — so the final column of every note that ends at
`maxOff` is clipped, and even un-clipped the note is visually fused with
the border.

This is voice-agnostic, but it is conspicuous in **pair** view because
two full-width (~63 px) notes — one per voice — terminate at `maxOff`
simultaneously, one high and one low. In **subject only** just one short
upper note sits at the edge, so the defect is easy to miss. The extent
calculation already spans every note in `state.notes` (subject and
countersubject), so the countersubject is not the cause; the missing
right margin is.

## Resolution

`drawRoll` now reserves a right margin `RPAD = 12` symmetric in spirit
with the left gutter, mapping the musical extent onto `[GUT, W - RPAD]`:

```js
const GUT = 34, RPAD = 12, PW = W - GUT - RPAD;
```

Because note rectangles, bar lines and the playhead all derive their x
from `sx`/`x`, they inherit the margin; the octave guide lines now stop
at `W - RPAD` to match the plot rectangle. Every note now ends strictly
inside the canvas.

Verified live in the browser against the original repro (subject
`full-C-3331`, pair view): rightmost note edge moved from 789 px (= `W`,
0 px margin) to 777 px (12 px margin); zero notes at or beyond `W`; the
final subject and countersubject notes are fully drawn with visible
clearance. Subject-only view unchanged in appearance, as expected.

This is a rendering-layer (visualisation) fix only; it does not touch
generation, the realisation layer, or any `.note`/`.mid` output, so the
composition pipeline output is byte-for-byte unchanged.
