> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== report
## Left-hand chords in scarlatti.db: what they are and where they go

**Scope.** 69 DCML sonatas, all files at ppq 1440, 2 actuators each. The LH is the actuator with the lower mean pitch (the miner's rule). I skipped the 3 movements whose metre changes (K31, K33, K51), as the miner does, leaving 66: **3/8 = 22, 3/4 = 9, pooled = 66**. A **chord** is ≥2 DISTINCT pitches at one onset_tick. Under the literal row-count definition the numbers move by ≤0.3pp: only 51/18124 LH onsets carry a same-pitch duplicate row. `tNoteJunk` is empty (0 rows); the join is kept. The gates are notated lengths: 22098/22107 = 100.0% of LH gates fall on the 64th/triplet grid (`w_gate_values.py`).

Scripts are in `C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\lh_chords\`. The shared loader is `lh_common.py`; each number below names the script that printed it.

### Baseline rates (`a_size_content.py`, `z_all69.py`)
| | 3/8 | 3/4 | pooled |
|---|---|---|---|
| LH chord onsets | 1202/6604 = **18.2%** | 551/1522 = **36.2%** | 3158/18124 = 17.4% |
| RH chord onsets | 1743/11228 = 15.5% | 387/3280 = 11.8% | 5323/32277 = 16.5% |
| LH pitches sounding inside chords | 2690/8092 = 33.2% | 1276/2247 = 56.8% | 7090/22056 = 32.1% |

- Over all 69 movements, LH chords are 3285/19349 = 17.0%. Of those chords: octave dyads 26.2%, 3rd/6th dyads 38.8%, 3+ notes 22.9%. This matches the brief.
- **3/4 is twice as chordal as 3/8.**

### (a) Size and content (`a_size_content.py`, `x_context.py`)

**Size**
- 3/8: 2 notes 78.3%, 3 notes 19.8%, 4 notes 1.7%, 5 notes 0.2%.
- 3/4: 74.4 / 19.8 / 5.6 / 0.2%.
- Pooled: 79.0 / 17.8 / 2.9 / 0.3%.

**Content (3/8)**

| Content | Share of chords |
|---|---|
| Third dyad | 384/1202 = 31.9% |
| Octave dyad | 334 = 27.8% |
| Sixth dyad | 80 = 6.7% |
| Fifth dyad | 78 = 6.5% |
| Fourth dyad | 33 = 2.7% |
| Close triad, 6/3 | 57 = 4.7% |
| Close triad, root position | 54 = 4.5% |
| Close triad, 6/4 | 37 = 3.1% |
| Other 3-note shapes, e.g. (0,7,9), (0,7,10) | ~6% |
| 4+ notes | 1.9% |

- 3/4 has the same order: third 32.8%, octave 24.1%, fifth 8.0%, sixth 6.4%, octave-doubled fifth 6.2%, 4+ notes 5.8%.
- **No open position.** 3-note chords with span >12: 0/238 (3/8), 2/109 (3/4), 5/563 (pooled). Close position 92.9% / 63.3% / 79.6%.
- Span ≤12 for 1193/1202 = 99.3% (3/8) and 3116/3158 = 98.7% (pooled).
- 31.2% of pooled chords contain the bottom an octave up.

**Bottom note against the expert bass (`bass_pc` of the label in force)**
- Bottom = bass: 85.9% (3/8), 92.7% (3/4), **2863/3158 = 90.7% pooled**.
- On downbeats: 534/552 = 96.7%, 233/236 = 98.7%, 1199/1234 = 97.2%.
- Top = bass, only chords whose top is not an octave of the bottom: 5/845 = 0.6%, 0/371, 10/2174 = 0.5% (`h_line_gate.py`).
- Baseline for single LH notes: 61.4% pooled, 92.6% on downbeats.

**Root position**
- Label root position at LH chords: 645/1202 = 53.7%, 354/551 = 64.2%, 58.1%.
- Baseline at every LH downbeat: 72.3% / 71.8% / 74.3%.
- **LH chords lean towards inversions** (I6 dyads and the like).

**Are the added tones chord members?**
- Upper tones in root+chord_type: 88.8% / 89.7% / 90.2%.
- Counting the label's parenthesised changes (tolerant parse): 94.3% / 97.4% / 96.0%.
- Labels without changes only: 93.6% / 96.7% / 95.4%.
- Chords whose every tone is a member: 87.6% / 88.0% / 88.6%.
- chord_type → members: M/m/o/+ triads; Mm7, mm7, o7, %7, MM7, mM7 sevenths; It = bass, +4, +10.

**Spelling (`s_spelling.py`, `a_size_content.py`)**
- 74.9% of pooled upper tones are not an octave of the bottom, so the line's letter does not carry over to them.
- Of those, 94.8% are diatonic in the local key (minor counted with both forms of 6 and 7).
- Compared with the corpus's own per-note degree (`tNoteRole.local_degree`), a semitone-to-step rule is right for 94.9% of upper tones, ambiguous at the tritone for 3.7%, and wrong for 1.4% (3 st = 1 step, 9 st = 6 steps, …).
- All chord tones share the bottom's `local_key` (0 exceptions).
- **So each chord tone needs its own degree.** About 5% cannot be derived from semitones.

### (b) Bar patterns (`b_bar_patterns.py`, `r_count_pattern.py`, `q_pattern_spread.py`)
Grid: 3/8 in 16ths, 3/4 in 8ths, 6 slots each. Symbols: S single, C chord, '.' no onset. Refined symbols: O octave dyad, D other dyad, T 3+ notes. Rest-aware symbols: '.' held, '-' silent.

**3/8, 2585 bars**
- Bars with a LH chord: 598 = 23.1%. Per-sonata median 18.8% [8.9%, 35.5%].
- Top 15 S/C patterns: `S . S . S .` 21.9%, `S . . . . .` 14.2%, `. . . . . .` 12.9% (LH silent in 327 of them = 12.6% of all bars), `S S S S S S` 11.1%, `S . . . S .` 8.0%, **`C . C . C .` 207 = 8.0% (15/22 sonatas, top sonata K57 holds 16%)**, **`C . . . . .` 153 = 5.9% (13/22 sonatas)**, `C . . . C .` 2.0%, TUPLET 1.6%, `S . S . . .` 1.1%, `S S S S S .` 1.1%, `C . . . S .` 1.1%, `C . S . S .` 1.0%, `C . S . C .` 0.8%, `. . S . S .` 0.7%.
- Refined: `D . D . D .` 3.8%, `O . . . . .` 2.5% (K97 holds 55% of these), `D . . . . .` 1.8%, `T . T . T .` 1.8%, `O . O . O .` 1.7%, `T . . . . .` 1.6%.
- **Oom-pah-pah is absent in 3/8.** `S . C . C .` occurs in 9/2585 bars = 0.3%. None of the 857 bars with exactly three main-beat onsets has both chords ≥3 st above the bass.
- Those 857 bars split as: SSS 66.2%, CCC moving 15.4%, CCC repeating the same chord 8.8%, mixed 8.6%.

**3/4, 490 bars**
- Bars with a chord: 278 = 56.7%. Per-sonata median 67.4% [50%, 75%].
- Top patterns: `S . S . S .` 13.1%, `C . C . C .` 12.7% (8/9 sonatas, but K99 holds 55%), `S . . . S .` 6.9%, `C . . . . .` 4.7%, `S . . . . .` 4.5%, `C . . . C .` 3.9%, `C . S . S .` 3.7%, `C . S . C .` 3.1%.
- Octave-bass oom-pah-pah exists only as a K99 habit: `O . D . D .` 14 bars (71% K99), `O . S . O .` 11 bars (91% K99). Register-checked count: 13/179 three-beat bars.

**Against the miner's LH cells.** I reproduced the miner's 3/8 shares from 2129 downbeat-opening dyadic bars.

| Cell (3/8) | Share of bars | Bars with a chord | Chord onsets |
|---|---|---|---|
| Three 8ths | 857 = 40.3% | 33.8% | 29.2% |
| Held bar | 521 = 24.5% | 29.4% | — |
| Quarter + 8th | 294 = 13.8% | 29.3% | 23.3% |
| **Six 16ths** | 287 = 13.5% | **0.3%** | **1/1722** |
| 3/16 + three 16ths (rare) | 30 | 66.7% (`C . . C C C` 18) | — |

| Cell (3/4) | Bars with a chord |
|---|---|
| Three quarters | 64.2% (onsets 49.5%) |
| Half + quarter | 37.0% |
| Held bar | 51.1% |
| Dotted quarter + 8th + quarter | 67.5% |

So chords ride on the 8th-and-longer cells, never on 16th runs.

**Within a bar**
- Bars with a chord and ≥2 onsets where every onset is a chord: 303/441 = 68.7% (3/8), 41.6% (3/4).
- In a chord bar the downbeat onset is a chord 92.3% / 84.9% of the time.

### (c) Metric position (`c_metric.py`)
**3/8, by 16th slot 0–5**

| Slot | Chord rate | Share of chords |
|---|---|---|
| 0 | 25.4% | 45.9% |
| 1 | 0/375 | 0% |
| 2 | 18.9% | 21.3% |
| 3 | 4.9% | 1.7% |
| 4 | 20.5% | 28.5% |
| 5 | 9.2% | 2.7% |
| off-grid | 0/277 | 0% |

- **95.7% of 3/8 chords sit on the 8th grid.**
- 3/4 by 8th slot: chord rate 52.0 / 3.9 / 37.0 / 11.1 / 42.9 / 4.1%, off-grid 9.1%. 94.6% of chords are on the beats.
- Pooled: downbeat rate 27.9% (39.1% of chords), other main beats 21.9% (45.3%), half-beats 10.5% (13.6%), finer 2.0% (1.9%).
- Position in the form is flat: by fifth of the movement, 15.8 / 20.3 / 15.0 / 22.7 / 16.8% (3/8). At phrase starts 39/249 = 15.7% (`p_phrase.py`).

### (d) Octave dyads (`d_octaves.py`)
**How many, and where in the bar**
- 3/8: 334/6604 = 5.1% of LH onsets, 27.8% of chords. 3/4: 8.7%, 24.1%. Pooled: 4.7%, 26.7%.
- On the downbeat: 47.9% / 51.1% / 44.8%. In 3/8 the octave rate is 7.4% at downbeats against 3.9% elsewhere.

**At cadences.** The LH sounds exactly at the cadence tick for 234/289 (3/8) and 65/69 (3/4) cadence marks.

| | Chord at the arrival | Octave at the arrival | Downbeat chord rate |
|---|---|---|---|
| 3/8 | **29/234 = 12.4%** | 7.7% | 25.4% |
| 3/4 | 46.2% | 26.2% | 52.0% |
| Pooled | 17.4% | 10.5% | 27.9% |

Cadential arrivals are thinner than other downbeats.

**Runs of consecutive octave-dyad onsets**
- 3/8: 274/334 = 82.0% of octaves sit in runs ≥3; the longest run is 46. The bottom moves third 37.3%, leap 4–6 st 25.7%, step 22.4%, hold 9.0%.
- 3/4: 27.8% in runs ≥3; the bottom moves by step 53.7%.
- Pooled: 65.4% in runs ≥3.

**Per sonata**
- 3/8: median octave rate 1.2% [0.16%, 6.7%]; 17/22 sonatas have any. **The top 5 hold 82.0%**: K44 93, K97 88, K96 42, K7 32, K76 19.
- 3/4: top 5 hold 96.2%.
- Pooled: 54/66 have any; the top 5 hold 42.8%.
- **Octave bass lines are a few sonatas' habit.**

### (e) Register (`e_register.py`)
**3/8**
- Chord bottom MIDI 56 [48, 62]; top 62 [58, 67]; single LH notes 58 [51, 64]. Span 8 [4, 12].
- **By class:** octave dyad bottom 45 [41, 48] (A2), top 57. 3rd/6th dyad bottom **60 [56, 64]** (C4), top 65. 3+ notes bottom 58 [52, 62], top 67 [62, 70].
- Per-sonata median chord bottom: 53 [51, 57.5], n = 19.
- Gap from the LH chord's top to the RH's lowest sounding note: **9 [6, 13.8] st**. ≤0 (touch or cross) 1/1114; <5 st 16.2%; ≤12 st 74.0%; RH silent 7.3%. For LH singles the gap is 12 [5, 19].

**3/4**: bottom 53 [48, 57], top 61 [57, 63]. Gap 10 [5, 15]; ≤0 4.6%.

**Pooled**: bottom 54 [48, 60], top 62 [57, 65]. Gap 10 [5, 15]; ≤0 1.3%.

### (f) Chord-to-chord motion (`f_motion.py`, `x_context.py`)
**3/8, 981 pairs of consecutive LH chord onsets**
- Top note: step 39.8%, hold 34.9%, third 13.8%, leap 11.6%.
- Bottom note: step 39.3%, hold 37.0%, third 12.2%, leap 11.4%.
- Joint: step-step 32.1%, **hold-hold (repeated chord) 28.7%**, third-third 11.1%, leap-leap 9.6%, hold-step 6.3%, step-hold 5.2%.
- Inner-voice behaviour (top holds or steps while the bottom moves a third or more): **2.2%**.
- Content class kept (parallel motion): 83.4% — octaves 268, thirds 262, 3+ 198, sixths 37. Same size 89.9%. No common tone 50.8%.
- A new expert label at the second chord: 56.3%.

**3/4, 389 pairs**: step-step 36.5%, leap-step 13.4%, leap-leap 12.6%, step-hold 9.8%, hold-hold 9.3%. Inner-voice 18.0%; class kept 55.8%; new label 87.1%.

**Pooled, 2440 pairs**: step-step 36.7%, hold-hold 22.9%, inner-voice 7.2%, class kept 74.7%.

**Runs vs alone**
- P(chord | previous LH onset is a chord) = **981/1196 = 82.0%**; P(chord | previous is single) = **218/5386 = 4.0%** (3/8). 3/4: 71.2% vs 16.2%. Pooled: 77.7% vs 4.7%.
- Chords alone (run of 1): 7.0% / 13.8% / 9.4%.
- Chords in runs ≥3: 84.9% / 74.2% / 82.6%.
- Runs of consecutive bars containing a chord (`h_line_gate.py`): 3/8 has 157 runs over 598 bars, 69.2% of those bars in runs ≥4 bars, median run 2 [1, 4]. 3/4: 83.8%, median 3 [1, 7.25].

### (g) Per-sonata concentration (`g_concentration.py`)
- **3/8:** LH chord rate per sonata median **16.1% [5.6%, 30.2%]**, range 0–58.2%. Zero chords in K2 and K94; 4 sonatas under 5%, 8 at or above 20%, 3 at or above 40%. The top 5 hold 670/1202 = 55.7% (K44 173, K57 163, K96 123, K62 117, K97 94). Gini 0.46.
- **3/4:** median 41.3% [20.6%, 50.0%]. K34 has 1/78 and K27 8/192; the top 5 hold 83.8% of 551.
- **Pooled:** median 15.5% [3.2%, 30.5%]. 19/66 sonatas under 5%, 27 at or above 20%. The top 5 hold 23.6%; Gini 0.51.
- Spread by class: 3rd/6th dyads appear in 51/66 sonatas (top 5 hold 28%); octaves in 54/66 (top 5 hold 42.8%); 3+ notes in 39/66.
- **Read:** chords are a common resource; most sonatas use some. How much they use is a per-sonata choice, and octave lines are the most concentrated.

### Line note, gates and the right hand (`h_line_gate.py`, `x_context.py`)

**Is the bottom note the line note?**
- **Harmonically, yes:** the bottom is the bass 90–93% of the time; the top is the bass about 0.5%.
- **Melodically, mixed.**
  - In 3/8 a single LH note just before a chord is nearer the chord's bottom than its top 57.6% of the time; just after a chord, 68.8%.
  - In 3/4 it is nearer the top: 61% before, 65% after.
  - That single note lies inside the chord's span 49.5% (3/8) and 65.4% (3/4) of the time.
  - So the singles around a chord are broken-chord figuration, not a line continuing from the bottom.
- The LH chord is best modelled as **a block of the harmony standing on the bass**.

**Gates**
- All tones of a chord share one release: 1110/1202 = 92.3% (3/8), 80.0% (3/4), 89.2% (pooled).
- When the releases differ, the bottom is the longest tone in 34 chords and the top in 54 (3/8); 65 vs 45 in 3/4.
- Chord release against the next LH onset: legato 85.7% / 75.3% / 81.4%; **overlap 6.9% / 19.8% / 10.3%**. For singles the overlap is 0.5% / 9.0% / 1.1%.

**What the right hand does meanwhile**
- At a LH chord the RH has an onset at the same tick 69.7% of the time (3/8). That RH onset is itself a chord 19.5% of the time, against 12.3% at LH singles.
- RH onsets per bar are the same with or without LH chords: 4 [3, 6].

**Concrete passages (`y_examples.py`)**
- K44 opens with LH thirds around F4–A4 repeated on 8ths.
- K62 holds a close triad for a whole bar (G#3+D4+F4 / A3+C4+E4).
- K57 repeats F4+A4 thirds.
- K97 plays held octave bass (D3+D4, C3+C4, …).
- K99 (3/4) repeats C4+D#4 dyads.

===== headline_claims
[
 {
  "claim": "In 3/8, about 18% of left-hand onsets are chords.",
  "value": "1202/6604 = 18.2% (3/4: 551/1522 = 36.2%; 66 single-metre movements pooled: 3158/18124 = 17.4%)",
  "how_measured": "In the 22 single-metre 3/8 movements, the LH is the actuator with the lower mean pitch (non-junk). Group its notes by onset_tick; a chord is an onset with >=2 distinct midiNote. Movements are skipped when tMovementMetre has an entry with (num, den) different from the header. Script a_size_content.py."
 },
 {
  "claim": "LH chords in 3/8 sit on the 8th grid; none falls on the second 16th of the bar.",
  "value": "(552+256+342)/1202 = 95.7% of chords are at 16th slots 0, 2, 4; 0/375 onsets at slot 1 are chords; 0/277 off-grid onsets are chords",
  "how_measured": "slot = ((beat limited to denominator 96) - 1)/time_den * 16. For each slot, count LH onsets and how many are chords. Script c_metric.py."
 },
 {
  "claim": "Bars of six 16ths in the left hand essentially never carry a chord.",
  "value": "1/1722 onsets (1/287 bars) in 3/8 bars with the cell [1/16 x6]",
  "how_measured": "Cell of a bar = durations between the onsets of the LH bottom note per onset, the last running to the bar line; the bar must open on the downbeat and every duration must be dyadic (the miner's bar_cell). For bars with that cell, count chord onsets. Script b_bar_patterns.py."
 },
 {
  "claim": "LH chords come in runs, not alone.",
  "value": "3/8: P(chord | previous LH onset is a chord) = 981/1196 = 82.0% vs P(chord | previous is single) = 218/5386 = 4.0%; only 84/1202 = 7.0% of chords stand alone",
  "how_measured": "Walk consecutive LH onsets in onset_tick order within each movement and count the transitions chord->chord, chord->single, single->chord, single->single. Maximal stretches of consecutive chord onsets give the runs. Script f_motion.py."
 },
 {
  "claim": "The bottom of a LH chord is the expert harmonic bass; its top almost never is.",
  "value": "Bottom pc == bass_pc: 2863/3158 = 90.7% pooled (on downbeats 1199/1234 = 97.2%). Top pc == bass_pc for chords whose top is not an octave of the bottom: 10/2174 = 0.5%",
  "how_measured": "For each LH chord, take the tScoreChord label with the largest at_tick <= onset_tick (seq is always 0) and compare the chord's lowest/highest midiNote % 12 with bass_pc. Scripts a_size_content.py and h_line_gate.py."
 },
 {
  "claim": "The oom-pah-pah (bass then two chords) is essentially absent from 3/8. Three chords on the 8ths, or a chord held through the bar, are the chordal bars, and both are spread across sonatas.",
  "value": "'S . C . C .' 9/2585 bars = 0.3%; 'C . C . C .' 207/2585 = 8.0% in 15/22 sonatas; 'C . . . . .' 153/2585 = 5.9% in 13/22 sonatas",
  "how_measured": "Every bar of each 3/8 single-metre movement (bars in which any note of either hand starts) is written on a 16th grid of 6 slots: S = single onset, C = chord onset, '.' = no onset. Count each pattern string. Scripts r_count_pattern.py and q_pattern_spread.py."
 },
 {
  "claim": "In 3/8, octave dyads are concentrated in a few sonatas and come as octave bass lines.",
  "value": "334 octave dyads; top 5 sonatas (K44 93, K97 88, K96 42, K7 32, K76 19) = 274/334 = 82.0%; 274/334 = 82.0% of octaves lie in runs of >=3 consecutive octave-dyad LH onsets",
  "how_measured": "An octave dyad is a LH onset with exactly 2 distinct pitches 12 or 24 apart. Count per movement, and count runs over consecutive LH onsets. Script d_octaves.py."
 },
 {
  "claim": "LH chords stay within one octave and triads are always in close position.",
  "value": "Span <= 12 st: 3116/3158 = 98.7% pooled; 3-note chords with span > 12: 0/238 in 3/8, 5/563 pooled",
  "how_measured": "Span = max - min distinct midiNote of the onset. Scripts e_register.py and x_context.py."
 },
 {
  "claim": "Octave dyads sit low, while 3rd/6th dyads sit around middle C.",
  "value": "3/8 bottom MIDI median [Q1, Q3]: octave dyads 45 [41, 48]; 3rd/6th dyads 60 [56, 64]",
  "how_measured": "For 2-note LH chords, an octave dyad has interval 12 or 24 and a 3rd/6th dyad has interval % 12 in {3, 4, 8, 9}. Inclusive quartiles of the lower pitch. Script e_register.py."
 },
 {
  "claim": "The tones of a LH chord almost always share one written length, so a 'same duration as the line note' field fits about 9 chords in 10.",
  "value": "One release_tick for all tones: 1110/1202 = 92.3% (3/8), 2817/3158 = 89.2% pooled. The chord overlaps the next LH onset in 83/1196 = 6.9% (3/8) and 323/3140 = 10.3% (pooled)",
  "how_measured": "Per chord, the set of release_tick values over its notes (maximum per pitch). Overlap means the chord's maximum release_tick is later than the next LH onset_tick. Gates are notated: 100.0% fall on the 64th/triplet grid at ppq 1440. Scripts h_line_gate.py and w_gate_values.py."
 },
 {
  "claim": "In 3/8, cadence arrivals carry a LH chord about half as often as an ordinary downbeat.",
  "value": "3/8: chord at the arrival 29/234 = 12.4% vs 552/2170 = 25.4% at all LH downbeat onsets",
  "how_measured": "tScoreMark kind = 'cadence': the LH onset whose onset_tick equals at_tick (found for 234/289 marks), checked for being a chord. Script d_octaves.py; the downbeat rate comes from c_metric.py."
 }
]

===== design_implications
I measured the corpus only; I did not read or test the generator. The rules below are what the numbers suggest a left-hand chord plan should do.

1. **Decide chords per passage, not per note.**
   - After a chord, the next LH onset is a chord 82% of the time; after a single note, 4% (3/8).
   - 69% of bars with a chord sit in runs of 4 or more such bars.
   - In a chordal bar with 2 or more onsets, every onset is a chord 69% of the time.
   - So the planner should mark spans of bars (a phrase, or a leg of a sequence) as chordal, and everything else stays single.
   - The density should be chosen per sonata. In 3/8 the median is 16% of LH onsets and 19% of bars [quartiles 9%, 36%]; 2 of 22 sonatas have no chords and 3 are at 40% or more. 3/4 needs its own, denser target: median 41% of onsets.

2. **Chords go on the 8th-based rhythm cells only.**
   - In 3/8, 95.7% of chords sit on 8th positions, and the second 16th of the bar never carries one.
   - The three-8ths cell becomes `C . C . C .` (8% of all bars, used in 15 of 22 sonatas).
   - The held-bar cell becomes one chord held through the bar (5.9%, 13 of 22 sonatas).
   - Quarter + 8th becomes `C . . . C .` (2%).
   - The six-16ths cell never takes chords (1 chord in 1722 onsets).
   - The downbeat of a chordal bar is a chord 92% of the time.
   - Do not build an oom-pah-pah (bass then two chords): it occurs in 0.3% of 3/8 bars. In 3/4 it appears only as one sonata's habit (K99).

3. **Which tones.**
   - The bass is the line note. The beat_bass note stays the bottom; it is the expert's bass 91% of the time and 97% on downbeats. Chord tones go above it.
   - Size: one added tone 78%, two added tones 20%, more 2%.
   - Every added tone is a member of the planned harmony (90%; 96% counting suspensions and other label changes).
   - Inversions are welcome: chords stand on root-position harmony 54% of the time, against 72% for ordinary downbeats.

4. **Three textures to choose from, each with its own register and motion.**
   - **(i) A 3rd/6th dyad (39% of chords).** It sits around middle C (bottom note around MIDI 60), so the left hand moves up for it. It moves in parallel by step or repeats.
   - **(ii) An octave dyad (27% of chords).** It sits low (bottom note around MIDI 45, A2) and makes an octave bass line, held or in 8ths, moving by thirds and steps in long runs: 82% of octaves sit in runs of 3 or more. It is a few sonatas' habit (the top 5 hold 82% in 3/8), so give it to a minority of sonatas.
   - **(iii) A close triad (20% of chords).** Never open position, and the span stays within an octave (98.7%). It is used for held bars or three repeated chords.
   - Between chords in 3/8: same texture kept 83%; both notes step 32%; the same chord repeated 29%. An independent inner voice is rare (2%).

5. **Spacing and cadences.**
   - Keep the LH chord's top a median 9 semitones below the RH's lowest sounding note. Treat a gap under about 5 semitones (16%) or any crossing (0.1%) as a cost.
   - In 3/8, cadence arrivals carry a chord half as often as ordinary downbeats (12% against 25%), so the arrival should normally be a single bass note. 3/4 does not show this.
   - Chord density is flat across the form; neither phrase starts nor any fifth of the sonata attract chords.

6. **What this means for the proposed `Note.chord` field.**
   - It fits about 89% of corpus chords, where every tone shares one release.
   - It cannot express the rest: 11% where tones end at different times (bottom longer and top longer about equally often), and 6.9% (3/8) to 10% (pooled) where the chord still sounds at the next LH onset.
   - **Each chord tone must carry its own degree,** stored as pitch-and-degree pairs. 75% of added tones are not an octave of the bottom, so the line note's letter is wrong for them. For 5.1% of added tones the degree cannot be derived from the semitone distance (3.7% are tritone-ambiguous, 1.4% come out wrong). About 5% of added tones are outside the local key.
   - All chord tones share the bottom's local key (0 exceptions), so a chord needs no key of its own.
