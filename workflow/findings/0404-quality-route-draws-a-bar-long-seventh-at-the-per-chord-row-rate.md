---
id: 404
slug: quality-route-draws-a-bar-long-seventh-at-the-per-chord-row-rate
severity: medium
disposition: open
scope: planner.quality_draw, planner.harmonic_planner_resolve, tools.mine_chord_quality
rules: [D018]
blocked_by: []
---

# The quality route draws a bar-long seventh at the per-chord-ROW rate

Filed 2026-09-16 from three blind Bob reads of the toccata-prelude line (prelude break plan step B1a,
`toccata_prelude` seeds 1–3), one complaint common to all three and not the new texture's own:

- C/2: *"every one of the 22 downbeats is a seventh chord — the cell always arpeggiates 3–5–7 over
  the bass root (Cmaj7, Bø7, G7, Dm7, E7 …). A plain tonic triad never falls on a strong beat;
  hence nothing lands."*
- G/3: *"the figure is always a triad a third above the bass root, so every half-bar is a seventh
  chord — Gmaj7 on the downbeat of a G-major prelude … A chain of sevenths, never a plain root
  triad: lush, un-baroque, and why nothing settles."*
- G/1: *"every bar outlines root–third–fifth over a root bass"* (the one seed whose cell does not
  reach the seventh).

The grid is the `prelude`'s own (the toccata line changes only the second voice), so this is a
`prelude` fault too.

## Problem

`planner/harmonic_planner_resolve._resolve_diatonic` draws each diatonic slot's quality with
`quality_draw.draw_quality(degree, mode, …, span=proto.end - proto.start)` from
`data/mined/_corpus/chord_quality.yaml`, whose rows are `P(quality | degree, mode)` **per chord
ROW of tHarmony** — 9,791 rows over the 96 preludes. On a device-schedule prelude every slot is a
bar (`body_max_root_run: 1`, one chord per bar, `slots_per_bar` 1 at every link), so the draw is
made once per BAR-long chord, and `MIN_SEVENTH_SPAN` (¾ of a whole note) never gates it in 4/4.

The mined row for the major tonic reads `major 0.45, dom7 0.26, major7 0.21` — a seventh on the
tonic in 47 % of its ROWS. In Bach those seventh rows are mostly SHORT: a passing V7 or a
suspended maj7 lasting a beat inside a bar whose governing chord is the triad. Applying the
per-row rate to a bar-long chord stamps the seventh on the whole bar; the figure's
`chord_snap_offsets` then lands the running cell on the seventh as a chord tone all bar long, so
the ear hears a maj7 or dom7 on the downbeat where Bach has a triad with a transient seventh.

## Repro

```
compose.cmd --genre prelude --seed 2 --out output\f0404          (or --genre toccata_prelude)
```
Read the `.mxl` chords band or `result.plan.harmonic_grid` slot qualities: count the bars whose
drawn quality is a seventh, and the opening bar's. Bob's reads above name them.

## Impact

Perceptual: the tonic never "lands" (three blind reads); the toccata line's fixed root-per-beat
bass makes it more audible than the dialogue did, but the prelude carries it too.

## Fix sketch (root, not symptom)

Mine the quality against the grain it is drawn at. Two candidate populations, one measurement to
decide: `P(quality | degree, mode, row span >= one bar)` (rows long enough to be a bar's chord —
if the seventh share on the tonic drops to Bach's bar-long rate, draw from that table on a bar
slot), or keep the per-row table and let a drawn seventh be a WITHIN-bar event (a second half-bar
slot carrying the seventh, which is the break plan's half-bar clock, step B3). Not a cap on
sevenths, not a per-degree veto (a knob).

## A SECOND consumer, not named above (2026-09-16)

This finding names the prelude and the toccata-prelude. Since `f836b351` there is another:
`composition_model/imitative.py` passes `quality_context(...)` when the brief sets the genre opt-in
`draw_chord_quality` (#0384, the invention in a minor key; no shipped genre sets it yet, so nothing
in the product changes until one does). Whichever population the regrain picks, it must be measured
against BOTH grains -- the prelude's one-chord-per-bar device schedule and the invention's ~61 slots
over 37 bars -- or the fix lands for one consumer and misses the other.

The invention shows the same defect from the other side. There `MIN_SEVENTH_SPAN` (3/4 of a whole
note) gates nearly every slot, so the per-row rate produces sevenths on only 5-10% of slots where
the mined rows read 26-59% per degree (#0384's P2 failure). One table, drawn at two grains, is
wrong in opposite directions: bar-long sevenths in the prelude, almost none in the invention. That
is the single root -- the table is not conditioned on the span it is drawn for -- and it argues for
the first candidate population (condition the mine on row span) over the second.

Also relevant to the ear evidence here: #0384's blind A/B of the invention draw had Bob pick the
PLAIN side on both pairs, and his stated reasons were texture faults in the drawn side (a two-beat
dropout, then four consecutive double octaves before the final entry), not chord colour. Two pairs,
medium confidence -- evidence, not a verdict.

## Operator ruling 2026-09-21

**MEASURE BY CHORD LENGTH.** Condition the mined chord-quality table on how long the chord lasts,
and draw a bar-long chord only from Bach's bar-long chords.

The root is named in the finding: we copy his RATE of seventh chords without noticing that his are
brief passing ones while ours last a whole bar. The same table is currently wrong in opposite
directions in two genres -- too many sevenths in the preludes, too few where the invention opts in
-- and only conditioning on duration fixes both.

REFUSED, so it is not re-proposed: pushing the seventh into the back half of the bar. It depends on
the half-bar clock, which is not built, so it would park this behind the prelude break plan.

Consequence, accepted: prelude and toccata-prelude chord colours change on most bars. Ear check
after, as verification.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
