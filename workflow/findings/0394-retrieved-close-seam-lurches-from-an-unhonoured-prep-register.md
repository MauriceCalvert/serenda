---
id: 394
slug: retrieved-close-seam-lurches-from-an-unhonoured-prep-register
severity: medium
disposition: implemented
scope: cadence.finals_geometry, cadence.cadence_gesture_render, planner.register_driver_step
rules: [L017]
blocked_by: []
---

## Problem

Surfaced 2026-09-15 by the #0346 Bob -> Chaz checkpoint on invention C/1000. Bob, **isolated** (the two
`.note` files and his rubric only), judged the redrawn close **BROKEN at bar 36 beat 1**. The treble
leaps from A3, at the bottom of its range, to C6 for one semiquaver and drops a seventh. It sounds like a
wrong octave, and the tritone over the bass F#3 is abandoned. Before #0346 the same seed drew a different
final (BWV 821) and closed without a break: a 15-semitone seam, then a trilled C5 over the dominant.

Three pre-existing layers meet with nothing tying them. #0346 only changed which final is drawn:

1. **The two-voice strata reduction splices Bach's voices.** The piece is two-voice, so its retrieved final
   (BWV 990, movement 844: a THREE-voice, 1/16 window) is reduced by `finals_geometry.strata_from_window`
   (`n=2`) to the top and bottom sounding pitch at each attack. The top stratum takes C6 and D5 from Bach's
   running middle voice (C6 D5 G4 C5 E4 ...) and then E5 D5 C5 from the upper voice, which enters a quaver
   later. The splice fabricates the C6-D5 drop and strands the C6/F#3 tritone, whose continuation was in
   the discarded middle stratum. The module docstring already says the strata reduction "jumps between
   voices wherever they cross or one rests"; the three-or-more-voice draw avoids it by reading actuator
   lines. The two-voice draw does not.
2. **The retrieved final is seated by its RESOLUTION only.** `cadence_gesture_render._octave_shift`
   centres the resolving sonority on the gather target that `register_driver_step._stamp_close_handover`
   stamps (`{0: 70, 1: 47}`). The gesture's peak is tested only against the instrument ceiling, and its
   ENTRY note against nothing.
3. **The body's dominant-prep zone is realised an octave under its register window.** The trace plans
   `R2 Register bar 34: v0=(72,69,75)` and realises `R3 Realized bar 34 v0: median 60 delta -12`; bar 35
   is the same. Bars 34-35 are byte-identical before and after #0346. No seam-leap law survives the
   physical `max_leap` excision (`c87fa7b3`), so the A3-C6 seam (27 semitones) passes unexamined.

## Repro

```
compose --genre invention --home-key C --seed 1000 --mechanical --no-pdf --out output\lab
```

`.note`: bar 35 beat 4.5 A3, then bar 36 beat 1 C6 (1/16), D5, E5, D5, C5. `.trace`: the `R2 Register` /
`R3 Realized` lines for bars 34-35. The source window: `data/cadences/bach_finals.json`, `bwv` 990,
`movement_id` 844, `voices` and `verticals`.

## Exposure

Measured 2026-09-16 (Analysis below): layer 1 reaches 44% of major 4/4 and 46% of minor 4/4 two-voice
seeds, and every major 2/4 prelude. Layer 3 is one invention C seed in eight. Layer 2 is not a defect.

## Why its own session

Which layer is wrong needs its own analysis before any fix:
- whether a two-voice close should read Bach's actuator lines (as the N-voice draw does), or refuse a
  window whose strata splice;
- whether the retrieved seat should weigh the gesture's entry as well as its resolution;
- whether the prep-zone episode should honour its register window, against the corpus register of the
  last body bar before Bach's finals.

It moves the close of every retrieved-final piece, so it is ear-gated.

## Analysis (2026-09-16) -- which layer is wrong

**Verdict.**
- **Layer 1 is wrong.** It is the root of the break.
- **Layer 2 is not wrong.**
- **Layer 3 is wrong, but not as stated.** The planned window is dark, and the real fault is a renderer
  anchor bug that fires rarely. Filed as **#0426**.
- **A fourth, unnamed layer is wrong.** The stored window is anchored to the final chord, not to a
  barline. Filed as **#0425**.

Probes: worktree `f0394-close-strata`, `output\f0394\analysis\` (each script states what it reads). That worktree
is pruned; every `output\f0394\...` path in this finding is kept verbatim in the main checkout at
`output\pruned_worktrees\f0394-close-strata\f0394\...`.

### Layer 1: the two-voice draw reads a sampled envelope, not voices

**Exposure.** The two-voice draw (grain 1/16, every genre's) can return **47 finals** over 10 (mode, metre)
pools.
- **27** come from windows of three or more actuators, and the n=2 strata **splice 12** of those: a
  stratum changes actuator mid-window.
- **7 of the 20** native two-actuator windows splice too, at crossings and where one voice rests.
- In the pools the shipped two-voice genres reach ({2/4, 3/4, 3/8, 4/4, 6/8} x both modes): 45 finals,
  26 from three or more voices, 11 of them spliced; 6 of 19 native windows spliced.

Share of seeds whose close is spliced (a uniform walk start per pool):

| pool | from 3+-voice windows | native 2-voice | total |
|---|---|---|---|
| major 4/4 | 32% | 12% | **44%** |
| minor 4/4 | 38% | 8% | **46%** |
| major 3/4 | 25% | 33% | **58%** |
| major 2/4 | 100% | - | **100%** (BWV 1087, prelude C/1000) |
| major 6/8, minor 3/8 | 33%, 25% | 0 | 33%, 25% |
| minor 3/4, major 3/8 | 0 | 0 | 0 |

**What a splice fabricates** is a leap between two of Bach's voices at the join:
- BWV 854 bass C#4, A4, F#3 (+8, -15);
- BWV 949 soprano C#5 to B3 (-14);
- BWV 816 (mvt 1412) soprano E5 to F#4 (-10);
- BWV 816 (mvt 508) bass G3 to E4 (+9);
- BWV 543 bass D3, G#4, B2 (+18, -21). This is #0406's G#4.
- BWV 990 (this piece): while the melody rests, the brisé accompaniment's C6 and D5 are read as the
  melody. The C6 to D5 drop is inside that accompaniment voice. What is fabricated is hearing it as the
  soprano.

It also **refuses Bach's own two-part closes**. BWV 778 (Invention 7), 832, 817, 937 and 649 fail the
walk only because the splice makes a leap over 24 or a unison run. BWV 778's strata bass reads C3,
D#5 (+27), C4 (-15). As Bach's two voices, every one of them passes.

**How the N-voice draw reads lines.** `entry["voices"]` is one line per actuator
(`finals_geometry.voice_lines`, sorted by median). `_monophonic_voices` drops keyboard hands.
`_reduce_to_n_voices` takes the highest median as soprano and the lowest as bass.
`_closes_rooted_triad` requires every voice sounding at the resolution.

**Can the two-voice draw do the same? Yes, but not by median.**
- **The N-voice rule at n=2 (median roles) is wrong for keyboard and organ sources.** In BWV 531 it
  reads a 3-note inner fragment as the soprano, and it changes 56% of major 4/4 seeds.
- **The grounded roles are the voices that LAND the close:** the actuator sounding the top pitch of the
  final sonority (soprano) and the one sounding its bottom (bass). These are exactly the notes the
  stored `final_pc_hi` / `final_pc_lo` describe. Each is read as its own outer line.
- **Properties over all 405 finals:**
  - identical to today's strata for every unspliced window (a stratum that never changes actuator IS that
    actuator's outer line);
  - 0 finals become illegal under the miner's checker;
  - no final the stored `hi_range` admits has a landing soprano wider than the bound. 15 landing
    sopranos are wider than their stored strata range, the widest reaching exactly 22
    (`CADENCE_RETRIEVAL_MAX_SOPRANO_RANGE_SEMITONES`).

**Refusing splicing windows instead is dominated.** It empties the major 2/4 pool (BWV 1087 is its only
final, and prelude C/1000 draws it) and major 12/8, so those preludes would throw (L030).

**What a voice reading must still refuse.**
- **A resolution sounded by one voice.** There is no pair to read. That is 18 finals, none reachable by a
  two-voice genre.
- **A pair that is not a pair for most of the window.** A landing voice can be silent at the window's
  start:
  - BWV 990/844: the melody enters at 1/8;
  - 916/1672: the bass enters at 1/16;
  - 639/613: the pedal enters at 7/8, which would leave a one-voice bar.

  **Two rules were weighed.**
  - Refusing every late entry keeps the strata frame's "never a dropped line". It also removes 990 and 916,
    whose late entries are an 8th and a 16th.
  - The existing distinctness contract ("a genuine multi-line clausula, not a monophonic slice", 0.6),
    judged on the two lines actually drawn, refuses only 639 (0.18). It keeps 990 (0.88) and 916.

  The design takes the second (Design below). No unspliced window trips either rule.

### Layer 2: the seat by resolution is consistent with Bach

Read from `canonical.db`, because `data/mined` holds no pre-window notes and its decorated S/A/T labels are
per-bar roles. The window is the miner's own; the voices are the landing voices.

- **Bach's outer voices enter his closing windows by small steps.** Over the 47 two-voice-drawable finals:
  - top voice, |last body note to first window note|: median 2, p90 7, p95 9, max 11;
  - bass: median 2, p95 8, max 10;
  - none is 12 or more.
- Over all 405 finals: top p95 10; 13 of 376 are 12 or more, 1 is 19 or more.
- Inside the window the entry sits near the resolution: |entry - resolution| median 4.5, p95 14.

So a body that arrives at the close register makes a Bach-like seam. Centring the resolution on the
mined gather target is the right rule. C/1000's +27 seam is the splice's C6 (7 above Bach's entering E5)
on top of a body realised an octave under its band (layer 3). **No change to `_octave_shift`.**

What is missing is a contract on the seam itself: nothing checks it since the `max_leap` excision. The
register ledger's gather bound lives only in the dark plan.

### Layer 3: the window is dark; the -12 is an anchor/bounds octave mismatch

**The window is dark.**
- On the imitative path, `run_register_plan` validates the script report-only (`[legacy]`), and no
  realizer reads it.
- The invention's R3 deltas already swing from -12 to +24 (bars 13-29 run +5 to +24).
- Its only imitative consumer is the close's gather target. "-12 against the window" breaks no contract.

**What fires.** Bars 34-35 are a dominant-prep episode (`EpisodeSpec`: lead v1, v0 band (61, 75),
`opening_octave` {0: 4, 1: 3}).
1. `render_repetition_frame._build_rep_frame` swaps roles for a prep rep so the pedal rides the bass.
   v0 now carries the skeleton's UPPER line, degree 1.
2. `_build_rep_slice` anchors that line on `opening_octave[0]` = 4. The planner chose that octave for the
   LOWER line's opening degree: 3, which is E4, in band.
3. `_pl_range_and_octave` finds C4 (60) one semitone under the band floor, re-anchors to octave 5, and
   measures the bounds there: [-6, +1] about C5, D4 to D5.
4. `_compute_pl_range` discards that octave. Its own docstring says a realising caller MUST anchor on it.
5. So the solo-solved pedal-path leader is bounded about C4, D3 to D4. It realises 57-65, median 60.

Read on the objects (`trace_rep_solve.py`): base_pos 28 (octave 4), pl [-6, 1], MIDI window [50..62].

**Exposure** (transform-loop reps, `prep_zone_survey.py`):
- invention C seeds 1000-1007: one seed, 1000, with all 4 prep reps 4-9 semitones under the band centre;
- duetto C seeds 1000-1008: no prep zone; 1 exchanged non-prep rep (1004, -9).

It is narrow, and it is not about the close: any rep that hands a skeleton line to the other voice can
hit it. **Filed as #0426** (own ear gate on the body register; it must not be confounded with this close
change).

### Layer 4 (new): the stored window is anchored to the final chord, not to a barline

`tools/bach_finals_window.actuated_window` takes `end = max(onset + duration)` and
`start = end - 2 bars`. `sounding_rows` restores a doubtful final-chord note to `last_onset + bar`. So
wherever the last onset is not a downbeat, the window starts off the corpus barline.

**Measured on `canonical.db`:** 179 of 405 windows (21 of the 47 two-voice-drawable) begin off the barline.

**BWV 990/844 has phase 7/8**, which accounts for the other half of Bob's verdict:
- Bach's downbeat melody E5 lands on our beat 1.5;
- his tonic arrival (beat 3) lands on our beat 3.5;
- his final bass restrike lands on our downbeat.

That is "each note a quaver late, the tonic off the beat, the last downbeat bass alone". The #0346
checkpoint put it down to Bach's own timing plus #0352.

BWV 543/1250 has phase 1/2, a candidate root of #0406's grid disagreement. BWV 821/1436, C/1000's previous
close, has phase 3/4.

**Filed as #0425.** It is a vocabulary re-mine for every retrieved close at every voice count.

## Design (2026-09-16) -- layer 1 only

**What the goal requires that this design does not address.** Two of the four seam causes stay open:
- the body register (#0426);
- the window phase (#0425).

So C/1000's close keeps a large treble seam and a quaver-late entrance. This change removes only the
fabricated voice.

**The design.**
1. `finals_geometry.landing_voice_lines(voices)`: the soprano is the voice sounding the top of the final
   sonority, and the bass the voice sounding its bottom. Each is read as its own outer stratum. It returns
   None for a one-voice resolution.
2. `cadence_retrieval._draw_outer_frame` walks with that reading. It passes over a None reading, as it
   passes over an unstampable final, and a pair whose drawn distinctness is under
   `CADENCE_RETRIEVAL_MIN_DISTINCTNESS`.
   - That is the existing "genuine multi-line clausula, not a monophonic slice" filter, judged on the two
     lines actually drawn: over the window's attacks, each line sounding from its first onset.
   - For every unspliced final it equals the stored descriptor (checked on all 405), so no unspliced
     verdict can change.
   - It refuses BWV 639's one-voice bar (0.18), and it keeps BWV 990 (0.88) and 916, whose voices enter a
     16th or an 8th late.
3. **Not refused:** crossings and unisons. Bach writes both in two voices; they are warnings by operator
   ruling 2026-08-28.
4. **Unchanged:**
   - `_appropriate` and its stored descriptors;
   - the miner and `bach_finals.json`. Its legality gate and `hi_range` stay on the outer strata, a
     conservative superset: 0 finals are illegal under the landing reading, and none is wider than the
     bound. Re-judging the vocabulary on the landing voices belongs to #0425's re-mine;
   - `_octave_shift`;
   - the N-voice draw.

**Reach**, as the share of walk starts per pool whose close changes:

| pool | new final | same final, new lines | unchanged |
|---|---|---|---|
| major 4/4 | 16% | 28% | 56% |
| minor 4/4 | 23% | 23% | 54% |
| major 3/4 | 8% | 58% | 33% |
| major 2/4 | 0 | 100% | 0 |
| major 6/8 | 0 | 33% | 67% |
| minor 3/8 | 0 | 25% | 75% |
| minor 3/4, major 3/8 | 0 | 0 | 100% |

Six finals become drawable because the splice was what refused them: 778, 817, 649, 794, 832 and 937.

**Provably unreached:**
- every three-voice close (sinfonia, the three-voice canon_engine genres);
- every template final (bourree, minuet, hornpipe, sarabande, prelude_arch);
- canon;
- every two-voice seed whose walk lands on an unspliced final.

The two-voice canon_engine genres (canon_contrary, canon_fifth, canon_third) share the 4/4 pools. They are
collateral, and not composed: canons are closed.

## Prediction (2026-09-16, written before the build)

Computed per piece by rendering the designed draw through the real `render_retrieved` with the baseline
plan's own gather target and scoring (`output\f0394\analysis\predict_close.py`,
`predictions_v3.txt`). Baseline: this branch at `0a62339d`, composed before any code change
(`output\f0394\A`); `--mechanical --no-pdf`.

**Body.**
- **Bars before the close are byte-identical.** Exception: the episode that ends an invention or duetto
  body reads the close's first pitch per voice as its `departure` register, and its first common vertical
  as `next_seam`. Where those change it may re-voice (listed), and nothing earlier can.
- **A prelude has no episode**, so its body is byte-identical whatever the close.

**Errors.** All closes are diatonic after transposition, and the miner's checker passes every landing pair.
Predicted: 0 errors on every error-clean baseline piece; Am/1003 from 2 errors to 1.

| piece | baseline | predicted |
|---|---|---|
| invention C/1000 | BWV 990; treble C6 D5 E5 D5 C5 | BWV 990; bar 36 treble **rests to beat 1.5**, then E5 D5 C5 (C6 and D5 gone); bass identical. Bars 34-35 may re-voice (`departure` v0 84 to 76) |
| invention C/1001 | BWV 949; treble F5 E5 D4 E4 F4 B4 C5 (E5 to D4, -14, the splice) | **BWV 937** (a newly drawable final takes this seed's walk): treble rests to beat 1.5, then G4 A4 F4 D4 G4 C5 over bass E3 C4 B3 C4 ... C3. Bars 34-35 may re-voice |
| invention C/1006 | BWV 854 | **BWV 832**: E5 D5 C5 C5, C6 down to C5 over G2 C3. Bars 39-40 may re-voice |
| invention C/1013 | BWV 816 (mvt 1412) | **BWV 794**: treble D4 C4 B3 C4 ... over bass E3 A3 G3 F3 ... C2. Bars 37-38 may re-voice |
| duetto C/1006 | BWV 854 | **BWV 832**, floor seat (no frame): E4 D4 C4 C4, C5 down to C4 over G1 C2. Bars 48-49 may re-voice |
| prelude C/1000 (2/4) | BWV 1087; bar 21 A4 E5 D5 C5 | BWV 1087; bar 21 **A4 C5 B4 A4**; rest byte-identical |
| prelude C/1001 (3/4) | BWV 916; bass E4 C4 B3 ... | BWV 916; bass **rests the first 16th**, then C4 B3 ...; rest byte-identical |
| prelude C/1002 (4/4) | BWV 816 (mvt 508) | **BWV 649**: the lines cross and meet on a C4 unison (voice_crossing / voice_unison warnings, not errors); rest byte-identical |
| invention Am/1003 (#0406) | BWV 543; 2 errors | BWV 543; bar 35 bass G#4 gone, D3 held 3/16; **1 error** left (the G#2, beat 2.5); body identical |
| invention C/1003, prelude C/1004 | unspliced 531, 972 | byte-identical `.note` |
| sinfonia Am/1000, bourree D/1000 | N-voice / template | byte-identical `.note` |

## Confirmation (2026-09-16) -- every prediction held

One compose per piece, `--mechanical --no-pdf`: A in `output\f0394\A` (this branch at `0a62339d`, before any
code change), B in `output\f0394\B`. Every close was checked note for note against the prediction
(`analysis\compare_ab.py`, `confirmation.txt`).

| piece | differing bars | close vs prediction | errors A -> B | warnings A -> B |
|---|---|---|---|---|
| invention C/1000 | 36 only (the last episode did not re-voice) | exact | 0 -> 0 | 1 -> 1 |
| invention C/1001 | 34-37 (episode re-voiced, as allowed) | exact (BWV 937) | 0 -> 0 | 2 -> 3 (a parallel octave in Bach's own BWV 937) |
| invention C/1006 | 39-42 (episode re-voiced) | exact (BWV 832) | 0 -> 0 | 4 -> 4 |
| invention C/1013 | 37-40 (episode re-voiced) | exact (BWV 794) | 0 -> 0 | 1 -> 1 |
| duetto C/1006 | 49-51 (episode bar 49 re-voiced) | exact (BWV 832) | 0 -> 0 | 0 -> 0 |
| prelude C/1000 | 21 only | exact | 0 -> 0 | 0 -> 0 |
| prelude C/1001 | 40 only | exact | 0 -> 0 | 1 -> 1 |
| prelude C/1002 | 21-22 | exact (BWV 649) | 0 -> 0 | 0 -> 3 voice_crossing (predicted warnings) |
| invention Am/1003 | 35 only | exact | **2 -> 1** (the G#4 error gone; the G#2 stays) | 3 -> 3 |
| invention C/1003, prelude C/1004, sinfonia Am/1000, bourree D/1000 | none | - | unchanged | `.note` AND `.mid` byte-identical |

**Gate.**
- Targeted tests: **187 passed**. The files run were `cadence_finals_geometry_test`, `cadence_retrieval_test`,
  `cadence_harmonic_rhythm_test`, `cadence_final_draw_test`, `close_handover_register_test` and
  `bach_finals_window_test`. They include new fixtures that must reject:
  - the top stratum splicing a resting soprano;
  - a one-voice resolution;
  - a pair silent for most of the window.

  Two vocabulary contracts are new: the landing voices equal the strata, with the stored
  distinctness, on all 211 unspliced finals; and an appropriate spliced final exists.
- `lawcheck --new-only` clean.
- M008 measured directly: `finals_geometry.py` 66 statements, `cadence_retrieval.py` 76,
  `cadence_retrieval_voices.py` 69; largest new function `landing_voice_lines` 11.
- `validate.py` OK.
- `tools/finals_sampler.py` had been broken since `3fc25b3f` (it called removed helpers). It now reads the
  draw's own lines; smoke-run to `output\f0394\sampler_smoke`.

## Bob -> Chaz (invention C/1000, A vs B)

**Bob, isolated** (the rubric and the two `.note` files under neutral names, key in
`output\f0394\bob_key_invention_C_1000.txt`). He **prefers the branch**.
- **Baseline:** the last bar "opens with a blunder". The treble jumps from A3 to a lone high C6 (27
  semitones), which falls a seventh with the C unresolved.
- **Branch: "ends convincingly: yes, just".** The treble rests for an eighth, then walks E-D-C down to C.
  The costs are a thin last downbeat, the home note on a weak half-beat, and no leading tone.
- **Shared bars 34-35 are "a false start".** The treble drops more than an octave from bar 33 and huddles
  over a G struck once for eight beats. Bar 36 then prepares the dominant again from scratch.
- Shared body faults: clockwork entries every third bar; struck minor ninths and major sevenths at the
  entries; a bass leaving its register at bar 15.

**Chaz.**
1. **Baseline bar 36 beat 1** is the n=2 top stratum sampling BWV 990's brisé actuator at window attacks 0
   and 1/16, where the landing soprano has no note (layer 1). **Fixed** by
   `finals_geometry.landing_voice_lines`; the branch's two missing notes are exactly those.
2. **Branch: thin downbeat, home note off the beat, bass-alone final downbeat.** The stored window starts
   at phase 7/8 (`tools/bach_finals_window.actuated_window`, `end` = last onset + 1 bar), so Bach's
   downbeat sits at our beat 1.5 and his arrival at beat 3.5. **#0425**, not this change.
3. **Bars 34-35.**
   - The treble register is **#0426**: `render_repetition_frame._build_rep_frame`'s prep swap, plus
     `_build_rep_slice` anchoring on `opening_octave[0]` while `_pl_range_and_octave` measured the bounds
     an octave higher.
   - The once-struck pedal is `render_repetition_solve._prep_pedal_win`.
   - "Prepares the dominant again" is plan-level. `harmonic_planner_dominant` stamps V/V then V on the two
     body bars before every retrieved final (`unified_close.md` §3.3, S4.5), and BWV 990's window opens
     on its own V/V (F#3). The body's preparation and Bach's are laid end to end. That belongs to the
     close lead-in design (#0386), and is recorded here, not fixed.
4. **Shared body faults** are byte-identical on both sides and upstream of the close. They are the same
   list the #0346 checkpoint recorded; outside this change.

## Ear gate (2026-09-16) -- NOT merged

**Blind A/B delivered** to `d:\downloads\serenda\f0394_close_ab\`: five pairs of mechanical `.mid`
(every part GM harpsichord) with their `.note`, random names, and `pairs.txt`.
- The pieces are invention C/1000, C/1001, C/1006 and C/1013, and prelude C/1002.
- The key is the worktree's `output\f0394\ab_key.txt`.
- Pieces left out: prelude C/1000 and C/1001 (1-3 note diffs), duetto C/1006 (a sample, not needed for
  the ear), and Am/1003 (an error remains, E010).

**Questions for the operator**, beyond the ear:
1. **The distinctness pass-over.** A drawn pair must be distinct at 60% of the window's attacks. It
   refuses BWV 639's one-voice bar and keeps BWV 990 and 916, whose landing voice enters an 8th or a 16th
   late.
   - The alternative is to refuse any late-entering landing voice: the strata frame's "never a dropped
     line". That also removes BWV 990 (C/1000 redraws BWV 531, whose seat is raised an octave to a C6
     entry) and 916 (2 of 12 major 3/4 prelude seeds).
2. **Crossings.** Crossings of Bach's two voices now reach two-voice closes (BWV 649 on prelude C/1002)
   as warnings, per the 2026-08-28 ruling.

## Resolution

**Landed on principle, 2026-09-16, by operator ruling.** The blind A/B was inconclusive: "they are all
good, I can't say better or worse". Offered landing on principle, he chose it. The principle:
- the two-voice close now reads Bach's own two landing lines, instead of stitching a line from two of his
  voices;
- the isolated Bob preferred the branch on C/1000, where the baseline's bar-36 downbeat is "a blunder";
- the splice half of #0406 is settled (Am/1003: 2 errors -> 1).

**Rulings as landed:**
1. The distinctness pass-over stands as built. BWV 990 and 916 stay in the two-voice draw; the
   late-entry refusal was not taken. BWV 990's late-sounding close is #0425's window alignment, not
   a reason to drop the final.
2. Crossings of Bach's own voices reach two-voice closes as warnings (the 2026-08-28 ruling).

**Left open, filed with this change:**
- #0425: the stored window is cut from the final chord, not a barline.
- #0426: an episode rep anchors a swapped line an octave off its bounds, the real layer 3.
- #0406: keeps its remaining error, blocked by #0425.

The doubled dominant preparation Chaz named before the close is recorded in #0386 (update 2026-09-16).
