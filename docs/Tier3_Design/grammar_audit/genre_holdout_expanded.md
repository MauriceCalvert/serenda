# Nine-genre blind Bach test

The 12 original holdout movements scored **8/12** with four choices and **3/12** with
nine choices using the same summary features. Across all 27 held-out movements, the
summary scored **14/27** and the richer packet scored **20/27**. The richer packet
corrected six predictions, introduced no new misses among the previously correct
cases, and recovered **7/12** on the original movements.

The four-choice figure is this experiment's own run of the summary packet. The earlier
[four-genre holdout](genre_holdout.md) run scored 7/12 on the same cases; the two runs
differ on BWV 851/1 alone (toccata there, prelude here).

## Matched comparison

The four original genres were invention, fugue, prelude, and toccata. Sinfonia, canon
and fughetta supplied nearby imitative alternatives. Fantasia supplied a close
alternative for the freely sectional pieces. Allemande supplied a keyboard dance whose
two-stream continuity and figuration could also resemble some inventions or preludes.

The [four-genre holdout](genre_holdout.md) supplied the original calibration and test
rosters. The new selections below were fixed from catalogue metadata before measuring
them. A preferred fixed-metre corpus encoding was required. No BWV work occurs in both
calibration and test. The original WTC pairs remain grouped on one side of the split.

| Added genre | Labelled calibration | Anonymous holdout |
| --- | --- | --- |
| Allemande | 806/2, 812/1, 825/2 | 808/2, 815/1, 828/2 |
| Canon | 988/7, 1075/1, 1086/1 | 1074/1, 1080/22, 1087/5 |
| Fantasia | 537/1, 570/1, 904/1 | 542/1, 563/1, 918/1 |
| Fughetta | 899/2, 901/2, 907/2 | 900/2, 902/2, 908/2 |
| Sinfonia | 787/1, 791/1, 797/1 | 789/1, 794/1, 800/1 |

The four-option run used 12 labelled examples. Both nine-option runs used the same
27 labelled examples. In all three conditions the original 12 holdouts were presented
with the same anonymous IDs and grouped in the same batches. The wider option set
came with examples of those options, so the comparison measures the effect of widening
the task with examples. Within the nine-option test, the two conditions had identical
labels, calibration movements and batches. The richer packet retained all 12 original
measurements and added the features listed below.

All 22 Codex CLI sessions used low reasoning effort. Each classified three cases in a
fresh session and supplied a confidence grade and evidence sentence. The prompts
instructed the classifier to treat cases independently. Test rows carried only anonymous
IDs and features. There were no catalogue numbers, titles, paths, instrumentation,
explicit metre labels or source excerpts. The ordered entrance table lets the model
infer the number of encoded streams in the richer condition. The catalogue key was
joined only after the 66 predictions had been written.

## Added features

| Group | Measures provided to the classifier |
| --- | --- |
| Ordered entrances | First-attack delay in bars and as a fraction of the movement, earlier streams sounding at that instant, attack count from earlier streams in the following bar, head timing and exact pitch prefix, modal pitch-shift agreement within the first 16 timing-matched attacks, stream share of all attacks, and extent from first to last attack. |
| Material relations | Earliest matching eight-onset window per stream, with transposition, inversion and uniform time rescale as separate relations. Summaries give matches per 100 eligible windows, median lag, and up to six example edges labelled with both stream ranks and both time positions. Eligible windows use the highest pitch at each distinct onset and at least four distinct pitches. Several edges may share a window. |
| Texture and rhythm | Across six consecutive time spans, relative attack density, simultaneous-note share, median vertical span, within-stream chord share and quarter-of-bar alignment. Also includes exact actuator-grid agreement at separations of 1, 2, 4 and 8 bars, common inter-onset gaps and the four largest gaps with positions. |
| Closure | Corpus cadence detections with approximate bar position, cadence type, strength, final flag and confidence. If a movement has more than 12 detections, the packet includes the first six and last six. These are estimated arrivals and can miss phrase boundaries. |

The note queries use the same read-only preferred corpus surfaces and exact whole-stream
octave deduplication as the prior holdout. Cadence records come from `tCadence`, which uses
note evidence and key estimates. The packet excludes the corpus's template section labels
and authored movement classifications. Release gates support overlap only where available
without release doubt. Encoded streams can contain chords or divide what a player reads as
one line.

## Results

| Catalogue genre | Four-option summary | Nine-option summary | Nine-option richer |
| --- | ---: | ---: | ---: |
| Invention | 2/3 | 1/3 | 2/3 |
| Fugue | 2/3 | 1/3 | 3/3 |
| Prelude | 1/3 | 0/3 | 1/3 |
| Toccata | 3/3 | 1/3 | 1/3 |
| Allemande | | 2/3 | 3/3 |
| Canon | | 2/3 | 3/3 |
| Fantasia | | 2/3 | 2/3 |
| Fughetta | | 2/3 | 2/3 |
| Sinfonia | | 3/3 | 3/3 |
| Original 12 | **8/12** | **3/12** | **7/12** |
| All cases scored | **8/12** | **14/27** | **20/27** |

A baseline that used only the deduplicated stream count expected **6.5/27** correct. It
selected the calibration genre most often associated with that count and drew uniformly
among ties. Uniform guessing among nine choices expects **3/27**. The enlarged test was
balanced across labels and intentionally selected neighboring genres. It has only three
cases per genre. Each condition was run once and the original four groups reuse the
earlier holdout. The gain concerns the added groups of features together.

### What became distinguishable

- **BWV 849/2, fantasia to fugue.** The maximum exact opening match remains five attacks.
  The richer packet shows four successive entrances, each overlapping all previously
  introduced streams. Cross-stream transposition produces 30.7 relations per 100 tested
  windows, compared with 7.9 within streams. The classifier used this ordered activity.
- **BWV 848/2, fughetta to fugue.** Both later entries preserve all 32 opening attack times.
  The first preserves only one pitch in an uninterrupted exact prefix, yet 15 of its first
  16 pitches fit the same transposition. Counting only the prefix discarded the adjusted
  answer.
- **BWV 851/1, toccata to prelude.** The last stream arrives 24.75 bars after the first,
  but the two late streams together account for only 6% of the attacks. The main stream
  supplies 73%, and the most common inter-onset gap accounts for 98.8% of gaps. The
  enhanced packet distinguished the lightly staffed arrival from a sustained change
  of texture.
- **BWV 815/1, sinfonia to allemande.** The classifier cited the dominant stream's 71.6%
  attack share, no detected eight-onset cross-stream reuse, and a candidate authentic
  cadence near a mid-movement attack gap.

### What still overlaps

- Both nine-option packets assigned the BWV 566/1 toccata and BWV 844/1 toccatina to
  fantasia. The nine-option richer classifier recognized one of three toccatas. It
  recognized two of three fantasias. Shifted texture and delayed entries are shared
  evidence in this sample.
- The richer model changed BWV 773's label from fugue to canon. It cited recurring
  two-bar delay and a 32-attack exact answer. The features corroborate the local imitation
  even though the catalogue calls the movement an invention.
- Two of the three preludes remained wrong. BWV 848/1 again looked like an invention
  because of strong two-stream exchange. BWV 849/1 became a fantasia prediction. The
  steady-grid calibration examples covered one prelude pattern.

On a supplementary score that accepts either fantasia or toccata for those two genres,
both nine-option packets identify five of the six family members. This raises the summary
to 16/27 and the richer packet to 22/27. This grouping was considered after the results.
The exact catalogue scores remain the primary measure.

The same musical operation can occur under several labels. The results favor representing
which stream introduces or transforms material, how the operation is staged, and how much
of the piece it governs. They leave open how to distinguish a fantasia from a toccata
and which other prelude subtypes need separate examples.

## Individual predictions

| Anonymous | BWV | Catalogue | Four-option summary | Nine-option summary | Nine-option richer |
| --- | --- | --- | --- | --- | --- |
| Y01 | 900/2 | fughetta | - | toccata | fugue |
| Y02 | 1087/5 | canon | - | **canon** | **canon** |
| Y03 | 828/2 | allemande | - | **allemande** | **allemande** |
| Y04 | 778/1 | invention | **invention** | allemande | **invention** |
| Y05 | 789/1 | sinfonia | - | **sinfonia** | **sinfonia** |
| Y06 | 563/1 | fantasia | - | **fantasia** | **fantasia** |
| Y07 | 849/2 | fugue | toccata | fantasia | **fugue** |
| Y08 | 773/1 | invention | fugue | fugue | canon |
| Y09 | 844/1 | toccata | **toccata** | fantasia | fantasia |
| Y10 | 800/1 | sinfonia | - | **sinfonia** | **sinfonia** |
| Y11 | 1080/22 | canon | - | fughetta | **canon** |
| Y12 | 564/1 | toccata | **toccata** | **toccata** | **toccata** |
| Y13 | 851/2 | fugue | **fugue** | **fugue** | **fugue** |
| Y14 | 815/1 | allemande | - | sinfonia | **allemande** |
| Y15 | 918/1 | fantasia | - | invention | invention |
| Y16 | 794/1 | sinfonia | - | **sinfonia** | **sinfonia** |
| Y17 | 566/1 | toccata | **toccata** | fantasia | fantasia |
| Y18 | 848/2 | fugue | **fugue** | fughetta | **fugue** |
| Y19 | 902/2 | fughetta | - | **fughetta** | **fughetta** |
| Y20 | 908/2 | fughetta | - | **fughetta** | **fughetta** |
| Y21 | 848/1 | prelude | invention | invention | invention |
| Y22 | 849/1 | prelude | fugue | fugue | fantasia |
| Y23 | 542/1 | fantasia | - | **fantasia** | **fantasia** |
| Y24 | 1074/1 | canon | - | **canon** | **canon** |
| Y25 | 776/1 | invention | **invention** | **invention** | **invention** |
| Y26 | 851/1 | prelude | **prelude** | toccata | **prelude** |
| Y27 | 808/2 | allemande | - | **allemande** | **allemande** |
