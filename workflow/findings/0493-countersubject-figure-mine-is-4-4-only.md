---
id: 493
slug: countersubject-figure-mine-is-4-4-only
severity: medium
disposition: open
scope: counterpoint/cs_build
rules: []
blocked_by: []
---

<!-- filed as #0490 on s/mid-subject-import, renumbered to #0492, and renumbered again to #0493 on the 2026-09-20 rebase: master took 0492 for the solo_line integration finding (CLAUDE.md: cross-branch id collisions are expected; the integrator renumbers). -->

# The countersubject figure mine is 4/4-only, so no imitative piece can be composed in 3/4

`counterpoint.cs_build_rhythm.draw_rhythm` refuses any metre but 4/4:

> the countersubject figure mine records the 4/4 crotchet beat on the 16th grid; a (3, 4) frame has
> no beat patterns -- sweep a 4/4 line frame, or mine that metre's patterns first

The refusal is correct and well-written -- it names its own fix -- but its REACH is wider than "a
line frame". Two separate paths hit it, and the second makes the whole imitative Form 4/4-only:

1. **A LINE frame in any other metre cannot be swept.** `cs_build_pairs.constructed_pairs` builds
   its countersubject from the mined figures, so `--invertible false` refuses outside 4/4.
2. **The imitative Form's INVERSION device** builds the inverted subject's free counter-line
   through the same `cs_build_compose.compose_countersubject` (#0368, "an inverted subject gets FREE
   counterpoint, never the CS"). That path is not optional and not frame-dependent, so it fires for
   every seed.

## Repro

Import the full 4-bar Scarborough Fair phrase (3/4) and compose an invention on it. The INVERTIBLE
frame sweeps fine -- 129 certified rows in `data/counterpoint/imported/3-4_4bar_bar_2v/` -- so the
solver itself has no 4/4 assumption; only the mined figures do.

```
.venv\Scripts\python.exe tools\dcp_subject_import.py --midi d:\downloads\scarborough_subject.mid --key Dm --metre 3/4 --name scarborough4 --head-notes 4
.venv\Scripts\python.exe tools\compose.py output\scarborough\scarborough4.yaml
```

The import writes the invertible frame, then refuses the line frame (path 1). The compose refuses
at path 2, identically for seeds 1000, 1001 and 1007 -- the block is universal, not seed-conditional.

## Why it matters

Every shipped imitative genre declares 4/4, so nothing in the roster hits this today. It bites the
moment a subject arrives in another metre -- which the `.mid` import (2026-09-19) now makes routine,
since an operator's own subject brings its own metre. A 3/4 invention, sarabande-shaped ricercar or
minuet-metre duetto is unreachable for want of a mined table, not for want of counterpoint.

## What the fix needs that a re-mine does not address

Mining 3/4 figures is the obvious move and it is not enough on its own. `draw_rhythm` keys patterns
to the CROTCHET BEAT on a 1/16 grid; a 3/4 bar is three of those, so the table generalises, but a
6/8 or 9/8 bar is not a crotchet beat at all and needs the grid question answered first, not the
table filled in. So the ruling owed is which metres the mine is defined over -- every metre whose
beat is a crotchet, or a beat-unit abstraction -- before any mining runs.

There is also a corpus question: whether Bach's 3/4 countersubject figures are the same population
as his 4/4 ones transposed onto three beats, or a distinct one. Measure that before assuming the
table merely needs more rows.

## The two blocked paths are GONE on master (2026-09-21) -- what is left is the table, not the refusal

Both repro paths above were fixed before this session, and the finding's headline is now stale:
`draw_rhythm` refuses on `metre[1] != 4`, not on `metre != (4, 4)`, so every x/4 metre draws. The
3/4 LINE frame sweeps and prizes: `data/counterpoint/imported/3-4_4bar_bar_2v_line/` holds four
imported subjects and a `subject_prizes.yaml`, and `cs_build_test` covers 3/4, 2/4 and 4/4 beat
counts plus the 6/8 refusal. So "no imitative piece can be composed in 3/4" is FALSE as of master.

What survives is the question the section above says must be answered before any mining: which
metres the mine is DEFINED over, and whether 3/4 is the 4/4 population on three beats. That is now
measured.

## Step 1 (2026-09-21): the mine's own 54 windows split BY METRE

`output/f0493_measure/{measure_cs_figures_by_metre,permutation_test,conditional_test,omnibus_test}.py`,
against `corpus/canonical.db` in the main checkout. Population: the mine's own -- 54 windows of 78
preferred invention/sinfonia/WTC-fugue movements, 420 whole beats, skips unchanged
(`B enters < 1 beat after A` 23, `fewer than 3 CS attacks` 1).

### The census: 58.1% of the mined beats are crotchet beats, and the filter throws a quarter of them away

| beat | metres | whole beats | off the 16th grid |
|---|---|---|---|
| crotchet (4 sixteenths) | 4/4 183, **3/4 47**, 2/4 14 | **244 (58.1%)** | 4/4 13/180 = **7.2%**; 3/4 **0/46**; 2/4 **0/14** |
| minim (8) | 2/2 32, 3/2 12, 4/2 6 | 50 | **0/47 = 0.0%** |
| dotted crotchet / quaver / minim (6, 3, 12) | 12/8 23, 6/8 16, 6/16 8, 9/8 6, 12/16 6, 6/4 5 | 64 | **1/55 = 1.8%** |
| quaver (2 sixteenths) | 3/8 62 | 62 | **8/57 = 14.0%** |

`beat_patterns` keeps only the 183 4/4 beats, so **61 of the 244 crotchet beats (25.0%) are
discarded by a metre test standing in for a beat test** -- the whole of 3/4 and 2/4.

### The three pre-specified omnibus tests, and they come out BACKWARDS

Label-permutation tests, 20000 shuffles, each STRATIFIED on the table's own conditioning variable
so a metre difference in the answer cannot manufacture the result; three tests, Bonferroni
alpha = 0.05/3 = 0.0167.

| test | table | 3/4 vs 4/4 | 3/4 + 2/4 vs 4/4 |
|---|---|---|---|
| T1 | `beat_attacks` (CS bucket given the ANSWER's), stratified by answer bucket | wTVD 0.334, **p = 0.0326** (n 47/183) -- not distinguishable after correction | wTVD 0.334, **p = 0.0078 DISTINCT** (n 61/183) |
| T2 | `figures_by_attacks` (figure given attack count), stratified by count | wTVD 0.227, **p = 0.0073 DISTINCT** | wTVD 0.213, **p = 0.0053 DISTINCT** |
| T3 | `beat_patterns` (struck 16th slots given attack count), stratified by count | wTVD 0.154, **p = 0.2116 not distinguishable** (n 46/167) | wTVD 0.149, **p = 0.1557 not distinguishable** (n 60/167) |

**The mine's filter is on the wrong table.** The one table it excludes non-4/4 beats from -- the
16th-slot placement inside a beat -- is the one that is measurably metre-INVARIANT. The two tables
it pools over every metre are the ones that are metre-DISTINCT. So the obvious fix ("mine 3/4's
beat_patterns") would change nothing material, while the defect a 3/4 line actually suffers today
comes through the tables nobody flagged.

**The answer is not the confound.** The conditioning variable -- how many attacks the ANSWER makes
in the beat -- is statistically indistinguishable between 3/4 and 4/4 (TVD 0.176, **p = 0.1187**,
n 47/183). So T1's and T2's difference is the countersubject's own behaviour, not the subject's.

**Where T1's difference sits**, `beat_attacks[1]` (against an answer beat of ONE attack):
4/4 answers with one attack **21 of 52 (40%)** and with three **9 of 52 (17%)**; 3/4 answers with
one attack **0 of 9 (0%)** and with three **6 of 9 (67%)** (TVD 0.524, p = 0.0181 uncorrected,
n 9/52). Against a slow answer beat Bach's 3/4 countersubject moves faster than his 4/4 one.
**Where T2's sits**, `figures_by_attacks[2]`: `two-step` is **5 of 19 (26.3%)** in 3/4 against
**28 of 44 (63.6%)** in 4/4, and `repeat` is **4 of 19 (21.1%)** against **0 of 44 (0.0%)**
(TVD 0.373, p = 0.0149 uncorrected).

### Predictions, written before the run (`output/f0493_measure/PREDICTIONS.md`)

- **P1 census -- HELD.** 3/4 contributes 47 whole beats over 6 windows (BWV 779, 851, 855, 866,
  885, 890), inside the predicted 30-120, and is the largest non-4/4 crotchet metre. Its falsifier
  (under 15 beats, making the question unanswerable) did not fire.
- **P2 the table in dispute -- HELD.** 3/4 strikes the beat's first 16th at k=1 in **5 of 6
  (83.3%)** against 4/4's **53 of 68 (77.9%)**, 5.4 points apart, well inside the +/-20 band. T3
  extends that to the whole pattern table.
- **P3 figures -- VACUOUS, and said so rather than reinterpreted.** It was conditioned on both
  metres holding >= 20 beats in a bucket; 3/4's largest bucket holds 19. No bucket qualified, so
  the prediction could not be evaluated as written. T2 is what replaced it, and T2 is the test that
  fires.
- **P4 the grid question -- HELD, and this is the negative result the finding asked for.** A
  compound beat is a dotted crotchet, 6 sixteenths, and Bach strikes it ON the 16th grid: **1 of 55
  compound beats off grid (1.8%)** against 4/4's **13 of 180 (7.2%)**. `_pattern` already takes the
  beat's width, and the measurement produced 12/8's table unchanged ('100000' 11/11 at k=1,
  '101010' 4/4 at k=3). **The 16th grid is NOT what stands between the mine and 6/8.** The only
  grid hazard in the corpus is 3/8 -- a SIMPLE metre with a two-sixteenth beat -- at 8 of 57
  (14.0%), which is not the metre the finding worried about.

### Why this stays open

The measurement kills the fix the finding proposed and names a different one, which is a session's
design work, not a table refill:

1. **`beat_patterns` should be keyed by the beat's LENGTH IN SIXTEENTHS, not by metre.** T3 says
   pooling every crotchet beat is sound (p = 0.21) and would take the table from 183 beats to 244.
2. **`beat_attacks` and `figures_by_attacks` must be keyed by METRE CLASS, because they are
   metre-distinct** (T1/T2) -- and there the sample does not support the split: 3/4 gives 47 beats
   against 4/4's 183, and its largest attack bucket holds 19. Splitting the table that needs
   splitting is what the corpus cannot pay for.
3. Those two pull in opposite directions -- one wants more pooling, the other less -- so the owed
   ruling is not "which metres" but **which KEY each table takes**, per table.

The fix lives in `analysis.device.extract_countersubject_tables` and a regenerated
`data/mined/_corpus/countersubject_figures.yaml`; nothing in `counterpoint.cs_build_*` can carry
it, because the composer only reads what the mine emits. The caveat in
`cs_build_rhythm`'s docstring was corrected in the same commit: it had the two halves the wrong way
round, calling the pooled sibling tables the safe side.
