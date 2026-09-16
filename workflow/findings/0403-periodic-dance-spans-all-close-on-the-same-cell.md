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

**CORRECTED BY THE MEASUREMENT BELOW (2026-09-16).** The paragraph that follows was written before
step 1 ran. Its mechanics stand -- a per-span draw cannot move the closing PITCH -- but its
conclusion does not: the measurement shows the pitch replay is NOT the population's defect, so the
lever is not refuted. It is aimed at the right thing (the rhythm) for the wrong stated reason. Read
"Step 1 RESULT" before acting on it.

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

## Step 1: the measurement, its hazard, and its predictions (written BEFORE it runs)

**The question.** Within ONE Bach dance movement, does a phrase close repeat an earlier phrase close
note for note in both voices? That is precisely what the generated sarabande does at bars 7-8 / 18-19,
and it is the claim the fix rests on.

**Population.** The two-actuator barred movements of `canonical.db`, by corpus genre: 16 sarabandes,
18 gigues, 17 allemandes, 16 courantes, 10 bourrees, 4 gavottes (81). Movements whose corpus states no
usable metre carry NULL bar/beat and are excluded, named, as in #0389. There is no minuet in the
corpus, so the "a minuet keeps one identity" rationale cannot be checked against Bach at all.

**THE HAZARD, named before measuring.** A baroque dance is binary with literal repeats. If a movement's
notes are an EXPANDED performance, whole sections recur note for note and an "exact 2-bar repeat" count
would measure the repeat barlines, not the phrase closes -- it would come back near 100% and mean
nothing. So the measurement must first detect sectional repetition (the largest exact repeated block of
bars, both voices) and collapse each section to one copy, then measure within the collapsed movement.
The census must print, per movement, whether such a block was found and how long it was; if most
movements turn out to be expanded, that fact is the result and the rest is not interpretable.

**Measured, per movement, after collapsing:** every ordered pair of 2-bar windows, exact in BOTH voices
on pitch AND duration; the same for single bars; and the bar distance between any repeats found.

**Predictions.**
- P1 after collapsing, fewer than 20% of movements contain ANY exact 2-bar repeat in both voices.
- P2 the exact-repeat rate per movement is below 0.5; the generated sarabande's is 1 in a 19-bar body,
  so the current behaviour sits outside the corpus. If P1 and P2 both hold, the fault is confirmed as a
  real divergence and not a matter of taste.
- P3 where Bach does repeat two bars exactly, the two are separated by a multiple of 4 bars (a phrase
  or section boundary), not an arbitrary distance.
- P4 **the falsifier.** If Bach repeats phrase closes at a comparable or higher rate than the engine,
  the finding's premise is wrong: the replay would not be the defect, and what Bob heard would have to
  be attributed to something else in the piece (the bare octaves, or the absence of any other variety).
  That is a hard stop on the fix, not a detail.
- P5 predictions P1-P3 are two-sided by construction (a share, a rate, a distance), and P4 names what
  would refute the premise. This is written in reply to #0389's and #0377's lesson the same day: a
  prediction that cannot come out false measures nothing.

## Step 1 RESULT (2026-09-16): P4 FIRED -- the premise is refuted, and the defect is the mirror image

`output\f0403_measure\measure_phrase_close_repeats.py`. Bach: 82 two-actuator barred movements over
six dance genres, 23 excluded and named for stating no usable metre. Generated: ten sarabandes, Am,
seeds 1000-1009, all composing with 0 errors (21-43 bars).

**The hazard was real and was handled.** Section collapse fired on the BWV 806-811 suite movements
(48 -> 24 bars and similar) and on several gigues and courantes; the allemandes and most courantes
did not collapse at all, so those corpus files are not expanded performances. Without the collapse
the exact-repeat count would have measured the repeat barlines.

| | Bach (82) | generated (10) |
|---|---|---|
| movements with ANY exact 2-bar repeat | **51.2%** | 20.0% |
| exact repeats per movement (mean) | **11.35** | **0.20** |
| window pairs: exact | 0.63% | 0.04% |
| window pairs: rhythm_only | **2.62%** | **41.42%** |
| exact repeats at a multiple of 4 bars | 75.5% (703 of 931) | 0 of 2 |

- **P1 FAILED** (predicted under 20% of Bach movements; actual 51.2%).
- **P2 FAILED** (predicted under 0.5 exact repeats per movement; actual 11.35, a factor of ~23).
- **P3 HELD.** Bach's exact repeats are phrase-aligned: 75.5% at a multiple of 4 bars, with masses at
  8, 12, 16, 24, 32, 48 and 52. When he repeats two bars he repeats them structurally.
- **P4 FIRED, which is a hard stop on the premise.** Bach repeats exact 2-bar material roughly
  SIXTEEN TIMES more often per movement than the engine does. The engine does not over-repeat pitch
  material; it barely repeats it at all (0.20 per movement, 0.04% of pairs). **"A phrase close is
  replayed note for note" is not a divergence from Bach -- it is something Bach does far more.**
  Seed 1003, the piece this finding was filed from, is an outlier: 1 of the 10 sarabandes.

**The real divergence is the mirror image, and it is large.** `rhythm_only` -- both voices' attacks in
the same places across two bars, with different pitches -- is **41.42%** of the engine's window pairs
against Bach's **2.62%**, 2072 of 5003. It rose from 12.11% when only seed 1003 was measured, so it is
a population trait, not one piece. That is exactly what `build_spans` predicts: one `cadence_cell`,
one primary and one secondary statement cell, one rhythm plan, all drawn once per piece and stamped on
every span. The finding's TITLE is literally right -- every span closes on the same cell -- but the
cell is a RHYTHM, and the fault is rhythmic sameness, not a pitch replay.

**So the lever is re-aimed, not refuted.** A per-span planner draw of the variant moves
`cadence_rank`, `motif_rank`, `secondary_rank` and `rhythm_plan_rank` -- i.e. precisely the attack
placements that are 16x too uniform. The "Traced" section above is right that it cannot move the
closing PITCH; the measurement says it does not need to.

**Caveats, stated rather than buried.** (1) `rhythm_only` measures ATTACK PLACEMENT, not rhythmic
interest; a dance with few cells is expected to score high, which is the defect itself but makes the
raw share a blunt number. (2) The engine's 2 exact repeats are far too few to judge P3's alignment on
the generated side; nothing is concluded from "0 of 2". (3) Only the sarabande was generated; the
other dance genres share the periodic model but were not composed. (4) Bach's movements are longer
(19-169 bars against 21-43), which the pair shares normalise but which still leaves his pieces more
room for structural repetition.

**Next, before any code:** predict what a per-span variant draw does to `rhythm_only` (a two-sided
prediction: it must fall toward Bach's 2.62% without driving exact repeats to zero), then make it,
then re-measure with this same script. Step 3's octaves remain untraced.

## Why its own session

The operator ruled it its own session on 2026-09-15.
- **The fault is in the periodic renderer**, `PeriodicModel.build_spans` -> `render_gait`, not in the
  cadence #0393 changed.
- **It is byte-identical on both sides of #0393.**
- **It changes the melody** of every periodic dance that composes today, so it needs its own
  prediction and an ear verdict.
