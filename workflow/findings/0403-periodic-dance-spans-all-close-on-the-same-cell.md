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
**ANSWERED 2026-09-16 -- see "Traced" below. It is NOT the variant, and that refutes the lever this
finding proposes in step 2.**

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

## Traced (2026-09-16), on master `58cea384` -- the pitch identity is NOT the variant

Reproduced: sarabande Am/1003 composes clean (21 bars, 111 notes, 0 errors, 0 warnings), so this is
a purely perceptual fault. The replay is exact in both voices, read off the `.note`:

| | melody | bass |
|---|---|---|
| bar 7 / bar 18 | E4, F#4, G#4, B4 (1/4, 1/8, 1/8, 1/4) | E3 (1/2), E3 (1/4) |
| bar 8 / bar 19 | A4, G4, A4 (1/4, 1/4, 1/4) | A3 (1/2), C4 (1/4) |

The trace shows three gait spans -- bars 1-8, 9-9, 11-19 -- every one stamped
`[variant motif=577 cad=33 peak=2/5@4]`.

**The rhythm half IS the variant.** `_phrase_rhythm` writes `cadence_cell` into the last bar of every
span, and that cell is `_cadence_candidates(...)[variant.cadence_rank % len(...)]` -- drawn once per
piece. Every span's final bar therefore carries the same rhythm by construction.

**The pitch half is NOT the variant, and this is the finding's open question answered.**
`_melodic_anchors` sets bar *i*'s anchor to the chord tone nearest
`mel_base[i] + _arch_offset(i, n, peak_fraction, peak_steps)`. At the last bar, `i = n - 1`, so
`_arch_offset` takes its else-branch and computes `frac = Fraction(n - 1 - i, n - 1 - peak)`, which
is `Fraction(0, ...)` -- **zero for every `peak_fraction` and every `peak_steps`**. The closing
anchor is therefore just the chord tone nearest `mel_base[last]`, and `mel_base` comes from
`voice_base_pos` on that bar's grid slot. Both closes are Am cadential bars with the same slot, so
they get the same base, the same anchor, and the same walk. The arch is *designed* to return to its
base at the cadence ("a tune rises and returns"); the replay is that design meeting two phrases that
close in the same key.

**The two spans are DIFFERENT LENGTHS -- 8 bars and 9 bars -- and still close identically.** That is
what rules out a coincidence of equal *n* and shows the identity is structural. Their penultimate
bars coincide by arithmetic rather than design: with `peak=2/5@4`, span 1 gives
`peak = round(7 x 2/5) = 3` and `round(4 x 1/4) = 1`, span 3 gives `peak = round(8 x 2/5) = 3` and
`round(4 x 1/5) = 1` -- both one step above base.

**So step 2's lever is refuted for the half that matters.** A per-span `GaitVariant` draw changes
`cadence_rank`, hence the closing bar's RHYTHM. It cannot move the closing PITCH at all, because the
arch endpoint is variant-independent by construction. Drawing the variant per span would leave bars 8
and 19 on the same anchor pitch with a different note-count -- still a replay to the ear, and the
finding would reopen. A pitch lever has to act on the arch's ENDPOINT (letting a span close on a
different chord tone of the same harmony), or on the cadential harmonic frame, or the project has to
decide that two phrases closing in one key SHOULD share pitch material -- which is exactly what step
1's corpus measurement is for.

**Step 1 has no mined table to read.** `data/mined` covers canons, inventions, preludes,
motion-preludes and sinfonias; the only shared close table is `_corpus/close_shape.yaml`, which is
about the FINAL close (a length CDF over 433 movements, plus a dominant-interval table over the 68
two-voice closes). Nothing measures how two PHRASE closes differ within one dance, so step 1 must
read `canonical.db` directly, the way #0389 did.

**A small D003 gap, noticed in passing:** the `L2g Gait` trace line prints `motif`, `cad` and `peak`
but not `secondary_rank` or `rhythm_plan_rank`, so which rhythm plan produced the penultimate bars
cannot be read from the trace. Not guessed here.

**Not traced:** the octaves of step 3 (bars 6-7, 17-18, and the 13 bare octaves) are untouched.

## Why its own session

The operator ruled it its own session on 2026-09-15.
- **The fault is in the periodic renderer**, `PeriodicModel.build_spans` -> `render_gait`, not in the
  cadence #0393 changed.
- **It is byte-identical on both sides of #0393.**
- **It changes the melody** of every periodic dance that composes today, so it needs its own
  prediction and an ear verdict.
