# The gesture floor: is a composed set inside Bach's gesture region?

SG Session 4's owed half (`sg_engaging_subjects_solution.md` §6): "compose pieces from the new library and check
they sit in Bach's gesture region (`gesture_ruler`, a floor never a score, ruling 2026-07-11)". Built 2026-09-16 on
`s/sg-ruler-floor`. Every number here is reproduced by
`tools/analysis/gesture_floor_measure.py` (runbook §6a) unless marked as a scratch measurement.

---

## 0. Verdict

1. **The ruler holds on `canonical.db`, with one correction.** It separates Bach from Telemann (leave-one-out 85.8%,
   p < 0.001) and does not separate Bach from himself (random halves 50.7%). ORDER holds only for the vector's TONAL
   histograms, which collapse to chance under a contour scramble. The whole vector's separation survives the scramble
   (81.7%), because its rhythm histograms are duration shares, and a scramble moves durations between slots without
   changing their shares.
2. **Neither suggested decision rule is a floor on its own.** "The set's nearest region is Bach's" passed Bach's own
   notes re-ordered into scalar runs every time. "The set separates from Bach no more than Bach from himself", read
   as random halves of Bach, refuses Bach's own inventions.
3. **The floor is both, recalibrated.** PASS when Bach's region is the nearest composer region (NEAREST) AND the set's
   centre sits no farther from Bach's than his farthest catalogued genre sits from the rest of his music (INSIDE).
   Every distance discounts the sets' sampling scatter. INSIDE reads Bach with his written-out ornaments signed,
   because a composed `.note` carries none.
4. **The composed inventions FAIL** (§8), on both conditions. The failure is systemic and was predicted before
   composing. Their melody leaps inside almost every four-note span, with few turns or sequences, and their bass
   holds and re-strikes notes where Bach's runs. They sit about equally near Telemann, Handel and Bach, and
   farther from Bach's centre than any of his genres. The operator heard three of them as "all very pleasant", so
   the verdict stands as a provenance note and changes nothing: #0437, closed wontfix by his ruling. The six
   refused seeds are #0438, and the local faults he heard are #0439.

---

## 1. What the floor had to answer

The design names the question and four missing pieces: a decision rule that is a floor and not a score; the ruler
re-validated on `canonical.db` (its corpus battery read the retired `bach.db`); a rejecting fixture for the composed
side (E007); and a composed set big enough to have a centre.

The instrument is the ruler's 29-d vector (`gesture_features`): per voice, the shares of six tonal shapes over sliding
four-note windows (ascent, descent, turn, neighbour, leap, repeat) and of six rhythm classes (run, sustain, dotted,
syncope, plain, other); each voice's sequence fraction; and three coordination features (onset sync, register gap,
density ratio). A region is one vector per clean two-voice piece. Bach's is the 258 preferred two-actuator movements
of `canonical.db` that state a key; the composer regions are the legacy DBs' two-track pieces.

## 2. The ruler, re-validated on canonical.db

Part A of the measurement tool. Feature groups separately, real and contour-scrambled, as distance / permutation p /
leave-one-out balanced accuracy:

| Bach vs | group | real | scrambled |
|---|---|---|---|
| Telemann (49) | tonal (12) | 1.19 / 0.002 / 72.6% | 0.55 / 0.378 / 54.6% |
| | rhythm (12) | 1.75 / 0.000 / 82.3% | 1.51 / 0.000 / 87.0% |
| | sequence (2) | 0.06 / 0.914 / 44.6% | 0.26 / 0.252 / 57.7% |
| | coordination (3) | 0.17 / 0.726 / 56.4% | 0.17 / 0.733 / 55.4% |
| | **all (29)** | **2.12 / 0.000 / 85.8%** | **1.64 / 0.000 / 81.7%** |
| Handel (40) | tonal | 1.12 / 0.004 / 67.6% | 0.60 / 0.366 / 51.8% |
| | rhythm | 1.53 / 0.000 / 69.1% | 1.70 / 0.000 / 70.5% |
| | all | 2.00 / 0.000 / 73.9% | 1.90 / 0.000 / 68.0% |
| Pachelbel (31) | tonal | 1.42 / 0.000 / 64.8% | 1.23 / 0.012 / 52.6% |
| | rhythm | 2.85 / 0.000 / 82.3% | 3.13 / 0.000 / 80.9% |
| | all | 3.28 / 0.000 / 82.6% | 3.46 / 0.000 / 80.1% |

Bach against himself, twenty random halvings: leave-one-out mean 50.7%, max 58.1%.

MUST-FLAG and MUST-NOT-FLAG hold. ORDER, as the archived method stated it ("contour-scramble collapses the
separation", proven on `all.db` as p 0.009 to 0.16), holds for the tonal group and fails for the whole vector.
Scrambled, the tonal group's accuracy falls to chance against all three composers (72.6 to 54.6, 67.6 to 51.8,
64.8 to 52.6). Its significance vanishes against Telemann and Handel, and against Pachelbel only weakens (p 0.012). That is not a defect of `canonical.db`. The rhythm group measures duration shares, which no
contour scramble can move, and on this corpus those shares differ between composers: Bach's canonical durations are
inter-onset intervals recovered onto the notated grid, and the legacy DBs' are gate times quantised onto it. The sequence
fraction, the vector's named "order feature", separates nobody. `tests/gesture_ruler_test.py` now reads
`canonical.db` and asserts the tonal collapse (real p < 0.05 < scrambled p) beside the whole vector's weaker
check (scrambled accuracy below real).

What this means for a floor: the ruler is a composer-texture separator whose order-borne evidence is the tonal half.
A floor built on the whole vector is order-sensitive only if its decision rule makes the tonal half count, which is
§4's question.

## 3. Two readings of Bach

A composed `.note` records notes as the engine composes them: an ornament is a sign on its note, never notes.
`canonical.db` records what the source MIDI holds, written-out trills included (#0235). Read through
`analysis.io.canonical_stream` (the one place the corpus becomes engine-shaped notes), Bach's region loses 2.1% of its
notes, 133 of its 258 movements change, and its centre moves 0.51 on the gesture scale (scratch measurement), toward
leaps and away from turns, neighbour windows and the sequence fraction a trill's repeated two-note cell inflates.
Those are the features on which composed pieces differ from Bach, so the comparison must be like with like.

- **INSIDE reads Bach signed** (`gesture_signed_region`): it compares the set with Bach alone.
- **NEAREST reads every composer as the corpus encodes it**, Bach included (`gesture_regions`). The legacy DBs cannot
  be signed: their durations are gate times quantised onto the note-value grid, so their ornaments no longer carry
  the off-grid values the collapse recognises, and a composer comparison must read all composers in one encoding.

## 4. The decision rules, measured before one was chosen

Part B of the measurement tool, on sets whose answer is known, 20 pieces each, 200 draws. Bach sets are left out of
the Bach they are judged against. Composer sets are left out of their own region. "Noodled" is Bach's own notes
with each voice's bar re-ordered into a run (up in odd bars, down in even): his rhythm, register and harmony with the
contour of a scale exercise, the failure the SG campaign exists to fix. The four rules:

- **NEAREST:** Bach's region is the nearest.
- **R2:** the centre shift is within the largest shift of the random Bach sets. This is "no more than Bach from
  himself" in the random-split sense.
- **INSIDE:** the centre shift is within Bach's farthest genre.
- **FLOOR:** NEAREST and INSIDE.

| proxy | NEAREST | R2 | INSIDE | FLOOR | centre shift, mean [min, max] |
|---|---|---|---|---|---|
| Bach, random sets | 200/200 | 200/200 | 200/200 | 200/200 | 0.29 [0.00, 1.67] |
| Bach, contour-scrambled | 0/200 | 0/200 | 0/200 | 0/200 | 4.22 [4.05, 4.64] |
| Bach, noodled | **200/200** | 0/200 | 0/200 | 0/200 | 4.69 [3.69, 5.56] |
| Telemann sets | 0/200 | 0/200 | 167/200 | 0/200 | 2.13 [1.71, 2.58] |
| Handel sets | 0/200 | 113/200 | 199/200 | 0/200 | 1.64 [1.05, 2.29] |
| Pachelbel sets | 3/200 | 0/200 | 0/200 | 0/200 | 3.38 [2.83, 3.96] |

R2's bound is 1.67; INSIDE's, over all of Bach signed, is 2.27. Bach's catalogued genres (at least ten two-voice
movements each), each judged against the Bach it is left out of, with INSIDE's bound then set by the other genres:

| genre (movements) | nearest (margin over 2nd) | shift | INSIDE bound without it | R2 | FLOOR |
|---|---|---|---|---|---|
| allemande (17) | bach (+0.37) | 2.27 | 2.07 | fail | **fail** |
| bourree (10) | handel (+0.39) | 2.16 | 2.24 | fail | **fail** |
| courante (16) | bach (+0.88) | 0.78 | 2.27 | pass | pass |
| gigue (18) | bach (+0.82) | 0.00 | 2.31 | pass | pass |
| invention (15) | bach (+0.70) | 1.77 | 2.25 | fail | pass |
| menuet (17) | bach (+0.46) | 1.76 | 2.34 | fail | pass |
| prelude (34) | bach (+0.27) | 1.68 | 2.44 | fail | pass |
| sarabande (16) | bach (+1.29) | 1.49 | 2.30 | pass | pass |

What the table says, rule by rule:

- **NEAREST alone is blind to limbo.** A nearest region exists however far away it is. It passes noodled Bach
  200 times in 200, and it refuses scrambled Bach only because Handel's region happens to sit nearer the scrambled
  cloud. With Pachelbel as the only rival, the same scrambled sets passed NEAREST 200 times in 200 (scratch
  measurement).
- **R2 is miscalibrated for coherent music.** A random Bach set mixes his genres, so its centre sits on his. A
  coherent body of his music does not, and R2 refuses five of his eight genres, his inventions among them (1.77
  against 1.67). It refuses every Telemann and Pachelbel set, but passes 113 Handel sets in 200. Centre distance
  measures genre as much as composer, so a bound drawn from random halves is a bound on genre-mixing, not on Bach.
- **INSIDE alone cannot tell Telemann or Handel from Bach.** Their 20-piece sets sit inside Bach's genre spread.
  NEAREST refuses them.
- **The conjunction** passes every random Bach set and six of his eight genres, the inventions with room (NEAREST
  by 0.70, INSIDE 1.77 against 2.25). It refuses every scrambled and noodled set and every Telemann, Handel and
  Pachelbel set.

## 5. The rule

`analysis.gesture.gesture_floor.judge`, for a composed set of at least `MIN_SET` = 10 two-voice pieces:

```
NEAREST  membership(set, {bach: Bach as encoded} + roster)[0] == bach
INSIDE   shift(set, Bach signed) <= max over Bach's catalogued genres G with >= 10 movements of
         shift(G signed, rest of Bach signed)
shift(a, b) = sqrt(max(0, |c_a - c_b|^2 - tr(S_a)/n_a - tr(S_b)/n_b)), on a and b's pooled z-scale
PASS     NEAREST and INSIDE
```

- **Why the scatter discount.** Two sets of one music have a raw centroid distance equal to their sampling scatter,
  not zero, and it shrinks as the sets grow. Raw distances made a 10-movement genre (the bourrées, 2.68) look farther
  from Bach than a 15-movement one, and put random 10-piece Bach sets as far as 3.38 away. The discounted shift is
  the unbiased estimate of how far apart the two musics' centres really are.
- **Why the farthest genre.** "Bach from himself" has to mean coherent bodies of his music, the thing a composed
  set of one genre is. A genre with fewer than ten two-voice movements is too small to have a centre, and so is a
  withheld genre (`''`).
- **Why ten.** It is the smallest set whose operating characteristics were measured. At ten pieces NEAREST still
  passed 97% of random Bach sets (scratch measurement). A smaller set, a smaller Bach genre and a smaller composer
  region are all refused rather than judged.
- **The roster** is every legacy DB with at least ten two-voice pieces: Telemann 49, Handel 40, Pachelbel 31,
  Vivaldi 18 and Rameau 16. Purcell (9), Scarlatti (4) and Corelli (0) cannot be regions. `bach` and `canonical`
  are refused as roster names: `bach.db` is retired, and `canonical.db` is the region judged against.

## 6. What the floor does not catch

- **Taste.** A PASS is not an audition and never ranks pieces (ruling 2026-07-11). The ear stays final.
- **Everything outside the 29 features:** harmony and its rhythm, cadences, the key journey, form, the register plan,
  counterpoint correctness (the checker's job) and subject identity. The sequence fraction does not even separate
  Bach from Telemann (44.6%), so motivic working is effectively unmeasured.
- **Genre.** "Inside Bach's two-voice region" is not "sounds like his inventions". A set of composed inventions that
  reads like his gigues or preludes passes.
- **One piece.** A set's centre can pass with outliers inside it. The floor never judges a single piece.
- **Contour deviation smaller than Bach's own genre spread.** INSIDE's evidence against order is gross: noodled and
  scrambled sets sit near 4 or more against a bound of 2.27. A set whose contour is wrong by less than his genres
  differ from one another passes, and the rhythm half, being duration shares, is order-free by construction.
- **The edge of Bach's spread.** The bound is his farthest observed genre, so a new body of his music a little more
  idiosyncratic than any catalogued genre would fail. Left out, two of his eight genres fail: the allemandes on
  INSIDE (2.27 against 2.07 from the other genres), the bourrées on NEAREST (Handel by 0.39) (§4).
- **Composers outside the roster.** NEAREST distinguishes Bach only from the five regions above, all recorded as MIDI
  performances with gate-quantised durations and ornaments written out. It compares ornament-free composed notes
  with every composer's encoding alike.
- **Metre.** Bach's region mixes 4/4 with 3/8, 9/8 and 12/8. A 4/4-only set shows fewer dotted and plain values by
  construction: a 12/8 dotted crotchet is six sixteenths, which the classifier reads as dotted.
- **More than two voices.** `feature_vector` drops anything but a clean two-voice texture, so sinfonias and
  three-voice canons are not measured.

## 7. Fixtures (E007)

`tests/gesture_floor_test.py`. **Unit tier, no corpus:**

- A set drawn like Bach passes.
- A set drawn like the other composer is refused by NEAREST.
- A set on the far side of Bach is refused by INSIDE, although Bach is nearest.
- The scatter discount is exactly zero on a constructed pair whose centre offset equals its scatter, while the raw
  distance is not.
- Undersized sets, a roster naming `bach`, an undersized region, and withheld or small genres are refused rather
  than judged.
- The composed-set reader returns the vector of its own rows, reports a dropped piece by stem, and refuses a
  `.note` without its `.brief`.

**Corpus tier, main checkout or `SERENDA_CORPUS`:**

- Bach's inventions, left out, pass.
- A Telemann set fails.
- The inventions noodled into runs fail on INSIDE.
- The inventions contour-scrambled fail on INSIDE.
- A directory of twelve scale exercises, written as a compose writes them and read back through
  `note_set_vectors`, fails. This is the composed side's rejecting fixture.

`tests/gesture_ruler_test.py`'s corpus tier reads `canonical.db` (§2).

## 8. The composed set

### 8.1 Plan and prediction (written before composing)

**Plan.** 24 inventions (`--genre invention`), in 12 major and 12 minor keys, with seeds `1000 + 21 i` so the
seed-indexed draw spreads over each mode's listed span of the committed complex frame `4-4_1bar_bar_2v`. They run
`--mechanical --no-pdf`, one `--out` each, and are gathered into one floor directory.

**Grounding.** Prediction aid only, not acceptance (E008). The feature profile of the 39 composed invention `.note`
files already in the main checkout's `output\`, from earlier builds, differs from Bach mostly in the melody's tonal
windows:

| feature | profile | Bach | pooled z |
|---|---|---|---|
| leap windows | 0.88 | 0.67 | +1.34 |
| turns | 0.03 | 0.10 | -1.08 |
| descents | 0.03 | 0.09 | -1.04 |
| neighbour | 0.04 | 0.08 | -0.76 |
| ascents | | | -0.58 |
| melodic sequence fraction | 0.018 | 0.058 | -0.65 |
| syncopes, both voices | | | +0.5 to +0.6 |

Rhythm otherwise and coordination sit near Bach. Ornament-signed Bach narrows the turn, neighbour and leap gaps by a
fraction of each.

**Prediction.**

- **Pieces.** 20 to 24 of 24 seeds produce a `.note` (an L030 episode rejection leaves none). Errors are not this
  floor's gate: 30 to 60% of the pieces are predicted to carry checker errors (E010).
- **Carriers.** The largest are the melody's leap share (+), its turn, descent and neighbour shares (−) and its
  sequence fraction (−), with syncope (+) the largest rhythm carrier. A carrier list led by rhythm or coordination
  features would be a surprise and stop the session.
- **INSIDE.** The centre shift is about 2.3 ± 0.4 against a bound of 2.27: at the edge.
- **NEAREST.** Uncertain. The extra syncopes and missing dotted values point toward Telemann, whose sets differ
  from Bach's most there, while the leap saturation points away from every region. Predicted: Bach nearest, Telemann
  second, by a small margin.
- **Verdict.** More likely FAIL than PASS (about 60:40), carried by INSIDE. That would place the composed inventions
  just outside Bach's region, in the direction of a leap-saturated melody with few stepwise spans. That is the opposite
  of the noodle direction the SG campaign feared.

### 8.2 Result

**Composed.** 18 of 24 seeds produced a piece. Six were refused (#0438): three were sanctioned L030 episode
rejections, and three were by-construction assertions (a crossed sixteenth reaching the emit gate twice; a
dominant-pedal band narrower than an octave once). Six of the 18 carry checker errors; 12 are error-clean.

**Floor, all 18** (`output/gesture_floor/floor_inventions.txt`):

```
GESTURE FLOOR: FAIL  (18 composed pieces; dropped: none)
  NEAREST NO   telemann 2.58 | handel 2.64 | bach 2.67 | pachelbel 4.07 | vivaldi 4.45 | rameau 5.16
  INSIDE  NO   centre shift 2.43 against Bach's farthest genre 2.27
          genres: allemande (17) 2.27, bourree (10) 2.16, courante (16) 0.78, gigue (18) 0.00,
                  invention (15) 1.77, menuet (17) 1.76, prelude (34) 1.68, sarabande (16) 1.49
          ornament groups the collapse left as notes: 3132
  carriers (set minus Bach, pooled z): mT_leap +1.09, mT_turn -0.93, mT_descent -0.86, mT_neighbour -0.85,
           mSeq -0.64, bT_repeat +0.61, mT_ascent -0.53, bR_syncope +0.49
```

**Floor, the 12 error-clean pieces.** FAIL the same way: Telemann 2.61, Handel 2.72, Bach 2.79; shift 2.54. The
carriers are the same, with the bass's repeated notes grown to +1.00.

**Against the prediction:**

| predicted | measured | |
|---|---|---|
| carriers led by melody leap (+), turn, descent, neighbour (−), sequence (−), syncope (+) | exactly those, in nearly that order, plus the bass's repeated notes (+0.61) | held |
| INSIDE shift 2.3 ± 0.4 against 2.27 | 2.43 | held |
| NEAREST: Bach narrowly, Telemann second | Telemann 2.58, Handel 2.64, Bach 2.67 | missed, on the side named as plausible: a near-tie |
| verdict FAIL, about 60:40 | FAIL on both conditions | held |
| 20 to 24 of 24 seeds produce a piece | 18 | missed (#0438) |

The miss on NEAREST is inside the stated uncertainty, not outside the understanding: the three regions sit within 0.09
of each other. The refusal count was a guess with nothing measured behind it, and it was wrong.

**Per piece (diagnosis, not the floor).** The deviation is systemic. Every composed melody holds a leap in 75% to 95%
of its four-note spans (Bach's inventions average 68%). Every composed bass sets long notes off the beat more often
than any of Bach's fifteen invention basses does, and half re-strike notes more than any of them (#0437 has the
table). In words: the composed inventions' upper voice leaps almost everywhere and rarely turns, steps through a
scale fragment or repeats a figure a step away, and their lower voice holds and re-strikes notes, often from off the
beat, where Bach's invention basses run.

**What it means.** This is not the failure the SG campaign feared. The composed set sits nowhere near the noodle
controls (4.69), and it is not the subject library's runs: a one-bar subject is one bar of a 37-bar piece. It is a
texture the whole piece carries. The floor is a provenance floor, not the ear (ruling 2026-07-11): this FAIL says the
texture is not Bach's by the one order-borne measure the project keeps.

**The ear (operator, 2026-09-16).** He listened to three pieces chosen at the carriers' extremes: Eb/1084, F/1168
and C/1336. His verdict: "they are all very pleasant". He named four local faults, and none is the floor's texture:
the exposition's countersubject plunging under the answer at Eb/1084 bar 2 (#0408, fixed on master after this set
was composed), and an episode hole, a clashing
pivot and a register dip (#0439). The floor and the ear disagree here in the way a provenance floor may: a texture
measurably unlike Bach's is still heard as pleasant. Ruled: the verdict stands as a provenance note and nothing
is changed to move it (#0437, wontfix).

## 9. Files

| file | role |
|---|---|
| `src/analysis/gesture/gesture_floor.py` | the rule: `centre_shift`, `genre_shifts`, `judge`, `FloorVerdict` |
| `src/analysis/gesture/gesture_signed_region.py` | Bach's region with his ornaments signed |
| `src/analysis/gesture/gesture_note_set.py` | a compose `--out` directory as vectors, each tonic read from its `.brief` |
| `src/analysis/gesture/gesture_regions.py` | `region_by_unit`, the keyed region, beside `load_region` |
| `src/analysis/io/movement_genre.py` | every movement's catalogue genre in one read |
| `tools/analysis/gesture_floor_cli.py` | the floor for one composed directory; exit 0 PASS, 1 FAIL |
| `tools/analysis/gesture_floor_measure.py` | §2 and §4, reproduced |
| `tests/gesture_floor_test.py`, `tests/gesture_ruler_test.py` | §7 |
