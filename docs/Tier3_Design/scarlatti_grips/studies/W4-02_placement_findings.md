===== summary

# W4-02 -- Where Scarlatti strikes chords: findings

2026-10-10. The study W4-01 designed, on all 69 sonatas, every metre, every onset (inner voices included): 53,446
onsets, 8,821 of them chords (two or more distinct pitches on one staff at one tick; 16.5%). Tools:
`tools/research/scarlatti_chord_placement.py` (Part A, the material), `tools/research/scarlatti_chord_context.py` (Part B, the context);
library `src/analysis/pattern/`; outputs `output\w4_placement*`, `output\w4_context_*` (not committed).
**Verified 2026-10-10** by an independent pass with its own code (S *Verification* below): two claims of the first
draft were overstated and are CORRECTED here; the tools were fixed and rerun.

**VERDICT: Scarlatti's chords are not placed at random, and not by bar-level averages. Three things decide them, in
this order of weight:**

1. **The material.** Chording belongs to a passage's material: where material returns, its chording returns with
   it. Across MORE THAN TWO BARS, an onset whose most similar earlier occurrence (fuzzy, transposed, in the local
   key) was chorded is a chord about ten times as often as one whose earlier occurrence was single: right hand 51.5%
   vs 4.8%, left hand 34.4% vs 2.9% (the verifier's past-only matcher: 49.4% vs 4.5%, 33.8% vs 3.0%); it survives a
   random same-beat partner, no chord in the previous two bars, rhythm-only matching (pitch adds beyond rhythm), and
   holds within 92-96% of sonatas. *Corrected:* the first draft's "58% / 47% of passage starts follow chorded
   material" was mostly bar-to-bar periodicity (about 60% of those partners lie within two bars) and its control was
   weak; counted over distant partners only, a chorded partner precedes about a quarter of all starts.
2. **Persistence.** Once begun, a chord passage continues along the pulse until a leap, a running figure or a
   harmonic standstill ends it (W1-07's 73.5% stay, confirmed and explained below).
3. **Accent, for the fresh starts.** A chord passage that neither continues one nor restates chorded material is
   rare: about 1-2% of the onsets where it could begin. It begins at an ACCENT -- in the score (twelve bars read, S
   *Reading*): the cadential 6/4 and V7 into a cadence, a suspension or dissonant arrival, and a NEW PHRASE opening
   right after a cadence (the left hand's repeated-chord accompaniment begins there). The miner's held-out rates are
   modest (right hand 4-14% against a base near 1%; left hand 14-35% against about 2%): an accent is where a start
   may happen, not a trigger. Where nothing is accented -- no harmony change, stepwise or
   passing motion, a 16th position, the other hand holding while this one runs -- a chord almost never starts (0 in
   thousands of onsets, replicated across sonata halves).

**Consequence for the grip planner:** its random stay/enter walk models only (2). It should decide chording per unit
of MATERIAL and restate the decision at the material's returns (1), start passages only at accents (3), and end them
where the line leaps or runs (2).

## Part A -- the material (fuzzy point-set patterns)

**Method** (W4-01 S Part A). Every onset is a point (tick, staff, scale step of its line pitch in the experts' local
key). Exact seeds by SIA / SIATEC and the Forth & Wiggins cover (min 6 points, gap 2,880 ticks, cover floor 0.02);
fuzzy occurrences by partial matching (P2), each translation matching at least 60% of a seed's points; aligned onsets
compared for chord status. The extra pitches of a chord are never part of a point, so chording cannot decide a match.
Control: each staff's levels shuffled before discovery (material destroyed, chord status and rhythm kept).

| | material | shuffled control |
|---|---|---|
| seeds / occurrences | 3,378 / 65,685 | 548 / 1,291 |
| onsets with an earlier aligned partner | 46,883 (87.7%) | 3,087 (5.8%) |
| aligned pairs, chord agreement vs null | 83.8% vs 81.3%, z 109 | 81.8% vs 82.0%, z -0.5 |
| RH passage starts: partner chorded / single / first statement | 58.0% / 32.0% / 10.0% (n 2,580) | 2.4% / 5.6% / 92.0% |
| LH passage starts | 47.0% / 31.1% / 21.9% (n 743) | 2.2% / 3.0% / 94.9% |

(The shuffled control mostly stops partners being FOUND, so it is no null for the share; the verifier's null -- a
random earlier onset at the same beat and distance class -- gives 49.8% / 39.8% for the share, against 57% / 38% with
its own matcher: the pooled share barely beats metric position. Over distant partners only it does: 67.7% chorded
against 37.5% / 34.9% at random. Starts with a partner, split (rerun): RH within two bars 65.2% chorded with the left
hand sounding (n 408), 71.2% with it silent (n 897); beyond two bars 60.8% (n 467) and 55.9% (n 551); LH 60.9% (n 248)
and 59.6% (n 332).)

Prediction from the most similar EARLIER partner, split by the staff's own previous onset (entering = previous single):

| | P(chord \| partner chord) | P(chord \| partner single) |
|---|---|---|
| RH, partner within 2 bars, entering | 74.5% (n 1,215) | 2.8% (n 14,451) |
| RH, partner more than 2 bars back, entering | **51.5%** (n 1,150) | **4.8%** (n 8,861) |
| LH, within 2 bars, entering | 62.1% (n 243) | 1.2% (n 8,166) |
| LH, more than 2 bars back, entering | **34.4%** (n 575) | **2.9%** (n 4,654) |
| RH / LH, more than 2 bars back, staying | 89.1% / 93.7% | 35.8% / 53.6% |

The distant rows are the clean test (a partner within two bars can be bar-to-bar persistence). Caveat: the shuffled
control keeps rhythm, and its few chance matches still show a weaker version of the effect (RH far entering 30.2% vs
9.3%, n 179 / 1,271) -- part of "material" is rhythmic texture (a chordal passage's own rhythm), not pitch identity.
32% of RH starts sit where the earlier occurrence was NOT chorded: the return is chorded afresh -- a variation, whose
place Part B describes.

## Part B -- the context (a discriminative miner, validated)

**Method.** 26 features per onset from the experts' layer and the notes (`analysis.pattern.pattern_context`: harmony
change and distance, root degree in the local key, chord type, inversion, applied, figured bass changes, the line's
role in the chord; cadence distance and type, phrase position, key relative to home; metric position, note value,
rhythm change, onsets in the bar; the line's motion in and out, register; the other staff now, its activity across
the onset, its previous chord; this staff's previous onset and previous bar; Part A's partner). Conjunctions of one to
three features mined on half the sonatas (odd / even movement IDs), kept only if they beat the best score of 10
within-sonata shuffles of the outcome AND their held-out Wilson bound excludes the held-out base rate; both folds
merged, up to 12 rules per list chosen to cover mostly different onsets. Upper-staff onsets with the lower staff silent
are excluded (7,599 onsets, 33.4% "chords": two notated voices or both hands on one staff, W1-07) -- a texture of its
own, not a hand's chord.

**Fresh starts** (`--fresh`: previous onset single, no chord in the previous bar, the material not chorded before).
Base rate: RH 0.9-1.7%, LH 2.0-2.2%. Rules raising it (train / held-out chord rate, sonatas):

- RH: within a bar of a cadence, on a pulse, after a LEAP UP (23% / 13%, 17 sonatas); a harmony change reached by a
  leap up in new material (13% / 21%, 25); the dominant left by a leap down (21% / 10%, 20); a downbeat two to three
  bars before a phrase ends (19% / 10%, 20) or opening a phrase (28% / 10%, 13); a V7 bar with a leap down (19% / 9%).
- LH: the bass about to REPEAT its note -- at a phrase start, on a downbeat, before a half cadence, in new material
  (30-34% / 25-35%, 11-24 sonatas); a leap down into a step up (22% / 24%, 24).

Rules lowering it to 0.0% on both halves (hundreds to 1,500 onsets each, 20-32 sonatas): no harmony change with
stepwise or third motion; no harmony change with a leap up away; the other hand holding while this staff moves in short
values; 16th positions (`finer`) in passing motion; a bar of 7 or more onsets (a running figure).

**Staying** (previous onset a chord): chords continue on PULSES, with repeated notes or stepwise motion, toward a
cadence (RH 95-100% where the base is 63-66%; LH repeated bass 94-97%); they stop at a leap down in, a leap up, a
running bar, or a 16th position (0-7%).

**With the material** (all onsets): every top rule raising the rate carries `partner=chord_*` -- the material
dominates once it is in the model (lifts 13-25 in held-out halves).

## Verification (independent pass, 2026-10-10; scripts in the session scratchpad `verify_w4/`)

Its own loader, an 8-onset window matcher in local-key scale steps (and a past-only variant that never sees the onset
or later), its own nulls. Verdicts:

- Basics (53,446 onsets, 8,821 chords): CONFIRMED exactly.
- The pooled share of starts following chorded material: CONFIRMED WITH CAVEAT -- 57.0% / 38.0% with its matcher, but
  mostly near partners, and a random same-beat partner gives 49.8% / 39.8%. Corrected above.
- The distance effect: CONFIRMED under every null and confound tried (table in the verdict). Pitch adds beyond rhythm:
  RH far, pitch partner chorded with rhythm partner single 57.4%, the reverse 15.3%.
- The zero rules: CONFIRMED (0 in 2,859 for the RH rule; 0 in 2,029 for the LH 16th rule, near-trivial -- the LH almost
  never chords off the half-beat grid; `finer` is a 32nd in 3/8, 6/8, 12/8, now documented).
- The LH bass-repeat accent rule: direction CONFIRMED, size NOT: 18.5% against a base of 3.1% (n 422), not 25-30%; the
  feature reads the next onset, so it partly describes the passage's own continuation.
- Bugs fixed: the miner ranked shown rules by the held-out lift (a selection leak inflating quoted held-out rates) --
  now by the training lift alone; `--fresh` checked only the previous bar -- now also earlier in the same bar
  (`this_bar`); Part A now splits starts by partner distance and by whether the lower staff sounds. Not changed: Part
  A's line pitch depends on the chord (a chord's top or bottom is the point) -- the verifier measured this leak as
  modest (its past-only matcher lands on the claimed values).
- Not checked by the verifier: the SIATEC seed sets themselves; the miner's rules beyond the three counted.

## Reading the cited bars (twelve, in the score)

Printed from the DB with both staves, the experts' labels and marks (scratch `score_bars.py`), bar before to bar after.

**Right-hand fresh starts sit on a HARMONIC EVENT, never on a neutral beat.**
- K46 b138: the cadential 6/4 and V7 (labels `V(64) V7`) take two-note chords on beats 2 and 2.5, and the IAC arrival
  in bar 139 is chorded on both beats -- the chords thicken INTO the cadence (while the left hand takes the 16ths).
- K50 b55: the V7 bar before a PAC: thirds on each beat over a G3 drone, the same figure that was single notes in bar
  54 -- chorded because it is the dominant before the cadence.
- K4 b12: `V(64) V7(4) V7` -> `i` (IAC) with a new phrase on the same bar: chords on the cadential 6/4 and then
  parallel thirds through the new phrase (bar 13 continues).
- K68 b47: `V2`, a dissonant arrival, struck as one held chord A4+F5 after a leap.
- K3 b51: `V(964)/iv` -- a 9-6-4 suspension chord G4+Eb5 on the downbeat, resolving into the IAC chord G4+Bb4.
- K10 b27: a new phrase (`i{`) straight after a half cadence and a 16th run: three sixths F4+D5, E4+C#5, F4+D5 --
  the texture CONTRASTS at the phrase boundary.

**Left-hand fresh starts open a NEW PHRASE right after a cadence, with a repeated-chord accompaniment.**
- K6 b18 (after an HC, `i{`): C4+Eb4+G4 struck on all three 8ths, and B-flat-D-G likewise in b19 -- the
  `C . C . C .` bar.
- K44 b109 (after `V}` and `V/iv{`): F4+C5 three times, then F4+Bb4 three times.
- K61 b37 (after a PAC, `{`): A2+E3, A2+A3 under the new phrase.
- K7 b40 (after a PAC, `}{`): octaves F2+F3, G2+G3 under IV ii6 V, the approach to the next cadence.

So the miner's "the bass repeats" is the symptom; the cause it points at is a TEXTURE CHANGE AT A PHRASE BOUNDARY
after a cadence -- the new phrase arrives with its accompaniment chorded. (Material: K21 b15-16 restate an I(64)
chord on beat 3 bar after bar. K1 b8 was cited by the first run, before upper-staff onsets with the lower staff silent
were excluded: its left hand is silent there.)

**Refined reading of the three causes:** chording is decided per PHRASE (at its start, often right after a cadence,
by contrast with what precedes), kept through the phrase along the pulse (persistence), thickened into cadences on the
cadential 6/4 and V7 and on suspensions (harmonic accents), and restated with the phrase's material when it returns.

## Prediction scorecard (held out by sonata; `tools/research/scarlatti_chord_predict.py`, output `output\w4_predict.txt`)

Nested ridge logistic models (one-hot features), fitted per population -- staff x previous onset single (ENTERING) or
chord (STAYING) -- on 4/5 of the sonatas and scored on the held-out fifth, rotated (5 folds, 69 sonatas); 45,847
onsets (upper staff with the lower silent excluded), 6,286 chords. M0 base rate per population; M1 + persistence
(`prev_bar`, `this_bar`); M2 + material (`partner`); M3 + every context feature.

| AUC (held out) | M0 | M1 | M2 | M3 |
|---|---|---|---|---|
| all onsets | 0.813 | 0.903 | 0.947 | **0.967** |
| ENTERING (a passage may start; 4.5% do) | 0.405 | 0.737 | 0.867 | **0.924** |
| STAYING (does it continue; 70.9% do) | 0.555 | 0.595 | 0.818 | **0.901** |

Log-loss against M0: -28% with the material, -40% with the context, in every population. Placing exactly as many
starts as Scarlatti did at the top-scored ENTERING onsets: 51.3% land on his (upper 52.6%, lower 49.4%; M2 alone
45.3%), against 4.5% at random. Calibration (M3, deciles): predicted 91.6% -> observed 89.7%; 31.9% -> 34.3%; 6.1% ->
6.9%; the lower five deciles predict and observe under 1%. Caveats: `motion_out` reads the line's next onset (known
to the generator, whose line precedes its grips); main effects only (no interactions beyond the population split).

**Reading:** the findings place chords well -- half of Scarlatti's own passage starts are recovered exactly, the rest
fall on onsets the model rates as likely, and almost none where it rates them impossible -- and the probabilities are
honest enough to be drawn from.

## What this study does not settle

- The per-piece DENSITY (how much chording a sonata has) is still a per-sonata habit (W1-07, W1-02): the accents say
  where a start may go, not how many a piece makes. Fresh-start rules reach only 10-35%: an accent is where a start
  can happen, not a trigger.
- Pairs of hands: the two staves were mined apart; how one hand's chord start relates to the other's is in the
  features (`other_now`, `other_prev`) but not studied as a joint plan.
- Owed: an independent verification pass (W2-02's convention), and reading a handful of the listed (K, bar) examples
  in the score.

===== headline_claims
[
 {"claim": "CORRECTED (verification): the pooled share of chord-passage starts following chorded material is mostly bar-to-bar periodicity; over distant partners only, a chorded partner precedes about a quarter of all starts and beats a same-beat random partner by 20-30 points",
  "value": "pooled RH 58.0% / LH 47.0% (verifier 57.0% / 38.0%; same-beat random null 49.8% / 39.8%); distant partners only: verifier 67.7% chorded vs 37.5% / 34.9% at random",
  "how_measured": "tools/research/scarlatti_chord_placement.py, all 69 sonatas: onsets = distinct pitches per staff and tick; points (tick, staff, local-key scale step of the line pitch); SIA/SIATEC seeds (min 6, gap 2880, cover 0.02) and P2 partial occurrences at theta 0.6; a passage start = a chord onset whose previous onset on the staff is single; partner = most similar earlier aligned onset"},
 {"claim": "Across a distance of more than two bars, a chorded earlier occurrence makes a chord ten times likelier",
  "value": "RH entering: 51.5% (n 1,150) vs 4.8% (n 8,861); LH: 34.4% (n 575) vs 2.9% (n 4,654)",
  "how_measured": "same; entering = previous onset on the staff single; far = |bar difference| > 2"},
 {"claim": "A fresh chord passage (no persistence, no chorded material) starts at an accent: a harmony change with a melodic leap on a strong position, near a cadence or a phrase boundary; in the left hand where the bass repeats",
  "value": "after the selection-leak fix, held-out: RH 4-14% against a base near 1% (11-20 sonatas); LH 14-35% against about 2% (the verifier's direct count of the bass-repeat rule: 18.5% vs 3.1%)",
  "how_measured": "tools/research/scarlatti_chord_context.py --fresh: 26 features per onset; conjunctions of 1-3 mined on odd/even movement halves; kept if above 10 within-sonata shuffle nulls and held-out Wilson bound excluding the held-out base"},
 {"claim": "Where nothing is accented a chord never starts",
  "value": "0.0% on both halves for: no harmony change with stepwise or third motion (n 1,600-2,800); other hand holding with short values (n ~2,000); 16th positions in passing motion; 7+ onsets in the bar",
  "how_measured": "same, LOWERS rules"}
]
