---
id: 402
slug: minor-tenth-close-leaves-the-leading-tone-by-leap
severity: medium
disposition: implemented
scope: cadence templates (data/cadences/templates.yaml, final_neighbour / final_ninth tenth voicing)
rules: [D012, R014, D010]
blocked_by: []
---

# The minor tenth close leaves its leading tone by a leap

Filed 2026-09-15 by operator ruling ("file it, own session"), from the #0393 Bob -> Chaz checkpoint
on sarabande Am/1003.

## Problem

In every minor tenth close, the soprano leaves its leading tone 7 by a LEAP up to the third 3. It
does not resolve to the tonic.

- **Under a minor third** the leap is a diminished fourth (A minor: G#4 -> C5).
- **Under a Picardy major third** it is a perfect fourth (G#4 -> C#5).

**Where it comes from.**
- `final_family.yaml` `land_3` draws the tenth close (`close: tenth`) on the `final_neighbour`
  template, whose soprano is 1-7-1.
- `cadence_render_pipeline._substitute_degrees_octaves` replaces an IAC's final soprano degree with
  3. So the degree-7 note is always followed by a leap to degree 3.
- `final_ninth`, the other `land_3` template, reaches its 3 from 5. It is in scope as the tenth
  close's other voicing, not as a second carrier of the leap.

**Exposure.**
- **4/4 already did this.** Bourrée Am/1003 sounds G#4 -> C5 identically before and after #0393.
- **#0393 brings it to triple metres.** The grid's dominant now starts on the template bass's degree-5
  onset, so the triple-metre tenth closes spell the raised 7 too. Replaying the minor `authentic`
  final draw over seeds 1000-1999: 84 of 1000 minor dance draws carry the diminished fourth (the tenth
  with a minor third), and 98 of 1000 the Picardy perfect fourth.
- Before #0393 those triple-metre closes had no leading tone at all, which was #0393's defect.

**Not flagged.** The checker reports 0 errors, and no rule reads a melodic diminished interval.
D012 requires leading-tone resolution at an authentic cadence; R014 ranks a diminished leap as an
ugly melodic interval.

## Repro

After #0393:

```
.venv\Scripts\python.exe tools\compose.py --genre sarabande --home-key Am --seed 1003 --no-pdf --out <dir>
```

- **Sarabande Am/1003** (minor tenth): the soprano's G#4 at bar 20 beat 2, over E2, leaps a
  diminished fourth to C5 over A2 at bar 21 (bass D2 E2 at bar 20).
- **Sarabande Am/1022** (Picardy tenth): bar 23 G#4 -> bar 24 C#5, a perfect fourth.
- **Bourrée Am/1003** (4/4 minor tenth): the final tenth close sounds G#4 -> C5, unchanged by #0393.

## Fix sketch

1. **Measure first** how Bach's two-voice tenth finals approach the tonic third. Read `data/mined`
   first, `canonical.db` only as the fallback. Establish which soprano lines reach 3 over the bass's
   5 -> 1, and whether the 7 resolves to 1 before the third arrives.
2. **Fix the template at source**, not the checker (D010: generators prevent, guards detect). That
   means the tenth voicing of `final_neighbour` / `final_ninth` in `data/cadences/templates.yaml`,
   together with the IAC substitution that turns 1-7-1 into 1-7-3.
3. **Respect the constraint already recorded** in the `land_3` comment in `final_family.yaml`: a
   bespoke 1-2-3 soprano parallels the bass 4 -> 5 in fifths, and `cadenza_composta` throws an
   unprepared dissonance as a suspension-less final.

## Why its own session

The operator ruled it its own session on 2026-09-15.
- **It needs a corpus measurement before any design.**
- **It changes the final soprano line** of every tenth close drawn from the template, in every metre.
- **It is outside #0393's scope.** #0393 only moved the harmonic rhythm; this is the `land_3` soprano
  clausula's own design.

---

## Step 1 — predictions, written BEFORE the measurement (2026-09-16)

The measurement is authored here first so it cannot be tuned to its own result. Every
prediction below names what would make it FALSE; two of them (P0, P4) can kill the whole
reading before the IAC numbers are allowed to mean anything.

### What is being measured, and why `tCadence.type = 'IAC'` is NOT the population

`interpret_cadence.classify` returns `IAC` for **every** arrival on bass degree 1 that is not
`approach 5 + soprano 1` (PAC) and not `approach 4` (plagal). So the 89 two-actuator IAC finals
include soprano-on-5 closes and `vii6 -> I` / `ii -> I` approaches. The #0402 case is narrower:
**a final whose top voice arrives on degree 3**. That subset has to be cut by measuring the
arrival pitch, not by trusting the label — which makes the cut itself P0.

**Authored rules** (reusing `tools/mine_close_shape.py` verbatim where it has a convention):

1. **Population.** `tCadence.is_final = 1`, over movements with exactly 2 actuators, keyed by
   `tCadence.key` (its own column — only 255 of 294 two-actuator movements carry
   `vMovement.key`). Dedup on `(catalog, catalog_number, ordinal, title)`, mine_close_shape's
   rule; the raw and deduped counts are both reported.
2. **The arrival moment `T` is `tCadence.onset`** — the corpus's own anchor for the cadence whose
   label is being filtered on (`interpret_cadence_scan.final_arrival`: the last tonic bass note in
   the closing region). Not `max(Offset)`: reusing the anchor keeps the pitch and the label the
   same event.
3. **A voice's pitch at `T` is its LAST onset at or before `T`** (`_SOUNDING`, never a
   `[Offset, Offset+Duration)` containment test — `Duration` is an IOI), refused when that onset
   is more than one bar stale. At an onset carrying a double-stop, the voice's pitch is its
   HIGHEST member, so a right-hand final chord reads as the top line rather than as its lowest
   member (the trap #0399 hit from the other side).
4. **Top voice = the HIGHER PITCH at `T`, never `tActuator.ordinal`** (mine_close_shape rule (c),
   inverted). How often this disagrees with the mean-pitch reading (`interpret_read.lowest_stream`)
   is reported as a census line, not silently resolved.
5. **Degrees are semitone offsets from the key's tonic pitch class**, labelled against the mode's
   own scale (minor: 11 = the raised 7, 4 = a Picardy third). The raw offset is the primitive; the
   label is for reading only. Nothing is coerced to a diatonic degree.
6. **The approach** is read twice and both are reported: the top voice's immediately preceding
   onset, and its last PITCH CHANGE (skipping re-strikes of the same pitch — #0388's lesson). The
   pitch-change reading is the melodic one and is what P1/P2 quantify.

### The predictions

- **P0 — the case exists, and the label is not a synonym for it.** Of the 89 two-actuator IAC
  finals, the top voice arrives on degree 3 in **35 to 70** of them (40-80%).
  **FALSIFIER, either side:** fewer than 20 means the #0402 shape is a rare close in Bach and the
  finding's population is not the 89; more than 76 (>85%) means `IAC` is in practice a synonym for
  "soprano on 3", which contradicts the classifier source and is a hard stop, not a result.

- **P1 — the core claim.** Within the P0 set, the top voice reaches its final 3 **by step**
  (|interval| of 1 or 2 semitones, either direction) in **at least 60%**, and reaches it by the
  engine's exact shape — **an upward leap of 4 or 5 semitones from degree 7** — in **at most 5%**.
  I predict **zero** instances of the diminished fourth (7 raised, up 4 semitones to a minor third).
  **FALSIFIER:** step approaches below 45%, or 7 -> 3 leaps at or above 10% (5 or more of the set).
  If the falsifier fires, the engine's line is attested Bach and #0402's premise is refuted — which
  is the outcome that must be written into this finding rather than argued away.

- **P2 — the direction of the step.** Among P1's step approaches, **descending 4 -> 3 outnumbers
  ascending 2 -> 3.** Reasoning recorded so the loser is informative: 4 over the bass's 5 is the
  dominant's seventh and its downward pull into 3 is the strongest cadential resolution available
  to a two-voice close, and Bach's final bar is normally a running line that arrives from above.
  **FALSIFIER:** 2 -> 3 outnumbers 4 -> 3 — meaning the consonance constraint over the dominant
  (2 sounds a fifth, 4 a seventh needing preparation) governs instead, and the replacement `land_3`
  soprano must approach its third from BELOW.

- **P3 — does the leading tone resolve before the third arrives?** Restricted to minor-mode
  movements in the P0 set where the top voice sounds a raised 7 (offset 11) among its last four
  notes before `T`: a degree 1 (offset 0) intervenes between that 7 and the arrival in **more than
  half**. **Set-size guard, stated to avoid #0389's empty-set trap:** I predict that set holds
  **3 to 20** movements. Below 3 it tests nothing, and "the set was too small" is then the reported
  result, not a verdict.
  **FALSIFIER:** a majority go 7 -> 3 with no 1 between — Bach leaps away from his own leading tone
  at a tenth close, and the finding is about the INTERVAL (a diminished fourth) rather than about an
  unresolved leading tone.

- **P4 — the method gate, checked FIRST.** Among the 123 two-actuator PAC finals, my independent
  extraction puts the top voice on degree 1 in **at least 85%**. The classifier *requires*
  soprano 1 for PAC, so this is a check of my rules 2-5 against the corpus's own soprano reading —
  and it can fail honestly, because `_top_degree` takes the highest note AT the exact arrival
  offset while rule 3 takes the last onset at or before it, and those differ whenever the top voice
  does not re-strike on the final bass note.
  **FALSIFIER:** below 85%, **no conclusion may be drawn from P0-P3** — the extraction disagrees
  with the label it is filtering on, and the disagreement must be understood before anything else.

- **P5 — which minor third is the real target.** Among minor-mode movements in the P0 set, the
  arrival third is RAISED (offset 4, a Picardy third) in **at least 50%**.
  **FALSIFIER:** below 25% raised. This decides which of #0402's two intervals the design chiefly
  serves: a Picardy third makes the engine's leap a perfect fourth, a minor third makes it a
  diminished fourth, and the fix should be designed for whichever Bach actually ends on.

### What no prediction covers, and is therefore not an answer this measurement can give

Whether a replacement `land_3` soprano is parallel-clean against the template bass `4 5 1`. That is
a reasoning step on the template, not a corpus frequency, and the `land_3` comment's two
pre-refutations (a bespoke `1 2 3` parallels the bass in fifths; `cadenza_composta` throws an
unprepared dissonance as a suspension-less final) still bind whatever the corpus says.

### Two amendments to the authored rules, made BEFORE the run

Both hazards were found while writing the reader, and both are recorded here rather than
discovered in the output.

**Amendment A — the arrival note is the top voice's LAST onset, not its pitch at `T`.**
Rule 2 stands for *identifying* the top voice (higher sounding pitch at `tCadence.onset`), but the
note whose approach is being measured is that actuator's **final onset in the movement**. `T` is the
last tonic BASS note in the closing region; an upper voice may add a note after it, and reading the
endpoint at `T` would miss exactly the note #0402 is about. The distribution of
`max(Offset) - T` is reported so a reader can see how often the two anchors differ.
The staleness guard in rule 3 is **dropped** rather than given an invented threshold: a voice
contributes its last onset at or before `T`, the gap is reported as a distribution, and only a voice
with no onset at all at or before `T` is excluded (and counted).

**Amendment B — the reading is RAW, and the trill exposure is measured rather than excluded.**
The corpus writes a trill as alternating semiquavers, so the note before a final third is frequently
a trill auxiliary and would inflate P1's step rate spuriously. The sanctioned cure is the collapsed
stream (`analysis.io.canonical_stream.signed_streams`), and it is **refused here**: it requires
`movement_grid`, so it inherits the barrable / single-metre / no-double-stop exclusions that #0399
has just measured to remove 159 of 285 movements **and to be correlated with the final sonority** —
a final chord is where a hand double-stops. This measurement's subject IS that sonority's approach,
so importing that bias would repeat #0399's error one finding later.

Instead: the top voice's last six onsets are read raw (highest member at each onset, so a final
chord reads as its top line and no movement is dropped for one), and each movement is flagged
**alternating** when those onsets contain a consecutive `a b a b` over exactly two pitches — the
written-out-ornament signature. **P1 and P2 are reported twice: over the whole P0 set and over the
non-alternating subset**, and the two numbers are both published. If they disagree materially, the
ornament is doing the work and that is the finding, not a nuisance to be smoothed.

## Step 1, run 1 — HARD STOP: P0 failed by a factor of ten, and the failure is the result

`output/f0402_measure/measure_final_third_approach.py`, one run, 2026-09-16.

| prediction | predicted | measured | verdict |
|---|---|---|---|
| **P4** method gate | >= 85% of PAC finals top-voice on 1 | **98/107 = 91.6%** | **PASS** — the extraction is trustworthy |
| **P0** the case exists | 35-70 of 89 IAC finals arrive on a third | **4 of 77 = 5.2%** | **FAILED** |
| **P1** step approach | >= 60% step, <= 5% leap from 7 | 2 of 4 step, 0 of 4 leap from 7 | under-powered (n = 4) |
| **P2** direction | 4 -> 3 beats 2 -> 3 | 1 each | under-powered |
| **P3** leading tone | set of 3-20, majority resolve via 1 | **set size 1** | **the guard fired** — tests nothing |
| **P5** Picardy | >= 50% of minor thirds raised | 0 of 2 | under-powered |

### Why P0 failed, stated plainly

I wrote the prediction from the TEXTBOOK meaning of "imperfect authentic cadence" — soprano not on
the tonic — on top of a classifier source I had already read and even paraphrased in this finding.
`interpret_cadence.classify` is a catch-all: IAC is *any* arrival on bass degree 1 that is neither
`approach 5 + soprano 1` nor `approach 4`. And `interpret_cadence_scan.final_arrival` takes the
approach as the **literal previous bass NOTE**, which in a running two-voice texture is a passing
tone — a bass running `... D E F# G` gives approach degree 7, not 5, so a textbook PAC is labelled
IAC. That is why 58 of 77 IAC finals have their top voice on degree 1. The prediction contradicted
the very definition recorded two paragraphs above it.

### What IS established, and it matters more than the prediction did

**A two-voice Bach final whose top voice lands on a third is RARE.** Pooling both labels — the label
is irrelevant to the question, and amendment A shows why: 8 of the 107 PAC-labelled finals have their
top voice's LAST onset on a third (4 on a plain third, 4 on a raised one), because the top voice
moves after the bass arrives and the classifier read it at the bass's moment.

> **12 of 184 measured two-actuator finals — 6.5% — end with the top voice on a third.**

The engine's `land_3` tenth close is therefore not merely leaving its leading tone awkwardly: **the
close itself is a shape Bach's two-voice writing barely uses as a final.** That reframes #0402 and is
a question for the operator, not for this session to settle — see *Open ruling* below.

The four IAC third-finals, as the top voice's last six onsets in degrees:

```
BWV 811  D minor    2  4  1  1  2  3      step up from 2
BWV 827  A minor    1  5  7# 1  5  3      the 7# resolves to 1, THEN 5 -> 3 (a descending third)
BWV 988  G major    1  7  6  5  4  3      a descending scale, step down from 4
BWV 988  G major    3  5  1  7  1  3      the 7 resolves to 1, THEN 1 -> 3
```

Four cases prove nothing on their own, but **not one of them leaps from 7 to 3**, and in both cases
where the top voice does sound a leading tone it **resolves that 7 to 1 first** and reaches the third
from somewhere else. That is the shape the engine does not have.

### A reader trap found in my own measurement (fixed before run 2)

`decorate_key.parse_key` returned None for 23 of 212 candidates — every SHARP key. It parses the
**catalogue** key (`tWork.work_key`), whose accidentals are ENGRAVED (`F♯ major`), while
`tCadence.key` is written by `interpret_keyprofiles.key_name`, which spells the internal ASCII way
(`F# major`). Both obey CLAUDE.md §*Musical Notation*; the defect was using one column's reader on
the other's. The correct reader is the writer's own table, `PITCH_CLASS_NAMES.index`. **No finding:**
nothing else parses `tCadence.key` back into a tonic (`tier2_report` and `mine_prelude_cadence` only
display it), so this is a bug in the work at hand, not a separate problem.

## Step 1, run 2 — predictions, written BEFORE the second measurement

The first run's population was starved by two cuts I authored and can now see are wrong: the cadence
TYPE filter (which the run itself proves is not the soprano's degree) and the FINAL-only restriction
(which leaves four samples). Run 2 removes both. It is not a re-run of the same question with a
kinder filter — the arrival pitch replaces the label as the cut, and the interior cadences are where
the clausula #0402 needs actually occurs.

- **W0 — the key repair.** Reading `tCadence.key` with `PITCH_CLASS_NAMES.index` recovers the 23
  sharp-key rows: the measured final population rises from 184 to **203-212**, and the third-arrival
  count rises by **0 to 3**. **FALSIFIER:** the recovered rows move the third-arrival RATE by more
  than 3 percentage points — the sharp keys would then behave differently and run 1 was biased, not
  merely short.

- **W1 — the complete final population** (every `is_final = 1` row, all types, 263 candidates).
  - Top voice on degree 1 in **65-85%**. **FALSIFIER:** outside that band.
  - Third-arrival across all final types: **5-15%**. **FALSIFIER:** below 4% or above 20%.
  - **The non-obvious one:** among the 47 `unknown`-type finals the top voice arrives on a third
    **more often than among IAC finals** (> 5.2%) — `unknown` means the bass did not arrive on
    degree 1, 5 or 6 at all, so the endings that escape the classifier are where a third-topped close
    hides. **FALSIFIER:** the unknown group is at or below the IAC rate.

- **W2 — the interior clausula** (`is_final = 0`, type IN (IAC, PAC) — which is exactly "the bass
  arrives on the tonic and the approach is not 4"; 714 rows over the same two-actuator movements).
  Amendment A does NOT apply here: an interior cadence has no "last onset", so the arrival is the
  top voice's sounding pitch at the cadence onset by the last-onset rule.
  - Set size: **90-250** interior cadences whose top voice arrives on a third (13-35%).
    **FALSIFIER:** fewer than 60 — the clausula is then not measurable even here, and #0402 cannot
    be designed from Bach at all — or more than 320.
  - **W2-P1, the core re-powered.** Among those, the approach by last pitch change is **by step in
    at least 60%**, and the engine's exact shape — from a 7 (offset 10 or 11), upward 4 or 5
    semitones — occurs in **at most 5%**. **FALSIFIER:** step below 45%, or the 7 -> 3 leap at or
    above 10%.
  - **W2-P2.** Descending 4 -> 3 outnumbers ascending 2 -> 3. **FALSIFIER:** the reverse — and the
    replacement soprano must then approach its third from BELOW.
  - **W2-P3, the running-texture control.** Splitting on whether the arrival note's duration reaches
    the top voice's MEDIAN note duration, the step rate differs by **less than 15 percentage
    points**. **FALSIFIER:** a wider gap — the interior third-arrival is then mostly a passing note
    in a running line, the "clausula" is an artefact of texture, and the long-note subset alone is
    the evidence.
  - Reported alongside, because the codebase already owns it: how often the approach is **5 -> 3, a
    descending third** — `final_ninth`'s existing shape, and the ready-made alternative if it is
    attested.

## Step 1, run 2 — the answer

`output/f0402_measure/measure_third_clausula.py`, one run, 2026-09-16.

| prediction | predicted | measured | verdict |
|---|---|---|---|
| **W0** key repair | population 203-212; third count +0..3; rate moves < 3 points | 207 IAC/PAC measured; 14 thirds vs 12; 6.8% vs 6.5% | **PASS** |
| **W1** top voice on 1 | 65-85% | **205/258 = 79.5%** | **PASS** |
| **W1** top voice on a third | 5-15% | **21/258 = 8.1%** | **PASS** |
| **W1** `unknown` beats IAC | > 5.2% | **12.8% vs 5.8%** | **PASS** |
| **W2** interior third-arrivals | 90-250 (13-35%) | **64/709 = 9.0%** | **FAILED** (falsifier at 60 did not fire) |
| **W2-P1** step approach | >= 60% | **75.0%**, 78.0% non-alternating | **PASS** |
| **W2-P1** the engine's leap | <= 5% | **1.6%**, 0.0% non-alternating | **PASS** |
| **W2-P2** descending beats ascending | 4 -> 3 > 2 -> 3 | **25 ascending vs 23 descending** | **FAILED** |
| **W2-P3** texture control | step-rate gap < 15 points | gap 25.8 points, but n = 2 in one arm | **FAILED as stated** |

**W0's prediction text was mis-scoped and the scoping error is mine:** it named the population of the
key repair alone (IAC+PAC = 207, squarely in the predicted band) while the run reports the whole
widened final population (258 = 207 + the 51 finals of other types). The repair itself behaved
exactly as predicted, the sharp keys are not different, and run 1 was short rather than biased.

### The three failures, read honestly

- **W2 set size.** I predicted interior third-arrivals would be far commoner than final ones — an
  imperfect close being the normal way to punctuate without stopping. They are not: **9.0% interior
  against 8.1% final.** The third-topped close is uniformly uncommon in Bach's two-voice writing,
  not a final-only rarity. The set (64) still cleared the 60-row falsifier, so W2-P1/P2 are powered.
- **W2-P2.** My reasoning — that the dominant's seventh pulls down into the third — is not supported,
  and neither is its opposite: **25 ascending against 23 descending is a tie.** The design is free to
  reach the third from either side, and must not be justified by a directional preference Bach does
  not show.
- **W2-P3.** The split is degenerate: **62 of the 64 interior third-arrivals are at or above the top
  voice's median note duration**, leaving 2 in the short arm, so the stated gap is noise. The
  question the control existed to ask is nevertheless answered, and in the reassuring direction —
  these arrivals are held notes, not passing notes in a running line, so the clausula is real.

### The result #0402 needed

**1. The engine's minor-mode interval is UNATTESTED.** Across all 85 third-arrivals (21 final,
64 interior), a 7 leaping up a fourth into the third occurs **3 times**, and one of those is an
ornament:

```
BWV 980  B minor   interior  7# 5 7# 5 7# 3   <- `a b a b` alternation: a written-out ornament
BWV 686  E major   final     3  6  2  4  7  3   <- a natural 7 up a PERFECT fourth
BWV 980  G major   final     6  6  7  7  7  3   <- a natural 7 up a PERFECT fourth
```

Every genuine instance is a **major**-key perfect fourth from a natural 7. **The diminished fourth
that #0402 names — a raised 7 leaping to a minor third — appears nowhere in the slice**, and in the
non-alternating interior set the leap's rate is 0.0% of 59.

**2. Bach reaches a third by STEP, from either side.** 75% of interior third-arrivals (78% with
ornaments removed), split 25 ascending / 23 descending. The remaining mass is a descending third
from 5 — `final_ninth`'s existing shape — at 2 interior and 4 final.

**3. Where the leading tone IS sounded, it resolves to 1 FIRST.** Both corpus finals that sound a 7
before a third go through the tonic: BWV 988's `... 1 7 1 3` and BWV 827's `... 7# 1 5 3`. Bach does
not leave a leading tone by leap; he discharges it and then moves to the third. `1 -> 3` is itself
attested — 3 of the 21 final third-arrivals and 2 interior.

**4. And the close itself is rare.** 8.1% of two-voice finals, 9.0% of interior cadences. That is
not a defect the template can fix, and it is the open ruling below.

### Open ruling for the operator

A third-topped close is 8-9% of Bach's two-voice cadences, and the engine draws one for **every**
imperfect final. Two questions that this session must not answer for him:

1. Should `land_3`'s share of the final draw be calibrated against that 8-9%, or is the tenth close
   an authored divergence (the "lighter final", `final_family.yaml` sec 6.2) kept at its current
   weight on purpose?
2. The two genuine corpus instances of a 7 leaping to a third are **major**-key perfect fourths. The
   engine's Picardy draw produces exactly that interval. Is the Picardy perfect fourth therefore
   acceptable as attested-but-marginal (2 of 85), with only the unattested **diminished** fourth
   treated as the defect?

Neither blocks the fix: under any answer, a drawn tenth close should reach its third the way Bach
does. The design follows.

## Step 4 — the design (analysis only; nothing implemented in this session)

### What the goal requires that the obvious approach does not address

The obvious fix is to edit `final_neighbour`'s soprano. It is wrong three times over:
`final_neighbour` is **shared with `land_1`**, so editing it changes every PERFECT close too; its
bass is what `bass_harmonic_rhythm` reads to build the grid (#0393, L017), so it must not move; and
the operator's standing constraint is additive, never replacing. The fix must therefore be a NEW
template that keeps the bass byte-identical and leaves `final_neighbour` alone.

The other thing an obvious fix misses: **#0393's gain must not be given back.** Before #0393 the
triple-metre tenth closes had no leading tone at all — that was the defect it repaired. So a design
that simply removes the 7 (say a `2 - 2 - 3` soprano, which is parallel-clean and reaches the third
by the corpus's commonest step) re-opens #0393. The leading tone must be SOUNDED and must be LEFT
correctly, not avoided.

### The shape

**A new template `final_tenth`: soprano `1 - 7 - 1 - 3` over the unchanged bass `4 - 5 - 1`.**

It is the corpus's own answer. BWV 988's third-final reads `3 5 1 7 1 3` — the tail `7 1 3` is
exactly this, and BWV 827's `1 5 7# 1 5 3` discharges its raised 7 to the tonic the same way. Both
of the slice's leading-tone-bearing third-finals resolve the 7 to 1 and then reach the third from
somewhere else; neither leaps away from it.

Four soprano notes against three bass notes is supported without a code change:
`load_cadence_template` validates the two voices INDEPENDENTLY (degrees against durations, and the
sum against `bar_length * bars`), `cadence_planner_octaves` derives the octave list from
`template.soprano.degrees`, and the renderer zips each voice with its own pitches — there is no
cross-voice length assumption anywhere in `cadence_render_pipeline`.

**Vertical intervals and motion, against the unchanged bass:**

| soprano | bass | interval | motion into it |
|---|---|---|---|
| 1 | 4 | perfect fifth | — |
| 7 | 5 | major third | **contrary** (soprano down a semitone, bass up a step) — `final_neighbour`'s own proven move |
| 1 | 1 | octave | similar, but the upper voice moves BY STEP: the textbook 7 -> 1 over 5 -> 1 |
| 3 | 1 (held) | tenth | **oblique** — the bass does not move, so no parallel is possible |

Every vertical is consonant, so the `cadenza_composta` refutation (an unprepared dissonance as a
suspension-less final) does not apply; and no two perfects are approached in parallel, so the
`1 - 2 - 3` refutation (fifths against the bass 4 -> 5) does not apply either. **Both of the
`land_3` comment's pre-refutations are respected, and this is the third option it demanded.**

D012 is now satisfied literally rather than incidentally: the leading tone resolves to the tonic.
The motion into the third is `1 -> 3`, a consonant rising third — attested at 3 of the 21 corpus
third-finals and 2 interior — and R014's ugly-melodic-interval rank is not reached, because no
diminished interval is left anywhere in the close, in either mode. In minor the Picardy raise still
comes once from the grid's major tonic slot (#0387); nothing here adds a second raise.

### The rhythm — one rule, nine metres, no exceptions

The first two soprano values are `final_neighbour`'s unchanged. **The resolution `1` takes the final
bar's first PULSE -- the bar counted in two in duple and quadruple metre, in three in triple -- and the third takes the remainder of that bar.**

| metre | soprano durations | third's share |
|---|---|---|
| 2/2 | 1/2, 1/2, 1/2, 1/2 | equal |
| 2/4 | 1/4, 1/4, 1/4, 1/4 | equal |
| 3/2 | 1/2, 1, 1/2, 1 | longer |
| 3/4 | 1/4, 1/2, 1/4, 1/2 | longer |
| 3/8 | 1/8, 1/4, 1/8, 1/4 | longer |
| 4/4 | 1/2, 1/2, 1/2, 1/2 | equal (corrected at build, see below) |
| 6/4 | 1/2, 1, 3/4, 3/4 | equal |
| 6/8 | 3/8, 3/8, 3/8, 3/8 | equal |
| 9/8 | 3/8, 3/4, 3/8, 3/4 | longer |

Every value is in `VALID_DURATIONS` or `CADENCE_BROADENING_DURATIONS`, and every row sums to
`bar_length * 2`, so `load_cadence_template`'s two assertions pass. In every metre the leading tone
resolves ON the final downbeat and the third is the last note and never the shorter of the two — so
the piece still ENDS on the tenth, which is what `land_3` means (D011).

### Two couplings checked, neither of which bites

- **The cadential trill.** `_build_notes` anchors the trill SIGN positionally, on
  `len(sop_raw) - 2` — correct today only because every trill-eligible template happens to carry its
  dominant note penultimate. On a four-note soprano the penultimate note is the resolution over the
  TONIC, which is the wrong place for a cadential trill. It does not bite: `_tells_for` draws
  `CADENCE_TELL_TRILL` only when `draw.cadence_type == "PAC"`, and the tenth close is an IAC. **No
  finding** (unreachable), but the positional anchor is a latent trap and must not be allowed to
  reach `final_tenth` later; the canonical repair, if it is ever needed, is to anchor on the last
  soprano note sounding over the bass's dominant rather than on an index.
- **The hemiola tell**, which a triple-metre IAC does draw, has no consumer at all — `_tells_for`
  appends it and nothing reads it. Nothing to perturb.

### The edits this design implies (not made)

1. `data/cadences/templates.yaml` — add `final_tenth`, nine metres, bass copied verbatim.
2. `data/cadences/final_family.yaml` — `land_3`'s `close: tenth` row points at `final_tenth`; the
   comment's "reuses the proven final_neighbour line" paragraph is rewritten, keeping both
   pre-refutations and adding the corpus evidence.
3. `src/common/constants_cadence.py` — `final_tenth` joins `CADENCE_TEMPLATES_SELF_PREPARED` (it
   opens on the same pre-dominant 4-5-1 bass, so it supplies its own approach, #0053).
4. `cadence_render_pipeline._substitute_degrees_octaves` — **no change**: `soprano_degrees[-1] = 3`
   becomes a no-op on a template that already ends on 3, so the IAC path stays one line.
5. Docs in the same commit (doc drift is a defect): `data/cadences/_readme.md` (two places name the
   tenth close as `final_neighbour` + the IAC substitution) and `docs/Tier3_Design/cadence_redesign.md`
   sections 4.6 / 7.1 and its line about minor template finals.
6. `tests/cadence_family_test.py` — the tenth-close specs pass `octaves={0: [5, 5, 5], ...}` and must
   carry four soprano octaves; the falsifiable fixture the new rule ships with is a rendered tenth
   close asserted to contain **no diminished fourth and no leading tone followed by anything but the
   tonic**, in both a plain-minor and a Picardy draw.

**Ear gate.** This changes the final soprano line of every tenth close in every metre and every
genre that draws one. It is a texture change and is the operator's to judge; the A/B is a
before/after on a minor dance in a triple metre (where #0393 made the exposure new) and one in 4/4
(where it has always been present).

## Build (2026-09-16, operator: "build it and stage just the after")

**One correction to the design, made before any run.** The table above first gave 4/4 as
`1/2, 1/2, 1/4, 3/4`, reading "the first beat" as a crotchet. That puts a dotted-minim third on beat 2,
syncopated across the half bar — not a final note. The rule is restated as the first PULSE, the bar
counted in two in duple and quadruple metre and in three in triple, so 4/4 is `1/2, 1/2, 1/2, 1/2`
and its third lands on beat 3. Every other row is unchanged by the restatement.

**Clash check first (operator request).** No worktree, including the live parallel findings session's
`f0377-pinned-restrike`, holds uncommitted or unmerged changes to any cadence or close path; the open
findings nearby (#0399 checker, #0406 / #0407 retrieved finals) edit neither the templates, the family,
nor the bass grid this build relies on.

**Built:** `final_tenth` in `templates.yaml` (nine metres, bass copied verbatim), `land_3`'s tenth row
pointed at it, `CADENCE_TEMPLATES_SELF_PREPARED` extended, `_readme.md` and `cadence_redesign.md`
updated, the three cadence test modules moved onto the new template (the #0393 leading-tone regression
now runs on BOTH the tenth close and the perfect `final_neighbour`, which it no longer shares), and a new
`tests/cadence_tenth_close_test.py`. `_substitute_degrees_octaves` is untouched.

### Predictions for the confirming run, written before it

Pieces: the three repros — sarabande Am/1003 (minor tenth, 3/4), sarabande Am/1022 (Picardy, 3/4),
bourrée Am/1003 (minor tenth, 4/4) — composed once on the base commit and once on this build.

- **C1 — the draw does not move.** Each piece still ends in a tenth close at the same bars, with the
  same bar count. The land_3 candidate list keeps its length and order, so the family draw's cursor
  picks the same row for every seed. **FALSIFIER:** any of the three changes its close type, close
  bars or length.
- **C2 — the leap is gone.** The close's soprano reads A, G#, A, C (1003s) and A, G#, A, C# (1022),
  G# -> A a rising semitone. **FALSIFIER:** any G# followed by anything but the A above it.
- **C3 — the endpoint does not move.** The final soprano pitch is the SAME MIDI note as before (C5 /
  C#5 where the old close sounded them). `assign_octaves` is greedy-nearest: G#4 -> A4 is the nearest
  A, and A4 -> C5 the nearest C, which is where the old substitution already put the third over the old
  1's octave. **FALSIFIER:** the third lands an octave away, i.e. the widened fit (a sixth, G# to C,
  where the old line spanned a step) moved the register band.
- **C4 — nothing else changes.** Diffing the `.note` output, every note of both voices before the
  final bar is identical, the bass is identical throughout, and the only difference is the final bar's
  soprano: one full-bar third becomes the tonic for one pulse then the third (3/4: crotchet A + minim
  third; 4/4: minim A + minim third). **FALSIFIER:** ANY difference before the final bar — it would
  mean the cadence's octave fit feeds back into the body or the seam, a coupling not traced here, and it
  is a hard stop, not a curiosity.
- **C5 — the checker.** Error count equal to the base run's for all three (the finding recorded 0 on
  1003), and no new fault kind anywhere. **FALSIFIER:** any new fault.

### Gate and confirming run

**Targeted tests, once:** the four cadence modules this change edits or adds (209) plus the five other
modules that read the templates or the family (`cadence_policy`, `cadence_renderer`, `formal_planner`,
`metre_seed`, `notation_ornament`; 96) — **305 passed.**

**One compose each, base (`a3c63223`) vs build:**

| piece | bars | notes | errors | the close's soprano, last two bars |
|---|---|---|---|---|
| sarabande Am/1003 | 21 = 21 | 111 -> 112 | 0 = 0 | A4 \| G#4 \| **A4** (bar 21 beat 1) -> C5 (beat 2) |
| sarabande Am/1022 | 24 = 24 | 133 -> 134 | 0 = 0 | A4 \| G#4 \| **A4** (bar 24 beat 1) -> C#5 (beat 2) |
| bourrée Am/1003 | 18 = 18 | 93 -> 94 | 0 = 0 | A4 \| G#4 \| **A4** (bar 18 beat 1) -> C5 (beat 3) |

- **C1 held.** Same close type, same bars, same length in all three.
- **C2 held.** G#4 -> A4, a rising semitone, in all three; the leap is gone.
- **C3 held.** The final third is the same MIDI note as before: C5 (72), C#5 (73), C5 (72).
- **C4 held.** The `.note` diff is exactly the final bar's soprano — one full-bar third became the tonic
  for one pulse and then the third — and nothing else, in either voice, in any of the three. The
  `.trace` differs only in the template name, the close's note count and the whole-piece metrics
  derived from them; the self-prepared line now names `final_tenth`, confirming the constant was
  needed (without it a dominant prep would have been stamped in front of the close).
- **C5 held.** 0 errors, 0 warnings, base and build.

No prediction failed; nothing surprised.

### Bob -> Chaz checkpoint (blind: neutral file names, nothing said about what changed)

**Bob:** sarabande Am/1003 **NOT FIT** (60%), bourrée Am/1003 **NOT FIT** (80%), sarabande Am/1022
**FIT, marginal** (60%). He named no G#-to-third leap anywhere, and nothing in the close as a fault of
voice-leading.

**Chaz, on what Bob said about the close** (the only bars this change touches):

- *"It lands on A, lifts to C and stops: a question, not a full stop"* (1003 sarabande, flagged low
  confidence). Cause: the family draw voiced this final as a TENTH (`final_family.yaml`
  `voicing_weights`), so the piece ends on the third by design; before this build it ended on the same
  C5 with no tonic in the top voice at all. Location: the land_3 draw, not `final_tenth`. This is
  open ruling 1 above (a third-topped close is 8-9% of Bach's two-voice cadences).
- *"The tune strikes A4 six times in the last four bars: stuck"*; *"three tonic cadences on the same
  E4-G#4-A4 formula (bars 7, 16, 18)"* (bourrée). Measured: five A4 strikes in bars 15-18, of which the
  build adds one — the resolution, which is the point of the change. The final close now shares the
  7 -> 1 formula of the piece's two earlier full closes, where the old leap happened to differ from
  them. The repetition's cause is the body's cadence plan, a full close at bar 7 of 18 replayed at
  15-16, which is #0403's subject; the A4 re-strike from bar 16 beat 4 into the close's opening A4 is
  unchanged from the base.
- *"The major third at the end brightens the close convincingly"* (1022, Picardy). No fault.

**Chaz, on everything else Bob named** — all in bars that are byte-identical between base and build,
so none of it is this change:

| Bob | cause | disposition |
|---|---|---|
| the tune jumps up almost an octave onto a sharp at the second half (all three) | E4 -> D#5, +11, the periodic form's second-half seat | **filed #0416** |
| the bass falls 22 semitones into the cadence (both sarabandes) | the final grounding aims the close's first bass note at the floor | **filed #0417** |
| the bass strikes one pitch twice in most bars; a drum, a pump | the gait bass ranked beat by beat | **#0389** (open) |
| bourrée closes at bar 7, replays that close at 15-16 | the periodic arch returning to base | **#0403** (open) |
| octaves and fifths by contrary motion (bourrée 5-6, 7, 16; 1003 13-14; 1022 15-16) | the checker has no contrary-perfect rule | not filed: Bach's two-voice dance basses leap octaves at cadences routinely, so this needs a corpus rate before it is a defect |
| 1003 bar 16 seventh leaves upward; 1022 bar 7 lines a third apart; 1022 bar 22 G natural between G#s | one-offs in the body | not filed |

**Verdict:** the change does what it was built to do and Bob named no fault in it. Two of the three
pieces are not fit on body defects this change does not touch; the operator asked for the after anyway,
and the listening question for him is the last bar.

## Resolution

**Implemented and ear-approved** (operator, 2026-09-16, on the staged after: "sounds right").

`final_tenth` — soprano 1-7-1-3 over `final_neighbour`'s own 4-5-1 bass, nine metres — is `land_3`'s
tenth close. The leading tone resolves up a semitone to the tonic on the final downbeat and the third
follows over the held tonic, so no diminished (or perfect) fourth is left anywhere in the close.
`final_neighbour`, `land_1`, the grid's harmonic rhythm and `_substitute_degrees_octaves` are unchanged.
Falsifiable coverage: `tests/cadence_tenth_close_test.py` (a must-reject fixture per property) and the
#0393 leading-tone regression in `tests/cadence_harmonic_rhythm_test.py`, now run on both closes.

**Integration.** Rebased onto master `9c932ab1`, whose #0346 moved the final draw into
`planner.cadence_final_draw` (a pure function of the seed) and re-sized the pieces, so the three
auditioned seeds no longer draw a tenth close there. The targeted tests were re-run (311 passed,
master's `cadence_final_draw_test` included), and the change was re-confirmed end to end on master with
two seeds that DO draw it, predicted before composing: sarabande Am/1000 (Picardy) ends G#4 A4 C#5,
bourrée Am/1008 (minor) ends G#4 A4 C5, both naming `final_tenth` in the trace, 0 errors. Their
warnings are body `chord_not_stated`, not the close. The bar numbers in the Bob -> Chaz table above are
from the `a3c63223` composes.

**Findings filed from the checkpoint**, renumbered at integration (the parallel session had taken #0409
and #0410): **#0416** (a periodic dance's second half opens E4 -> D#5, a major seventh, 5 of 5 pieces
on master) and **#0417** (the final close's bass drops up to 22 semitones into its first note).

**Rulings.** Ruling 2 is moot: no fourth is left to accept, Picardy or not. Ruling 1 — whether `land_3`'s
share of the final draw should be calibrated against the corpus (a third-topped close is 8.1% of
two-voice finals and 9.0% of interior cadences; the tenth close alone is drawn for 20 of seeds
1000-1099 of a minor authentic final, before the 9-8 close, which also lands on the third) — is not this finding's defect and stays open as an operator question in
`workflow/todo.md`.
