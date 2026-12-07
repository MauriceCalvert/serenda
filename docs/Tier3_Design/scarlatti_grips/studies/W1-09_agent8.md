> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== report
## Verdict
In the 22 single-metre 3/8 sonatas, Scarlatti's chords are mostly beat-level dyads (3rds and 6ths) in the right hand, and 3rds, octaves and triads in the left. They come in whole passages and are spread very unevenly across sonatas. Almost half the right-hand chords sound while the left-hand staff is silent. G3c has 0 chords in either hand (RH 0/1123 onsets, LH 0/675).

The four G3c pieces match the corpus on note density, the RH:LH onset ratio (1.70 vs 1.69) and the median distance between the hands (16 vs 16 semitones). What separates them from the corpus is what each hand does. Ranked by gap, ignoring chords:
1. The left hand plays broken triads where the corpus plays a bass line.
2. The right hand has no wide leaps and no long scales.
3. The left hand never rests and never changes texture.
4. Both hands use a narrow compass.
5. The pieces are about half the length of a 3/8 sonata.

## 0. Data facts (checked, not assumed)
- **Movements:** 69 in total; 66 have a single metre. Three were skipped because their metre changes in `tMovementMetre` (K31, K33, K51).
  - 3/8 = 22: K2 5 6 7 10 17 21 32 36 44 48 50 55 57 62 65 68 76 94 96 97 98.
  - 3/4 = 9: K8 27 34 40 69 75 87 92 99.
- **Junk:** `tNoteJunk` has 0 rows, so excluding junk changes nothing.
- **Timing:** ppq is 1440 in every file.
  - The gate (release − onset) equals the inter-onset interval (`Duration`) for 60141/63979 notes (94.0%). It is longer for 3615 and shorter for 223.
  - So the gate is the notated length; the held-note cases are two notated voices on one staff.
- **Hands:** one actuator per staff. Upper = the actuator with the higher mean pitch.
- **Zero-length notes:** every note with a gate of 0 duplicates the pitch of another note at the same onset. That is two voices sharing a key, cut by the transcription's overlap rule.
  - Counts: 3/8 RH 8, LH 11; 3/4 RH 43; all metres RH 159, LH 51.
  - They inflate the "2+ notes" chord count. A stricter count (2+ distinct pitches) is in §1.1.
  - The DB has no grace-note relation. `tNoteDeco` holds only melodic and degree fields.
- **`tScoreChord.chord_type`:** M 5686, m 3531, Mm7 1395, o 1229, mm7 142, o7 125, %7 (half-diminished) 102, MM7 57, mM7 7, It 5, + 4.
  - Chord members = `root_pc` + the type's template (the mapping is `_QUALITY` in `src/corpus/tools/canonical/interpret_score_labels.py`).
  - 1661/12283 labels carry parenthesised suspensions or added tones, so template membership is approximate for those.
- **`tScoreMark`:** phrase `{` 577, `}` 581, `}{` 418; cadences PAC 358, HC 250, IAC 149, DC 31, EC 21.
- **Spelling data:** `tNoteRole` gives every note `local_key`, `local_degree` and `local_inflection` (method `harmony+deco`, derived over the expert keys).
- **Staff is not always hand.** When the lower staff is silent, 130/820 (15.9%) of upper-staff chords span 15 semitones or more, so both hands are probably on the upper staff. When the LH sounds, the figure is 6/930 (0.6%).

## 1. Chords in the corpus
**Definition:** 2+ notes of one actuator at the same `onset_tick`.

### 1.1 Rate (chord onsets / onsets)

| | RH, 2+ notes | RH per sonata | LH, 2+ notes | LH per sonata |
|---|---|---|---|---|
| **3/8** | 1750/11228 = 15.6% | median 11.0% [Q1 2.9, Q3 20.3; max 36.5] | 1212/6604 = 18.4% | median 16.1% [5.6, 31.0; max 58.2] |
| **3/4** | 429/3280 = 13.1% | median 4.9% [3.2, 17.7; max 38.5] | 567/1522 = 37.3% | median 41.3% [22.6, 50.5] |
| **all (66)** | 5480/32277 = 17.0% | median 13.0% [3.1, 26.8; max 71.2] | 3207/18124 = 17.7% | median 15.6% [3.4, 30.5; max 76.9] |

Strict count (2+ distinct pitches):
- 3/8: RH 1743/11228 = 15.5%, LH 1202/6604 = 18.2%.
- 3/4: RH 387/3280 = 11.8%, LH 551/1522 = 36.2%.
- All: RH 5323/32277 = 16.5%, LH 3158/18124 = 17.4%.

**Chords are concentrated, not even (3/8):**
- RH: 8 of 22 sonatas are under 5%. The top quarter (K96, K7, K21, K97, K17) holds 1107/1750 = 63.3% of chord onsets.
- LH: 4 of 22 are under 5%. The top five (K44, K57, K96, K62, K97) hold 677/1212 = 55.9%.
- Bars containing a chord, per sonata: RH median 25.3% [7.5, 41.6]; LH 18.8% [8.9, 35.8].

### 1.2 Shape (3/8; 3/4 and all metres pooled are the same picture)
- **RH size:** dyads 1609/1750 (91.9%), 3 notes 96, 4 notes 45.
  - Dyad intervals: 3rd 696/1609 (43.3%), 6th 416 (25.9%), octave 164 (10.2%), 10th 71, 5th 64, tritone 51, 7th 43, 4th 41.
- **LH size:** dyads 951/1212 (78.5%), 3 notes 237 (19.6%), 4+ notes 24.
  - Dyad intervals: 3rd 384/951 (40.4%), octave 334 (35.1%), 6th 80, 5th 78.
  - Chords of 3+ notes (261): 3 distinct triad tones 147 (56.3%), a 7th or added tone 96, a doubled dyad 17.
  - As shares of all LH chords: octave dyads 27.6%, 3rd/6th dyads 38.3%, 3+ notes 21.5%.
- **Chord tone against the line note:**
  - RH, below the top (1936 tones): 3rd 38.1%, 6th 24.3%, octave 11.3%, 10th 5.8%, 5th 4.5%, tritone 4.0%, 4th 3.7%.
  - LH, above the bottom (1499 tones): 3rd 34.1%, octave 23.8%, 6th 15.1%, 5th 11.1%.
- **One-hand span:** a span of 12 semitones or less covers (670+924)/1750 = 91.1% of RH chords and 1203/1212 = 99.3% of LH chords.

### 1.3 Which note is the line?
- **LH = bottom: strongly supported.** The chord's bottom pitch class equals the DCML bass for 1042/1212 (86.0%) chords; the top does for 284/1212 (23.4%). All metres: 2912/3207 vs 911/3207.
- **RH = top: only moderately supported.**
  - Chord to chord, the outer voices move in parallel in 681/919 (74.1%) cases. Repeated chord 10.3%, contrary 9.9%, inner pedal 2.9%.
  - For an isolated chord, a neighbouring single note lies within a step of the top in 358/1240 cases and of the bottom in 258/1240.
  - About 20% of RH chords are a slow melody note on top of a moving lower figure in the same hand (K6 bars 13-15), where the bottom carries the figure.
- **Duration ("same length as the line note"):**
  - 3/8 RH: every tone has the line note's gate in 1109/1750 (63.4%). A lower tone outlasts the top in 289 (16.5%); the top outlasts in 352 (20.1%). Per sonata: median 70.4% [58.2, 85.3].
  - 3/8 LH: 1109/1212 (91.5%), per sonata median 94.7%.
  - All metres: RH 3334/5480 (60.8%), LH 2816/3207 (87.8%).

### 1.4 Where chords go (3/8)
- **On the 8th-note pulse.** Share of onsets at each position that are chords:

  | Position | RH | LH |
  |---|---|---|
  | Downbeat | 571/2260 = 25.3% | 560/2170 = 25.8% |
  | Other beats | 1053/4441 = 23.7% | 600/3028 = 19.8% |
  | Off-beat | 126/4527 = 2.8% | 52/1406 = 3.7% |

- **Longer notes.** The line note of an RH chord is an 8th 65%, a 16th 19%. Single RH notes are 16ths 55%, 8ths 20%, shorter 20%. LH chords are 8ths 70%, a quarter or a full bar 20%.
- **In passages, not alone.**
  - P(bar has an RH chord) = 791/2565 (30.8%). After a chord bar it rises to 575/790 (72.8%). Mean run of chord bars 3.63 (219 runs).
  - LH: 605/2565 (23.6%), rising to 446/602 (74.1%); mean run 3.75 bars.
  - Within a hand, 1129/1750 RH chord onsets (64.5%) sit in runs of 2+ consecutive chord onsets, but 621 of the 831 runs are single chords. LH: 1119/1212 (92.3%) are in runs.
- **Not attracted to cadences.**
  - Chord rate in phrase-end bars (bars holding `}` or a cadence mark): RH 201/1365 (14.7%) against 15.7% elsewhere; LH 86/820 (10.5%) against 19.5%.
  - At the cadence tick itself: RH 52/274 (19.0%), LH 29/234 (12.4%).
  - By fifth of the piece: RH 14.1 / 13.3 / 17.2 / 14.3 / 18.9%, so roughly flat.
- **The other hand under a chord.**
  - Under an RH chord the LH staff is silent 820/1750 (46.9%), strikes one note 26.2%, holds 17.5%, strikes a chord 9.4%.
  - Under an LH chord the RH strikes one note 56.1%, holds 22.8%, strikes a chord 13.6%, is silent 7.5%.
- **LH chord to chord:** parallel 51.8%, repeated chord 282/982 (28.7%).

### 1.5 Harmony and spelling (3/8)
- **Chord members.** RH chord tones belong to the labelled chord 1625/1936 (83.9%); RH line notes 1416/1750 (80.9%). LH tones 1333/1499 (88.9%); LH lines 1141/1212 (94.1%).
- **Inflected chord tones.** Tones whose `local_inflection` is not 0 (this includes minor's raised 6th and 7th): RH 212/1936 (11.0%), RH lines 167/1750 (9.5%). LH tones 112/1499 (7.5%).
- **Bearing on the speller.** The generic interval between line and tone is not the default one for its size in semitones for 170/1936 RH tones (8.8%): 81 tritones, plus augmented 2nds, diminished 7ths, diminished 4ths and augmented 5ths. LH: 107/1499 (7.1%).
  - So the speller cannot always derive a chord tone's degree from the line's degree plus the interval.
  - Each chord tone needs its own degree, taken from its own pitch in `local_key` (as for any note) or from its member role in the harmony slot.

## 2. G3c (C/1, G/2, Am/2, Dm/4) against the 22 3/8 sonatas, ranked by gap
- **Gap** = 2 × |mean percentile of the 4 G3c pieces among the 22 sonatas − 0.5|. 1.0 means every G3c piece lies below, or above, every sonata.
- Values given as G3c pooled vs corpus pooled; "per sonata" gives the corpus median [Q1, Q3; min..max]. Each item names its cause.
- **Pseudo-replication:** G/2 and Am/2 have identical bar rhythm cells in both hands (70/70 RH, 70/70 LH). The seed alone fixes the plan, so the four pieces are three rhythm plans.

1. **The LH arpeggiates triads; the corpus LH is a bass line** (gap 1.00 / 0.98).
   - LH moves by a 3rd: 294/671 (43.8%) vs 1042/6582 (15.8%); per sonata 13.6% [8.1, 19.0; max 29.3]. All 4 pieces are above the corpus maximum.
   - Moves inside chord arpeggios: 66.2% vs 28.4%.
   - Steps: 13.0% vs 32.0%.
   - Repeated pitch: 1/671 (0.1%) vs 662/6582 (10.1%); per sonata minimum 0.8%.
   - Scale runs (4+ steps one way): 0/671 vs 468/6582 (7.1%); longest run 0 vs median 5.5 moves.
   - Bars on 2 or fewer pitches: 3/132 (2.3%) vs 284/1337 (21.2%).
   - Pedal (one pitch class for 2+ bars): 6/258 (2.3%) vs 297/2587 (11.5%).
   - In 3-onset LH bars, G3c plays (0,3,7)/(0,4,7) triads. The corpus plays (0,0,0) repeated notes 16%, (0,2,−10) 10%, (0,2,4) 7%, (0,2,3) 5% and (0,12,24) octaves 4% of 883 bars.
2. **The RH has no wide leaps and no long scales** (gap 1.00 / 0.98).
   - Moves of an octave or more: 7/1119 (0.6%) vs 726/11206 (6.5%); per sonata minimum 1.2%, so all 4 pieces are below it.
   - Exact octaves: 0.2% vs 2.6%. Moves of a 6th or 7th: 3.1% vs 9.6%.
   - Scale runs: 0.03 per bar vs 0.11 (per sonata minimum 0.04). Moves inside runs: 2.9% vs 18.1%. Longest run 5 moves in every piece vs median 9 [7.25, 11.75; max 22].
   - Runs spanning an octave or more: 0 vs median 1.4 per 100 bars.
   - Instead the line circles: repeated pitch 10.4% vs 4.4%; bars on 2 or fewer pitches 37/229 (16.2%) vs 249/2167 (11.5%); median span within a bar 5 vs 8 semitones.
3. **The LH texture never changes and never rests** (gap 0.98–0.77).
   - Bar texture class differs from the bar before: 52/254 (20.5%) vs 1065/2565 (41.5%). Mean run of one class 4.86 vs 2.54 bars.
   - The dominant class over 4-bar windows changes 18/59 (30.5%) vs 295/615 (48.0%); distinct window classes 3 vs 5.
   - LH bar mix: pulse 65.5% vs 31.1%; chordal 0 vs 15.2%; rest 0 vs 12.7%.
   - LH bars with nothing sounding: 0/258 vs 329/2587 (12.7%; per sonata median 4.2% [0.9, 22.4]). Silent beats: 0/774 vs 1310/7761 (16.9%).
   - The LH rests mostly in chord-heavy sonatas (K5, K6, K7, K17, K21, K97: 30–69 silent bars each).
4. **Narrow compass** (gap 0.93–0.70).
   - LH range 23.5 vs 36 semitones. LH top 64.5 vs 72; LH notes at C5 or above 0/675 vs 386/8103 (4.8%). LH bottom 41 vs 37.
   - RH bottom 58.5 vs 52; RH notes below C4 17/1123 (1.5%) vs 734/13164 (5.6%). RH range 25.5 vs 32; RH interquartile range 6.5 vs 9.
   - The LH stays low: 78.5% of its notes are below C4 vs 51.9%.
   - Register drift over the piece (range of the 8 segment medians): RH 9 vs 8, no gap; LH 8.25 vs 12.75. The bar-by-bar spread of the LH register is 5.16 vs 7.05.
5. **Length** (gap 0.77): 52, 70, 70 and 66 bars vs the 3/8 per-sonata median of 114.5 [75.75, 151.5]. All 4 are below Q1. The 46–70 bar range is metre-blind; the all-metre median of 70 understates 3/8.
6. **The RH texture inventory** (gap 0.82–0.57).
   - Chordal bars 0 vs 450/2587 (17.4%). Arpeggiated bars 2/258 (0.8%) vs 339/2587 (13.1%). "Mixed" bars (head plus walk, neither scalar nor arpeggiated) 43.8% vs 19.2%.
   - A bar keeps the previous bar's rhythm cell 60.2% vs 43.4%. The onset count changes from the bar before 37.8% vs 54.2%.
   - RH cells: G3c six 16ths 41%, three 8ths 27%. Corpus six 16ths 27%, three 8ths 25%, one held note 6%, triplet 16ths 4%, bars starting after the downbeat ([2 4], [1 2 3 4 5]) 6%. G3c never starts a bar late.
7. **Smaller rhythm features absent** (gap 0.64–0.39). The corpus figures are concentrated in a few sonatas.
   - RH triplet positions: 0 vs 842/11228 (7.5%; median 0, max 52.6%).
   - Ties over the bar line: 0 vs 2.1%.
   - Syncopations: 2/1123 vs 226/11228 (2.0%).
   - Dotted pairs: 0.5% vs 2.1%.
8. **Interplay between the hands** (gap 0.34–0.23). Concentrated in the corpus.
   - Hand crossing (LH onset above the RH's lowest sounding note): 0 vs 653/6604 (9.9%), almost all in K36, K48, K50, K57. K48's lower staff carries the 16th figure while the upper staff jumps between a bass and high dyads.
   - Bars where the LH has more onsets than the RH: 12.4% vs 21.2%.
   - The LH copies an RH bar (rhythm and contour, 0–2 bars later): 1/31 vs 39/454 (8.6%); exact transposition 22/454 (4.8%).
   - Parallel 3rds/6ths/10ths between the hands: 13.0% vs 21.1%.
   - Alberti groups: 0 vs 81/2587 bars (3.1%), mostly in one sonata.
   - RH peaks: the top note is first reached at 0.55 of the piece vs a median of 0.28; bars within a semitone of the top 3.9% vs 8.3%.

**Matched (not differentiators):**
- Onsets per bar: RH 4.39 vs 4.26, LH 2.57 vs 2.70. RH:LH onset ratio 1.70 vs 1.69.
- Hand distance median 16 vs 16 semitones.
- RH median pitch 71 vs 72. RH steps 55.8% vs 50.4%.
- Share of the top rhythm cell: RH 43.8% vs 43.0%, LH 40.7% vs 41.3%.
- Held-bar shares: RH 6.2% vs 6.0%.

## Scripts and outputs
All are in `C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\sc_texture\`:

| Script | What it measures |
|---|---|
| `s_common.py` | Readers for the corpus and the .note files |
| `s00_schema.py`, `s01_units.py`, `s02_probe_roles.py` | Schema, units, gate vs IOI, label encoding |
| `s03_chords.py` | Chord rate, shape, position, membership, spelling |
| `s04_linenote.py` | Line-note tests and duration |
| `s05_texture.py` (+ `.tsv`, `.out`) | Every G3c-vs-corpus number |
| `s06_staffcheck.py` | Staff vs hand |
| `s07_chord_placement.py` | Chord placement |
| `s08_cells.py` | Rhythm cells; G/2 = Am/2 plan; LH patterns |
| `s09_zero_gate.py` | Zero-gate duplicates |
| `s10_chord_rate_strict.py` | Strict chord rates |
| `s11_chord_context.py` | The other hand under a chord |
| `s12_chord_span.py` | One-hand span |

===== headline_claims
[
 {
  "claim": "3/8 corpus right hand: share of onsets that are chords, and the per-sonata spread",
  "value": "1750/11228 = 15.6%; per sonata median 11.0% [Q1 2.9, Q3 20.3; max 36.5]; 8/22 sonatas under 5%; top 5 sonatas hold 1107/1750 = 63.3%",
  "how_measured": "Read scarlatti.db read-only; the 22 movements with time_num=3, time_den=8 and no tMovementMetre row of another metre. Upper actuator = the one with the higher avg(midiNote). Group its notes by onset_tick (left join tNoteJunk, which is empty). Chord = group of 2 or more notes. Rate = chord groups / groups. Script: s03_chords.py"
 },
 {
  "claim": "3/8 corpus left hand: chord rate and spread; 3/4 LH is twice as chordal",
  "value": "3/8: 1212/6604 = 18.4% (per sonata median 16.1% [5.6, 31.0]). 3/4: 567/1522 = 37.3% (median 41.3%). All 66 single-metre movements: 3207/18124 = 17.7%",
  "how_measured": "As above, lower actuator (lower mean pitch). s03_chords.py; s10_chord_rate_strict.py gives the 2+-distinct-pitch variant (3/8 LH 1202/6604)"
 },
 {
  "claim": "RH chords are beat-level dyads of a 3rd or 6th; they almost never fall on a 16th off-beat",
  "value": "Dyads 1609/1750 = 91.9%; 3rd + 6th = 1112/1609 = 69.1% of dyads. Chord rate by position: downbeat 571/2260 = 25.3%, other beats 1053/4441 = 23.7%, off-beat 126/4527 = 2.8%",
  "how_measured": "3/8 RH chord groups. Dyad interval = top − bottom in semitones (3–4 = 3rd, 8–9 = 6th). Position from (beat − 1)/time_den: 0 = downbeat, an integer multiple of 1/8 = beat, otherwise off-beat. s03_chords.py"
 },
 {
  "claim": "Chords come in passages, and half of the RH chords sound with the LH staff silent",
  "value": "P(bar has an RH chord) 791/2565 = 30.8%, but 575/790 = 72.8% after a chord bar; mean run 3.63 bars. LH staff silent under 820/1750 = 46.9% of RH chords",
  "how_measured": "3/8. A bar holds a chord if any RH onset group in it has 2+ notes. The LH is silent if no LH note has onset ≤ t < onset + (release_tick − onset_tick)/(4·ppq). s07_chord_placement.py, s11_chord_context.py"
 },
 {
  "claim": "A same-duration chord field covers most LH chords but only about two thirds of RH chords",
  "value": "Every tone has the line note's gate: RH 1109/1750 = 63.4% (per sonata median 70.4%); LH 1109/1212 = 91.5%",
  "how_measured": "3/8. For each chord group, compare release_tick − onset_tick of every non-line tone with the line note's (RH top, LH bottom). s04_linenote.py (T4)"
 },
 {
  "claim": "The LH line note of a chord is its bottom (it is the expert bass)",
  "value": "Bottom pitch class == DCML bass_pc for 1042/1212 = 86.0% of chords; top == bass_pc for 284/1212 = 23.4% (all metres 2912/3207 vs 911/3207)",
  "how_measured": "For each 3/8 LH chord group, find the tScoreChord row with the largest (at_tick, seq) at or before the group's onset_tick and compare midi % 12 with its bass_pc. s03_chords.py"
 },
 {
  "claim": "The G3c left hand arpeggiates triads where Scarlatti's moves by step or repeats",
  "value": "LH moves by a 3rd: G3c 294/671 = 43.8% vs corpus 1042/6582 = 15.8% (per-sonata max 29.3%, all 4 G3c above it). Repeated pitch 1/671 = 0.1% vs 662/6582 = 10.1% (per-sonata min 0.8%). Steps 87/671 = 13.0% vs 2109/6582 = 32.0%",
  "how_measured": "LH line = lowest note per onset group (corpus) or the only note (track 1 of output/g3c_base/scarlatti_*.note). Successive |Δmidi|: 0 = repeat, 1–2 = step, 3–4 = 3rd. Pooled over the 4 pieces vs the 22 sonatas. s05_texture.py"
 },
 {
  "claim": "The G3c right hand has no wide leaps and no long scale runs",
  "value": "Moves of an octave or more: 7/1119 = 0.6% vs 726/11206 = 6.5% (all 4 below the corpus per-sonata min 1.2%). Moves inside runs of 4+ steps one way: 33/1119 = 2.9% vs 2033/11206 = 18.1%. Longest run 5 moves in every G3c piece vs corpus median 9",
  "how_measured": "RH line = top note per onset group. Run = maximal sequence of moves with 1 ≤ |Δ| ≤ 2 and the same sign, counted when it has 4+ moves. s05_texture.py"
 },
 {
  "claim": "The G3c left hand never rests and changes texture half as often",
  "value": "LH bars with nothing sounding: 0/258 vs 329/2587 = 12.7% (per sonata median 4.2% [0.9, 22.4]). Bar texture class differs from the bar before: 52/254 = 20.5% vs 1065/2565 = 41.5%",
  "how_measured": "Sounding = gate interval overlaps the bar. Classes per bar: rest, held, chord-held, chordal (half or more of onsets chords), repeated, pulse (3 or fewer onsets), scalar (75%+ steps), arpeggiated (75%+ leaps of 3–12), mixed. s05_texture.py"
 },
 {
  "claim": "The G3c pieces are about half the length of a 3/8 Scarlatti sonata",
  "value": "G3c 52, 70, 70, 66 bars vs corpus 3/8 per-sonata median 114.5 bars [Q1 75.75, Q3 151.5; 24..247]",
  "how_measured": "Bar span = max(bar) − min(bar) + 1 over both hands' notes (repeats written once in both). s05_texture.py"
 }
]

===== design_implications
Implications for a chord plan (precise, not prescriptive):
- **Where.** Chords go on the 8th-note pulse: downbeats 25% and other beats 24% of RH onsets there are chords, off-beats 3%. Their line note is the longer value (an 8th in 65% of RH chords; single notes are 16ths in 55%).
- **Not at cadences.** Chord rate in phrase-end bars is RH 14.7% vs 15.7% elsewhere and LH 10.5% vs 19.5%. A cadence is not where chords go, and the cadential bass is single notes.
- **In passages.** P(chord bar | the previous bar had one) is 73–74% against a base of 24–31%, and a run of chord bars lasts about 3.6–3.8 bars. Chords are a texture section, so a plan that sprinkles them bar by bar mismatches.
- **How much varies by sonata.** Per sonata the RH rate runs 0 to 36%, with 8 of 22 sonatas under 5%, and the LH rate 0 to 58%. A per-piece chord density drawn from that spread fits better than a uniform 15%.
- **RH chords.** 92% are dyads; the tone sits a 3rd (38%), 6th (24%), octave (11%) or 10th (6%) below the top line note.
  - In runs, the two voices move in parallel 74% of the time.
  - 47% sound while the LH is silent. Chords and LH rests go together, and silent LH bars are 12.7% of 3/8 bars, a texture G3c lacks.
- **LH chords.** Bottom = line = the expert bass (86%). Above it: dyads 78.5% (a 3rd 40%, an octave 35%), 3+ notes 21.5% (mostly root-position triads).
  - 92% of LH chord onsets are in runs; 29% of chord-to-chord moves repeat the same chord.
  - 70% are 8ths, 20% a quarter or a whole bar.
- **Span.** One hand's chord spans 12 semitones or less for 91% of RH and 99% of LH chords. The 9% wider RH chords occur almost only with the lower staff silent, where both hands share the staff.
- **Duration.** A same-duration chord field covers 63% of RH and 92% of LH chords. The rest are two notated voices in one hand:
  - the top held over a moving lower figure: 20% of RH chords;
  - a lower tone held under a moving top: 16.5%.
- **Harmony and spelling.** Chord tones are members of the labelled chord 84% (RH) and 89% (LH) of the time. 9–11% are inflected in their local key. For 8.8% (RH) / 7.1% (LH), the line-to-tone interval is a tritone or an augmented/diminished interval. So each chord tone needs its own degree (from its pitch in `local_key`, or its member role in the harmony slot), not one derived from the line note's degree.
- **Unison duplicates.** Zero-gate same-pitch notes are not chords. Count chords as 2+ distinct pitches (3/8 RH 1743, LH 1202).

Recorded for later stages, ranked by gap:
1. The LH as a bass line (steps and repeats, pedals, 2-pitch bars) instead of triad arpeggios.
2. RH octave-plus leaps and scale runs longer than a bar, some spanning an octave.
3. LH rests and texture sections that change about every 2.5 bars.
4. A wider compass: LH up to C5, RH down into the tenor.
5. 3/8 length about 115 bars.
6. RH chordal and arpeggiated bars; less bar-to-bar rhythmic sameness.
7. Triplets, ties and syncopations, which are concentrated in a few sonatas.
8. Hand crossing and the LH taking the figure, also concentrated.

The seed fixes the rhythm plan independent of key: G/2 and Am/2 are identical bar for bar.
