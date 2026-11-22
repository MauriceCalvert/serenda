# Richer blind test across the remaining Bach corpus

The exact score was **257/724 (35.5%)** and the family score was **317/724 (43.8%)**.
All 1,264 remaining preferred BWV movements received a prediction or explicit abstention.
The 540 movements with blank catalogue genre labels received 400 label proposals and
140 abstentions. They supply no reference labels for either accuracy score.

The [catalogue reassessment](genre_catalogue_reassessment.md) checks the separate
work-level labels and reports a second score with the fused BWV 582/1 span set aside.

## Population and method

The canonical preferred BWV roster held 1,318 movements. The 27 calibration movements
and the 27 previous holdouts were excluded. The new run used the same 27 labelled
reference profiles as the [nine-genre pilot](genre_holdout_expanded.md), checked for
equality before the run. Calibration examples from the same BWV work as a case in a
batch were omitted from that batch. The permitted menu grew to all 38 nonblank
catalogue genres plus `unclassified`.

The [predeclared protocol](genre_corpus_protocol.md) mapped the 38 labels to 16 families
before any classification sessions started. Its machine-readable family mapping had
SHA-256 `548bcca24c95b02e54e1c036e75a17795a6c6d3f60c696dd8194140bec0a4feb`.
The models did not receive that mapping.

Seventy-nine fresh Codex CLI calls produced 16 predictions apiece at low reasoning
effort, with up to 12 sessions concurrent. Each model saw anonymous feature fields,
the permitted labels and calibration examples. Python extracted features, assigned
the shuffled IDs, and scored the results. It checked all 1,264 unique prediction IDs
against the expected batches and verified the frozen family-map hash before opening
the catalogue answer key. There were no missing batches.

Fixed-metre movements use the prior richer measurements. For an aligned metre change,
bar-grid fields use the canonical local bar map and the material matcher continues to
use the original attack clock. If the initial metre is missing or a change falls
inside a bar, bar features are blank and durations can still be described in whole
notes or as fractions of the movement. A case may retain sounding, rhythmic and
transformation evidence even when it has no usable bar map.

## Scores

| Labelled cohort | Movements | Exact | Family | Abstained |
| --- | ---: | ---: | ---: | ---: |
| All | 724 | 257 (35.5%) | 317 (43.8%) | 90 |
| Label represented in calibration | 366 | 187 (51.1%) | 215 (58.7%) | 25 |
| Label without a calibration example | 358 | 70 (19.6%) | 102 (28.5%) | 65 |
| Fixed metre | 676 | 248 | 308 | 74 |
| Changes aligned to bar boundaries | 22 | 2 | 2 | 4 |
| Missing opening metre | 17 | 0 | 0 | 11 |
| Changes that fall inside a bar | 9 | 7 | 7 | 1 |

The scores count all 90 abstentions on labelled movements as misses. Macro-averaged
recall, with each genre or family given equal weight, is **18.2% exact** and **19.0%
family**. The most frequent exact label alone would have scored 136/724. The most
frequent family alone would have scored 189/724.

### What the results exposed

- **Imitative counterpoint was the strongest tested family**, with 160/189 family
  hits. Fugue had 102/136 exact and 119/136 family hits. Fourteen of its exact misses
  were fughetta calls. In BWV 860/2 both delayed streams agree with 31 attacks from
  the opening, over continuing counterpoint. The model called it a fugue.
- **Prelude covered many structural types.** The model identified 25/125. Common
  alternatives were sinfonia (19), toccata (18), fantasia (14) and invention (10).
  BWV 867/1 had a usable fixed metre, reliable gates, and a duration-doubt ratio of
  0.26%. Its chordal writing and sparse measured reuse drew an abstention. A steady
  figuration example does not represent this prelude texture.
- **The free sectional family still struggled.** It got 6/20 family and 3/20 exact.
  Three of the 14 fantasias were called toccatas. Of the three remaining movements
  labelled toccata, BWV 923a/1 was correct, BWV 969/1 was called sinfonia, and
  BWV 970/1 was called prelude. The full family score counts the first kind of
  confusion and exposes the other boundaries.
- **Ground-bass evidence was missing from the feature design.** BWV 582/1 and
  BWV 1004/5 both drew toccata. The former had a valid fixed metre, supported gates,
  and a 1.78% duration-doubt ratio. The model described the move from solo opening
  to ensemble texture. The reuse packet samples each stream's high contour and
  omits an explicit track of a recurring bass or harmonic ground through upper variations.
  BWV 582/1 includes both the passacaglia and fugue in one encoded span. The catalogue
  reassessment separates this composite from the single-form score.

### Source evidence and outright failures

All packets cleared the threshold of eight distinct usable attack times and all
returned a model result. This is coverage under the declared threshold. It does not
certify the source encodings. Across the full roster, 37 movements had no opening
metre and 13 had a change whose bar grid could not be certified. The labelled BWV
1069/1 overture had no opening metre and the corpus marked every inter-onset duration
as doubtful. The model abstained. BWV 1011/1 had an aligned metre change and was
classified correctly as a prelude.

Among labelled sources, the canonical inter-onset duration doubt ratio exceeds its
2% threshold in 328 movements. This group scored 97/328 exact. The remaining 396
scored 160/396 exact. These are descriptive splits across different mixes of repertoire.
The duration-doubt flag concerns inference of notated durations from inter-onset
intervals. Gate support is a separate source measurement. The classifier can fail on
a cleanly timed encoding when the packet omits the structure that distinguishes its genre.

### Unlabelled movements

Of the 540 movements without a catalogue genre, the most frequent model proposals were
sinfonia (72), fantasia (54), prelude (40), toccata (38), and fugue (29). For example,
the canonical movement-genre field for BWV 565/1 is blank. It received a toccata
proposal and was excluded from both scores.

## Results by family and genre

Counts are out of the movements in each row. The rightmost column counts the most
frequent incorrect assignment at that table's level.

| Family | Movements | Exact hits | Family hits | Most frequent wrong family |
| --- | ---: | ---: | ---: | --- |
| Imitative counterpoint | 189 | 132 | 160 | Free sectional (11), unclassified (11) |
| Prelude | 125 | 25 | 25 | Imitative counterpoint (35) |
| Running dance | 86 | 22 | 31 | unclassified (15) |
| Duple suite dance | 84 | 32 | 40 | unclassified (21) |
| Chorale | 83 | 24 | 24 | Prelude (16) |
| Measured triple dance | 77 | 17 | 28 | unclassified (12) |
| Lyric and pastoral | 27 | 0 | 1 | unclassified (5) |
| Free sectional | 20 | 3 | 6 | Imitative counterpoint (8) |
| Ceremonial opening or display | 12 | 1 | 1 | Free sectional (7) |
| Written double | 11 | 1 | 1 | Prelude (4) |
| Refrain form | 3 | 0 | 0 | unclassified (2) |
| Echo | 2 | 0 | 0 | Prelude (1), unclassified (1) |
| Ground variations | 2 | 0 | 0 | Free sectional (2) |
| Burlesca | 1 | 0 | 0 | unclassified (1) |
| Quodlibet | 1 | 0 | 0 | Free sectional (1) |
| Scherzo | 1 | 0 | 0 | Refrain form (1) |

| Genre | Movements | Exact hits | Family hits | Most frequent wrong label |
| --- | ---: | ---: | ---: | --- |
| fugue | 136 | 102 | 119 | fughetta (14) |
| prelude | 125 | 25 | 25 | sinfonia (19) |
| chorale | 83 | 24 | 24 | prelude (16) |
| courante | 43 | 15 | 21 | unclassified (7) |
| sarabande | 43 | 10 | 17 | unclassified (9) |
| gigue | 40 | 7 | 10 | fugue (7) |
| allemande | 39 | 28 | 28 | unclassified (5) |
| menuet | 28 | 7 | 8 | rondeau (7) |
| canon | 27 | 14 | 18 | unclassified (7) |
| bourree | 24 | 1 | 9 | unclassified (10) |
| gavotte | 19 | 3 | 3 | unclassified (5) |
| aria | 15 | 0 | 1 | allemande (2), fantasia (2), unclassified (2), chorale (2) |
| fantasia | 14 | 2 | 5 | toccata (3) |
| double | 11 | 1 | 1 | prelude (4) |
| sinfonia | 11 | 7 | 8 | toccata (1), gigue (1), unclassified (1), fughetta (1) |
| invention | 9 | 6 | 9 | duet (1), fughetta (1), canon (1) |
| overture | 9 | 1 | 1 | toccata (3), fantasia (3) |
| air | 6 | 0 | 0 | allemande (2) |
| siciliano | 6 | 0 | 0 | unclassified (2), prelude (2) |
| passepied | 5 | 0 | 3 | menuet (2) |
| duet | 4 | 1 | 4 | invention (2) |
| capriccio | 3 | 0 | 0 | fugue (2) |
| rondeau | 3 | 0 | 0 | unclassified (2) |
| toccata | 3 | 1 | 1 | sinfonia (1), prelude (1) |
| echo | 2 | 0 | 0 | prelude (1), unclassified (1) |
| entree | 2 | 0 | 0 | siciliano (1), fantasia (1) |
| fughetta | 2 | 2 | 2 |  |
| loure | 2 | 0 | 0 | unclassified (1), sarabande (1) |
| anglaise | 1 | 0 | 0 | air (1) |
| badinerie | 1 | 0 | 0 | unclassified (1) |
| burlesca | 1 | 0 | 0 | unclassified (1) |
| ciacona | 1 | 0 | 0 | toccata (1) |
| forlane | 1 | 0 | 0 | unclassified (1) |
| passacaglia | 1 | 0 | 0 | toccata (1) |
| polonaise | 1 | 0 | 0 | aria (1) |
| quodlibet | 1 | 0 | 0 | fantasia (1) |
| rejouissance | 1 | 0 | 0 | sinfonia (1) |
| scherzo | 1 | 0 | 0 | rondeau (1) |
