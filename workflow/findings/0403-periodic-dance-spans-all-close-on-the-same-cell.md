---
id: 403
slug: periodic-dance-spans-all-close-on-the-same-cell
severity: medium
disposition: open
scope: composition_model.periodic, gait.gait_span
rules: [V001, D012]
blocked_by: []
---

# Every phrase span of a periodic dance closes on the same cell

Filed 2026-09-15 by operator ruling ("file it, own session"), from the #0393 Bob -> Chaz checkpoint
on sarabande Am/1003. Every fault below is byte-identical before and after #0393.

## Problem

Every phrase span of a periodic dance gets the same melody variant, so every span ends on the same
closing cell.

**The path (Chaz's trace in #0393).**
- `PeriodicModel.build_spans` (`composition_model/periodic.py`) draws ONE `GaitVariant` per piece:
  the motif, secondary, rhythm-plan and cadence-cell ranks, and the arch peak.
- It stamps that variant on EVERY figuration span. Its own comment says so: both axes are "stamped
  on EVERY span (a minuet keeps one identity)".
- `gait.gait_span.render_gait` renders each span's last bar from that variant's cadence cell
  (`gait_rhythm._phrase_rhythm`: the last bar is always `cadence_cell`).
- So the spans ending at bars 8 and 19 end with the same two bars.

**What the ear gets (Bob, blind).** Sarabande Am/1003 bars 18-19 replay bars 7-8 note for note, in
both voices. A minor closes at bar 19 and again at the final, bar 21.

**A question for the session, not a settled root.** The cadence cell is a RHYTHM. A note-for-note
replay means the pitch path repeats too. Candidates are the variant's arch peak through
`gait_span._melodic_anchors`, the span's harmonic frame, and the light bass. Trace which of these
carries the pitch identity before choosing a lever.

**The same piece, from the same gait span output** (`render_gait`, its melody over the light bass):
- consecutive octaves at bars 6-7, D4/D3 to E4/E3, both voices rising a step;
- a direct octave at bars 17-18, into E4/E3, the top voice by leap;
- bare octaves between the voices on 13 main beats (bars 1-19).

These octaves are warning-tier since the #0396 ruling, so the piece is error-clean. They are still
heard.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sarabande --home-key Am --seed 1003 --no-pdf --out <dir>
```

- In the `.note`, compare bars 7-8 with bars 18-19 in both voices.
- In the `.trace`, every `L2g Gait bars ...` line carries the same
  `[variant motif=.. cad=.. peak=..]`.

## Fix sketch

1. **Measure first.** Read the Bach periodic dances (`data/mined` first) for how one phrase's closing
   bars differ from another's within a movement.
2. **Separate identity from the close.** Keep the piece's one melodic identity, the design intent in
   `build_spans`, but stop it reaching the span close. The candidate lever is a per-span planner draw
   (A005, from `content_rng`) for whatever the trace shows carries the closing bars. Varying by
   phrase position is V001's own terms.
3. **Octaves: trace before touching.** Find which gait melody or light-bass seat produces the octaves
   at bars 6-7 and 17-18 before choosing any change. Do not adjust a seat to make them go away.

Related, not this finding: #0389, the gait bass ranked beat by beat (the re-struck bass Bob also
heard in this piece).

## Why its own session

The operator ruled it its own session on 2026-09-15.
- **The fault is in the periodic renderer**, `PeriodicModel.build_spans` -> `render_gait`, not in the
  cadence #0393 changed.
- **It is byte-identical on both sides of #0393.**
- **It changes the melody** of every periodic dance that composes today, so it needs its own
  prediction and an ear verdict.
