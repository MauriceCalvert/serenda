---
id: 403
slug: periodic-dance-spans-all-close-on-the-same-cell
severity: medium
disposition: wontfix
scope: theory.rhythm_enumerate, gait.gait_rhythm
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

## Step 2 is BOUNDED BEFORE IT IS BUILT (2026-09-21): a per-span draw can reach at most half

Step 1 re-aimed the lever at a per-span `GaitVariant` draw, and closed by asking for a
two-sided prediction of what it does to `rhythm_only`. That prediction can be made on paper
and then checked, and it is: **a per-span draw can only change what differs BETWEEN spans,
so it cannot touch a window pair whose two windows lie inside ONE span.**

`output/f0398_measure/measure_window_rhythm.py`, on this finding's own population -- the ten
sarabandes Am 1000-1009, composed on master, window pairs counted as step 1 counted them
(every ordered pair of 2-bar windows; `exact` when both voices agree on pitch AND duration
at the same bar-relative onsets, `rhythm_only` when the onsets and durations agree and the
pitches do not). Spans read from the `.trace`'s `L2g Gait bars A-B` lines; a pair is INSIDE
a span only when both windows lie wholly within one.

| | 2026-09-16 | 2026-09-21 |
|---|---|---|
| window pairs | 5003 | 6148 |
| exact | 0.04% | **0.08%** |
| rhythm_only | 41.42% | **51.43%** (3162 of 6148) |
| ...INSIDE one gait span | not measured | **1458 of 3162 (46.1%)** |
| ...across spans | not measured | 1704 of 3162 (53.9%) |

**Predictions, written before the run.** P1: `rhythm_only` reproduces step 1's 41.42% within
15 points -- **HELD** (51.43%, +10.0; the tree has moved through #0346, #0486, #0509, #0511
and #0519 since). P2: the within-span share is the MAJORITY, which would show the lever
cannot reach most of the defect -- **FAILED narrowly, 46.1%**. Its falsifier (under 25%,
meaning the per-span draw IS the right lever and should be built) **did not fire either**.

**So the answer is neither, and it is a bound.** The per-span draw can touch at most the
53.9% of rhythm_only pairs that cross a span boundary -- and only those where two spans
actually draw different ranks. Its ceiling is therefore about **51.4% -> 23.7%**, roughly
halving the figure, against Bach's 2.62%. It would leave the engine at some nine times his
rate and the finding would reopen. **Build it knowing that, or do not build it.**

**The root is one level deeper, and it is inside the span.** `gait_rhythm._phrase_rhythm`
arranges a PRIMARY and a SECONDARY cell across a span's bars by one rhythm plan, with the
cadence cell in the last bar. Two attack patterns for a whole span means every 2-bar window
inside that span re-uses them, and no per-span draw can change that, because the draw is per
span. The finding's TITLE remains literally right -- every span closes on the same cell --
but the cell vocabulary, not the variant, is what makes the piece rhythmically uniform.

**Bob says the same thing, blind, on an error-clean dance.** Read of bourree C/2003
(18 bars, 98 notes, 0 errors, 0 warnings) during the #0398 session, given the `.note` and
nothing else:

> *"It brakes every single bar. Two quick notes, a shorter one, then a long note that sits
> there until the barline. Twelve of eighteen bars do exactly this, in exactly the same
> place (bars 1-6, 10-15). Nothing crosses a barline. The piece accelerates and stops,
> eighteen times. This is a dance that never leaves the ground."*

He also named the verbatim replay this finding was filed for -- *"bars 13 and 14 are the
same bar twice over; bars 15-16 are bars 6-7 again. Six bars of material stretched over
eighteen"* -- and put the CELL first. His sentence is the spec, and it is about the bar cell
inside the span, not about the span sharing a variant with its neighbours.

**Still open, and deliberately not built here.** The work is a per-bar cell vocabulary
varying by phrase position (V001's own terms: `phrase_index`, `bar_idx`), which changes the
melody of every periodic dance and is a session's design. What this session banks is the
BOUND -- so the next one does not build the per-span draw and discover it reaches half --
and Bob's sentence naming the real target.

## Step 3 (2026-09-21): the root is TWO rules, one of them is not in this finding's scope, and an
## attempted fix REFUSED 20 of 80 pieces

Step 2 banked a bound and named the target: "a per-bar cell vocabulary varying by phrase position".
This step went after it, measured Bach's own dance bar first, built the change, and hit a hard stop
that identifies the real root. The scope line above is corrected as a result: neither
`composition_model.periodic` nor `gait.gait_span` can carry this.

### The measurement (`output/f0403_measure/measure_bar_attacks.py`)

Bach: 96 two-actuator barred dance movements of `canonical.db` over eight corpus dance genres,
3999 bars after step 1's section collapse (62 movements collapsed; the binary-repeat hazard is
handled the same way). The MELODY is the actuator of higher median pitch. Generated: 81 pieces,
4 periodic genres x 5 keys x 4 seeds, 1416 bars, composed on master.

| | Bach | generated (master) |
|---|---|---|
| **P1** bars with NO melody attack on the downbeat | **1110/3999 (27.8%)** | **0/1416 (0.0%)** |
| ... of those, a note SUSTAINS across the barline | 421/1110 (37.9%) | -- |
| wholly silent bars | 191/3999 (4.8%) | 0/1416 (0.0%) |
| **P2** pulse beats with no melody attack | **3084/9839 (31.3%)** | **203/3888 (5.2%)** |
| **P2b** 3/4 bars attacking EVERY pulse | **477/935 (51.0%)** | **600/696 (86.2%)** |
| **P2b** 4/4 bars attacking EVERY pulse | **420/891 (47.1%)** | **340/360 (94.4%)** |
| 3/4 bars attacking the downbeat | 702/935 (75.1%) | **696/696 (100.0%)** |
| **P3** distinct 3/4 bar attack patterns | **374** over 935 bars | **6** over 696 bars |
| ... commonest pattern's share (3/4) | 92/935 (9.8%) | 170/696 (24.4%) |
| ... top five (3/4) | 259/935 (27.7%) | **669/696 (96.1%)** |
| **P4** distinct patterns per movement | min 3 **median 16** max 51 (median 35 bars) | min 3 **median 4** max 6 (median 18 bars) |

Per genre, bars not attacking the downbeat: allemande 359/667 (53.8%), passepied 138/144 (95.8%),
**sarabande 197/568 (34.7%)**, courante 152/806 (18.9%), gigue 157/1027 (15.3%), gavotte 43/292
(14.7%), **bourree 57/419 (13.6%)**, polonaise 7/76 (9.2%).

**SIX distinct bar shapes across 696 bars of 3/4**, top five covering 96.1%. That is Bob's
sentence as a number: *"Twelve of eighteen bars do exactly this, in exactly the same place."*

### Predictions (`output/f0403_measure/PREDICTIONS.md`, written before the run)

- **E1 HELD exactly.** 0 of 1416 generated bars miss their downbeat, in all four genres. The
  construction is what does it, not the seed.
- **P1 HELD** (predicted 5-40%; 27.8%). Its falsifier -- under 5%, meaning Bach also closes every
  bar at the barline -- did not fire.
- **P2 HELD** (predicted 10-50%; 31.3%).
- **P3 FAILED, and its falsifier fired: Bach's dance bar HAS NO SPINE.** Predicted a commonest
  pattern covering 10-40%; per metre it covers **9.8% in 3/4 (92/935) and 9.4% in 4/4 (84/891)**,
  with the top five at 27.7% and 26.5% against a predicted 50%+. The commonest 3/4 bar is "strike
  all twelve semiquavers", under one bar in ten. **So the 2026-09-20 rule shape -- a spine plus a
  short partner list -- does not fit the dance bar's attack pattern, and a fix stated in that shape
  would be stating something Bach does not do.** (3/8 and 2/2 look spine-ish, 18.9% and 22.3%, but
  that is their coarser grain admitting fewer patterns, not a style.)
- **P4 HELD both sides** (Bach >= 8, generated <= 4): median 16 against median 4.

### The change that was built, and the hard stop that killed it

The root read off the code: `gait_rhythm._statement_candidates` keeps only cells passing
`_attacks_all_strong_beats` against `_strong_beat_offsets`, which is `is_pulse_onset` -- all three
beats of a 3/4 bar. `_phrase_rhythm` then draws BOTH the primary and the secondary cell from that
one all-treading pool, so its PRIMARY/SECONDARY contrast is 3 notes against 4.

The change, at the form and not on the surface: keep the primary pool exactly as it is (the dance's
tread) and draw the SECONDARY from a new SUSTAINING pool -- cells striking the downbeat and then
holding across a later pulse -- so `GAIT_RHYTHM_PLANS`, which is the form, decides which bars tread
and which sing over the tread. Safe by construction, and that part verified: the bass at each pulse
reads the SUSTAINING melody pitch (`gait_span._bass_beats` -> `_mel_pitch_at`, "the last event whose
onset is at or before *when*") and `gait_bass._gait_bass_candidates` admits only a consonant tone
under it, while a bar's chord does not change under a held note.

**Census, BEFORE: 78 of 80 error-clean** (bourree Dm/2003 and minuet Dm/2003 carry 1 error each,
pre-existing). **AFTER: 20 of 80 REFUSED** -- every bourree, all five keys and all four seeds --
on the new pool's own assert. **C5's falsifier fired, so the change was REVERTED**; the only thing
kept from it is two `# lawcheck: L028` justifications for pre-existing breaches in
`gait_rhythm.py` (proven pre-existing in a throwaway worktree at master, same 3 sites, exit 1).

### Why it refused, and the SECOND root

The sustaining pool is EMPTY in 4/4 and in 3/2, at every cell count measured:

| metre | cells at count (3,4) | treading | sustaining | at count (2,6) |
|---|---|---|---|---|
| 3/4 | 7 | 4 | **3** | 9 -> 5 / **4** |
| 4/4 | 11 | 11 | **0** | 23 -> 23 / **0** |
| 3/2 | 7 | 7 | **0** | 52 -> 52 / **0** |

The cause is `theory.rhythm_shape._check_grid_alignment`, and it is a SECOND, independent rule
nothing in this finding had looked at:

> *"Every note onset must fall on its own undotted grid, and no note may cross a bar boundary."*

A half note may therefore not begin on beat 2, so in 4/4 no cell of 2-6 notes can sound across the
half-bar; 3/2 is the same at its minims. 3/4 escapes only because a dotted crotchet may start on
the downbeat and cross beat 2.

**And its second clause is the other half of Bob's sentence, verbatim.** *"Nothing crosses a
barline"* is `if bar_pos + dur > bl: return False` -- not a dance rule, not a gait rule, but a
rule of the shared partition engine, in every metre and every genre.

### What this means for the finding, stated so the next session does not repeat it

1. **The scope was wrong and is corrected above.** `PeriodicModel.build_spans` and
   `gait_span.render_gait` are where the fault is SEEN; `gait_rhythm`'s pulse filter and
   `theory.rhythm_enumerate`'s grid rule are where it is MADE.
2. **`_attacks_all_strong_beats` is only half the root.** Relaxing it alone reaches 3/4 and cannot
   reach 4/4 or 3/2 -- and Bob's read, the spec, is of a 4/4 bourree. A fix that cannot touch the
   genre he judged is not a fix.
3. **The grid rule is shared, and that is the real cost.** `enumerate_rhythm_patterns` is the same
   partition engine the subject generator, the ground bass, the countersubject and the rhythm
   budget use (its own `_derive_zone_note_counts` docstring names four non-subject callers), so
   relaxing either clause perturbs subsystems this finding never named. That is the standing
   "implement the ruling, not its generalisation" hazard, and it is what makes this a session's
   design rather than an edit: the honest shape is a per-caller grid POLICY, so the dance may
   syncopate and tie over its barline while the subject engine keeps the rule it has today.
4. **Do NOT re-propose** a per-span variant draw (step 2 bounded it at 51.4% -> 23.7%), a widened
   `GAIT_MOTIF_COUNT_RANGE` (measured here: 4/4 goes 11 -> 23 cells and stays 0 sustaining), or a
   rule stated as a spine plus partners over the bar's attack pattern (P3 refutes the shape).

## Resolution -- wontfix: BOTH roots are dance-only, the "shared partition engine" claim was stale

Closed by the operator's 2026-09-21 shelving ruling (*"it's still generating hornpipes and
bourrees, tell it to stop that"*), as
`archive/0372-render-surface-opt-in-cannot-be-taken.md` closes. **No dance was composed to
close this.**

Step 3 corrected this finding's scope to TWO roots and said one of them was shared. Both were
re-checked here, and the shared one is not shared any more.

**Root 1, `gait.gait_rhythm` (`_attacks_all_strong_beats`, `_statement_candidates`,
`_phrase_rhythm`) -- dance-only.** `gait_rhythm` is imported only by `gait.gait_renderer`,
`gait.gait_span` and `gait.gait_dev_span`. `src/gait/` is entered from outside at five sites
and only ONE is a body path, `src/composition_model/periodic.py:52` -> `render_gait`, whose
only production caller is `periodic.py:353`. `periodic` is in `legal_forms` in
`data/taxonomy/legality.yaml` for exactly four occasions -- sarabande (line 149), minuet
(150), bourree (151), hornpipe (152); the other five `periodic` matches (lines 27, 32, 34,
35, 36) sit in the retired-occasion COMMENT block. All four are shelved dances.

**Root 2, `theory.rhythm_enumerate` / `theory.rhythm_shape._check_grid_alignment` -- ALSO
dance-only today. Step 3's reason for calling it shared is a STALE DOCSTRING.** Step 3 wrote:
*"`enumerate_rhythm_patterns` is the same partition engine the subject generator, the ground
bass, the countersubject and the rhythm budget use (its own `_derive_zone_note_counts`
docstring names four non-subject callers)"*. Measured on this branch:

- `enumerate_rhythm_patterns` has exactly ONE production caller module --
  `src/gait/gait_rhythm.py`, at lines 65 and 86 (the docstring's "gait_renderer_rhythm x2").
  Every other reference is in `tests/`.
- `_check_grid_alignment` has exactly one caller, `rhythm_enumerate.py:135`;
  `_derive_zone_note_counts` exactly one, `rhythm_enumerate.py:188`.
- The other two callers the docstring names **no longer exist**: `ground_bass_walk.py` was
  deleted on 2026-08-07 by `eef62753` (*"excise: delete the six genre-less Form families
  (D3)"*) and `rhythm_budget.py` on 2026-08-14 by `ea2e17f3` (*"delete FigurationModel and
  the budget figure family (T10)"*). `src/theory/rhythm_shape.py` was last touched on
  2026-08-01 (`d035c4603619a6a846cccfae477359f44e714a94`), i.e. BEFORE both deletions -- so
  its docstring has simply never been updated.
- The subject generator does not use this engine at all: nothing under
  `src/subject_generator/` imports `theory.rhythm_enumerate`.

So the "real cost" step 3 feared -- *"relaxing either clause perturbs subsystems this finding
never named"* -- does not exist. There are no other subsystems. The grid rule, including the
*"no note may cross a bar boundary"* clause that is the other half of Bob's sentence, is
reachable in production only through the gait, and therefore only from the four shelved
dances. **That is what makes this closable rather than a live design.**

**The corpus half, RE-MEASURED here rather than quoted** (`output/f0403_shelve/
measure_dance_bar_spine.py`, against `corpus/canonical.db` from the main checkout). Population:
the 114 barred two-actuator movements of the nine corpus dance genres (allemande 19, bourree
11, courante 17, gavotte 7, gigue 18, menuet 17, passepied 1, polonaise 3, sarabande 20); 1
movement excluded for a metre CHANGE. MELODY = the actuator of higher median pitch; a bar's
attack pattern = the distinct `beat` positions it strikes. **Deliberately WITHOUT step 1's
section collapse**: a collapse can only remove duplicated stretches, so this is an UPPER BOUND
on the commonest pattern's share, and the conclusion does not depend on reproducing a collapse
heuristic.

Predictions were written before the run (commonest 3/4 share 5-20%, falsifier at 40%+;
distinct 3/4 patterns >= 150; 4/4 commonest under 20%).

| metre | bars | distinct patterns | commonest | top five |
|---|---|---|---|---|
| 3/4 | 2119 | 348 | 330 (**15.6%**) | 36.3% |
| 4/4 | 1106 | 392 | 113 (**10.2%**) | 30.4% |
| 3/8 | 1414 | 177 | 344 (24.3%) | 60.9% |
| 2/2 | 587 | 121 | 137 (23.3%) | 45.1% |
| 3/2 | 262 | 86 | 16 (6.1%) | 23.7% |

**P3's result REPRODUCES: Bach's dance bar has no spine.** The falsifier did not fire -- even
without the collapse, and on a 3/4 population 2.3x larger than step 3's (2119 bars against
935, the corpus rebuild having added 35 menuets), the commonest 3/4 bar covers 15.6% and the
top five 36.3%. Step 3's collapsed figure was 9.8% / 27.7%; the difference is the collapse and
the larger population, and the shape is identical. **So the 2026-09-20 rule shape -- a spine
plus a short partner list -- still does not fit the dance bar's attack pattern.**

**Stated plainly, because it would be a false finish to blur it: this measurement refutes the
FIX SHAPE, not the remaining premise.** The engine's divergence is real and large -- 6
distinct 3/4 bar shapes over 696 bars with the top five at 96.1%, against Bach's 348 and
36.3%. What closes this finding is the SHELVING plus the reachability trace above, not the
corpus. If the dances are un-shelved the divergence is still there and still wants a per-bar
cell vocabulary varying by phrase position.

**Banked, and still do NOT re-propose:** a per-span `GaitVariant` draw (step 2 bounded it at
51.4% -> 23.7% of `rhythm_only`, roughly half the defect, against Bach's 2.62%); a widened
`GAIT_MOTIF_COUNT_RANGE` (4/4 goes 11 -> 23 cells and stays 0 sustaining); a rule stated as a
spine plus partners over the bar's attack pattern (refuted again above). And step 1's P4
stands: Bach repeats exact 2-bar material ~16x more per movement than the engine, so the
original "phrase closes replayed note for note" premise was already dead.

**Carried, not filed (no new finding without the operator):** `src/theory/rhythm_shape.py`'s
`_derive_zone_note_counts` docstring still names `ground_bass_walk` and `rhythm_budget` as
live callers thirteen months after they were deleted. It is left in place deliberately -- it
is the evidence this Resolution rests on, and rewriting it is an edit to a module no live
genre reaches. Anyone touching that module should correct it to name `gait_rhythm` x2 as the
only caller.
