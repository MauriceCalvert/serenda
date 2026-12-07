> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== report
## Right-hand chords in scarlatti.db: what the data shows

**Verdict.** A right-hand "chord" (two or more distinct pitches on one onset in the upper staff) covers two different things.

- **Gesture chords (64%).** Every pitch releases on the same tick, so they behave as one gesture. They are dyads of thirds or sixths on 8th-note line notes, made of chord tones, in runs of parallel motion. They are a property of a passage: a figure that is restated keeps its chords. The proposed `Note.chord` field (same hand, same duration) reproduces exactly this class.
- **Two-voice onsets (36%).** The notes start together but release at different ticks. Most of them sit in the upper staff while the lower staff is silent. These are two notated voices on one staff, not chords, and the field cannot represent them. Note that the DB records the staff, not the hand.
- **Where chords go is a texture choice per passage and per piece.** Position in the phrase makes no difference, and density varies a lot between sonatas.

Scripts are in `C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\rh_chords\`. The shared reader is `rhc_common.py`. Each number below names the script that produced it.

### Method
- **Corpus:** 69 preferred movements; the 3 with a metre change (K31, K33, K51; movement IDs 24, 26, 39) are skipped, as the miner does. That leaves 66: 3/8 has 22, 3/4 has 9.
- **Upper staff:** the actuator with the higher mean pitch.
- **Clean data:** `tNoteJunk` has 0 rows. Grace notes are dropped by `tools/corpus/dcml_note_read.py`, so the DB holds no ornaments.
- **Chord:** an onset group of two or more distinct pitches. There are 215 same-pitch duplicate rows in the DB (8 RH groups in 3/8), and they are collapsed. Raw "two or more notes" gives 1750 instead of 1743 in 3/8.
- **Bar/beat check (`s02_checks.py`):** `bar = onset_tick // bar_ticks + 1` holds for every note outside the 3 skipped movements, at ppq 1440.
- **Gate check (`s22_gate_check.py`):** gate equals the notated length; for RH single notes in 3/8, gate = IOI in 9216/9467 = 97.3%. `Duration` is in whole notes.
- **Harmony:** the label sounding at a tick is the last `tScoreChord` row at or before it (last `seq`).
  - Members = root + `chord_type` intervals (`It` = bass, +4, +10).
  - "+changes" adds the pitch classes named by the label's parenthesised changes, read relative to the root in the scale of the (tonicised) key.
  - Validation: my parser's root matches `root_pc` on 11714/11735 = 99.8% (`s03_overview.py`).
- **Phrase zones:** from `tScoreMark`. The end of a half is a written measure whose `next` jumps back, or the last bar. This finds 2 per movement in all 22 movements in 3/8.

### Rates and concentration (g) — `s03_overview.py`, `s70_per_sonata.py`, `s71_gesture_rate.py`
- **All chords as a share of RH onsets:**
  - 3/8: 1743/11228 = 15.5%; per sonata median 10.8% [Q1 2.9, Q3 20.3] (0–36.5).
  - 3/4: 387/3280 = 11.8%; median 4.4% [3.2, 13.2].
  - All metres: 5323/32277 = 16.5%; median 12.2% [3.1, 26.7] (max K20 at 71.2%).
- **Gesture chords as a share of RH onsets:**
  - 3/8: 1110/11228 = 9.9%; median 6.6% [1.4, 11.1].
  - 3/4: 248/3280 = 7.6%.
  - All metres: 3335/32277 = 10.3%.
  - On beat-grid onsets in 3/8: 985/6701 = 14.7%.
- **Concentration in 3/8:**
  - The top 4 sonatas by count (K96 273, K7 248, K21 202, K97 198) hold 921/1743 = 52.8% of the chords; the top 10 hold 87.3%.
  - Sonatas by chord rate: under 2%: 5/22; 2–10%: 6/22; 10–25%: 7/22; 25% or more: 4/22.
  - K2, K32 and K94 have no RH chords at all.
- **3/4:** K87 and K92 hold 238/387 = 61.5%.
- **All metres:** 13/66 sonatas are under 2%; 19/66 are at 25% or more.
- **Bars with at least one RH chord:**
  - 3/8: 788/2551 = 30.9%; per sonata median 25.3% [7.5, 42.0].

### (a) Size, intervals, which note is the line — `s10_size_interval_line.py`, `s11_line_detail.py`, `s31_rule_fit.py`
- **Size in 3/8:** 2 notes 1603/1743 = 92.0%; 3 notes 5.5%; 4 notes 2.6%.
  - 3/4: dyads 94.8%. All metres: 90.3%.
- **Every added tone, measured below the top, in 3/8 (n=1928):**
  - 3rd 44.2%, 6th 24.5%, octave 11.8%, 5th 4.9%, tritone 4.2%, 4th 4.1%, 7th 3.6%, 2nd 2.7%.
  - Compound intervals (more than 12 semitones) are 9.0%.
- **Dyad intervals:**
  - 3/8 (n=1603): 3rd 47.9% (minor 3rd 29.2%, major 3rd 14.3%), 6th 26.0% (major 6th 16.8%, minor 6th 9.1%), octave 10.7%, 5th 4.2%, tritone 3.2%, 7th 2.9%, 4th 2.7%, 2nd 2.4%.
  - 3/4: 3rd 48.8%, 6th 30.8%, octave 5.2%.
  - Per-sonata share of dyads that are 3rds or 6ths, 3/8: median 87.0% [77.4, 96.6].
- **Is the top the line?** Distance to a neighbour is biased by register, so I measured step connections (2 semitones or less) to single-note neighbours instead.
  - Previous neighbour in 3/8 (n=727): top only 24.9%, bottom only 18.7%, both 6.1%, neither 50.3%.
  - Next neighbour (n=743): top only 23.3%, bottom only 13.9%, neither 56.9%.
  - Isolated dyads (single note before and after, n=550): a stepwise path runs through the top in 12.9%, through the bottom in 11.3%, through neither in 75.1%.
  - Per sonata, the top's share of one-sided step connections: median 61.6% [41.5, 78.7].
  - **Conclusion:** the top is favoured, but only about 1.3–1.7 to 1. Most chords stand where the line leaps.
  - The top is also the line the figure plan was mined on: `_staff_bars` takes `max(midiNote)` per onset. So tones added below it leave `figure_plan.yaml` valid.
  - Counter-case: in K96 bars 19–24 the top is a pedal octave (A5+x+A4) and the inner voice moves (`s12_examples.py`).
- **Left hand, as a side check:** the bottom is the line only in 3/8 (bottom only 31.1% vs top only 17.3%). In 3/4 the top wins (36.6% vs 11.5%). All metres are about even. "LH line = bottom" is not supported in general.

### (b) Metre, duration, release — `s20_metric_duration.py`, `s21_gesture_split.py`, `s23_per_sonata_spreads.py`
- **Position in 3/8:**

  | Position | Share of chords | Share of singles | Chord rate there |
  |---|---|---|---|
  | Downbeat | 568/1743 = 32.6% | 17.8% | 568/2260 = 25.1% |
  | Other 8th | 1049/1743 = 60.2% | 35.8% | 1049/4441 = 23.6% |
  | Off-8th 16th | 125/1743 = 7.2% | 32.6% | 125/3216 = 3.9% |
  | Finer | 0.1% | 13.8% | 1/1311 |

  - Chords are tied to the 8th-note grid, not to downbeat accents.
  - Per sonata, share of chords on the grid: median 97.5% [80.5, 100].
- **Position in 3/4:** downbeat 21.7%, beats 2–3 46.0%, off-beat 8th 22.2%, finer 10.1%. Rates: 18.2%, 20.7%, 9.9%, 3.6%.
- **Duration (IOI) in 3/8:**
  - Median is an 8th for chords and a 16th for singles. 915/1739 = 52.6% of chords have an 8th IOI, against 19.7% of singles.
  - Chord rate by IOI: 16th 7.6%, 8th 32.9%, dotted 8th 24.2%, quarter 32.0%.
  - The gate of the top note follows the same pattern (8th in 65.5% of chords).
  - 3/4: chord IOI median is a half-beat (an 8th), singles a 16th.
- **Release in 3/8:** shared 1110/1743 = 63.7%; top longest 20.1%; top shortest 15.9%. In 3/4, 64.1% shared.
  - Per sonata, share with a shared release: median 70.7% [56.9, 82.5].
- **Release × lower staff in 3/8:**

  | Class | Count | What it looks like |
  |---|---|---|
  | Shared & LH sounding | 794 (45.6%) | grid ~89%, IOI an 8th 70%, in runs of 2+ 92% |
  | Shared & LH silent | 316 (18.1%) | same profile |
  | Unequal & LH silent | 504 (28.9%) | IOI a triplet 16th or 16th 84%, run length 1 88%, notes differ by an 8th vs a 16th |
  | Unequal & LH sounding | 129 (7.4%) | — |

  - The unequal & LH-silent class is two-part writing on one staff (K7 bars 9–23, K17 bars 28–40).
  - Of the run-length-1 chords that recur within their bar, 96% are unequal and 87.5% have the lower staff silent (`s41_isolated.py`).
- **Lower staff silent at the chord's onset:**
  - Pooled: 820/1743 = 47.0% of chords vs 1502/9485 = 15.8% of singles.
  - Per sonata: median 22.2% [0, 63.6]. The pooled figure is driven by a few sonatas.

### (c) Harmony — `s30_harmony.py`, `s31_rule_fit.py`, `s32_role_table_and_cells.py`
- **Membership in 3/8, +changes (strict in brackets):**
  - Line (top) is a member: 85.4% (80.8%). Baseline for single notes on the grid: 84.3%; off the grid: 68.6%.
  - Added tone is a member: 88.6% (83.9%).
  - Dyads: both members 81.8% (76.5%); top only 3.4%; bottom only 4.6%; neither 10.1%. "Neither" means parallel passing dyads.
  - Gesture chords only: both members 81.9%, neither 14.7%.
  - 3/4: both members 73.3%. All metres: 79.3%.
  - Per sonata, share of added tones that are members: median 91.6% [80.1, 100].
- **Dyads with both notes strict members, by role (top over bottom), 3/8 (n=1226):**
  - 3 over R 22.7%, 5 over 3 22.0%, R over 3 17.8%, 3 over 5 7.4%, R over R 6.8%, 5 over R 5.0%, 7 over 5 4.1%.
- **Interval given the line note's role, gesture dyads in 3/8 (n=1038):**

  | Line role | Share of gesture dyads | Commonest intervals |
  |---|---|---|
  | R | 21.8% | 6th 60.2%, octave 24.8% |
  | 3 | 25.9% | 3rd 62.5%, 6th 21.2%, octave 15.2% |
  | 5 | 26.1% | 3rd 69.4%, 5th 14.0% |
  | 7 | 4.8% | 3rd 82% |
  | non-member | 16.8% | 3rd 58.6%, 6th 33.3% |

- **Simple rule fit in 3/8:**
  - The bottom is the diatonic 3rd below the top in the local key in 599/697 = 85.9% of 3rd dyads.
  - The bottom is the diatonic 6th below the top in 347/416 = 83.4% of 6th dyads.
  - Simple 3rd/6th dyads (n=1113): diatonic and a member 74.1%; member only 11.4% (chromatic tones of applied chords); diatonic only 10.9%; neither 3.6%.
  - Note: "the next chord member below the top" fits 72.5% of 3rd dyads but 0% of 6th dyads by construction, so it is not a usable rule.
- **Spelling (finding 0179, L025):**
  - Dyad bottoms outside the local key (minor 6/7 counted either way): 3/8 120/1603 = 7.5%; all metres 6.8%.
  - Of those, 75% are members of the label and 73% belong to an applied (`/x`) label.
  - So roughly 1 added tone in 13 cannot be spelled from (pitch, local key) alone. It needs its own degree, minted from the chord (the applied key) at planning time.
  - For the diatonic majority, the added tone's degree is the line degree minus 2 (a 3rd) or minus 5 (a 6th), mod 7.

### (d) Runs — `s40_runs.py`, `s41_isolated.py`, `s32_role_table_and_cells.py`
- **Run lengths in 3/8 (824 runs):** length 1 is 74.5% of runs but holds only 35.2% of chords.
  - 64.8% of chords are in runs of 2 or more; 22.7% are in runs of 16 or more.
  - Per sonata, share in runs of 2 or more: median 73.7% [48.8, 82.3].
  - Most run-length-1 chords are not lone accents: 448/614 = 73% recur within their bar (alternating chord and single). Only 166 are alone in their bar; of those, 53% are on the downbeat and 56% have unequal releases.
- **All-dyad runs of 2 or more (n=172):** constant 3rd 48.8%, constant 6th 14.5%, constant octave 1.2%, 3rd/6th mix 3.5%, other mixes 32.0%.
- **Motion inside runs:**
  - Consecutive 3rd→3rd: the top moves by step in 297/354 = 83.9%, and both voices move the same way in 87.3%.
  - 6th→6th: step 60.4%, third 23.7%.
  - 3/4: 3rd→3rd step 95.4%.
- **Bars:**
  - Every RH onset a chord: 269/2551 = 10.5% of bars (all dyads in 249 of them, i.e. 9.8% of bars); a single held chord 1.4%.
  - Chords per bar among bars with a chord: 1 = 31.6%, 2 = 22.3%, 3 = 40.7%.
  - Commonest 3/8 chord-bar cells: three 8th-note dyads 19.3%; a downbeat dyad plus triplet 16ths (two-voice) 8.6%; a downbeat dyad then two 8ths 7.7%; dyads on 8ths with 16ths between (two-voice) 6.1%.
- **3/4:** 77.3% of runs have length 1, but 63.8% of chords are in runs of 2 or more.

### (e) Phrase position — `s50_phrase.py`, `s51_persistence.py`
- **Chord share of RH onsets by zone, 3/8 (all chords; gesture chords in brackets):**

  | Zone | Bars | Chord share | Per-sonata median |
  |---|---|---|---|
  | Approach (bar before a cadence arrival) | 289 | 16.8% (11.8%) | 15.2% |
  | Arrival | 287 | 14.4% (11.0%) | — |
  | First bar of a phrase | 337 | 16.4% (9.5%) | 7.8% |
  | Elsewhere | 1742 | 15.4% (9.6%) | 8.9% |
  | Final bar of a half | 35 bars with RH onsets | 10/37 onsets = 27.0% | — |

  - In the final bar of a half, 8/35 bars have a chord; the sample is small.
- **By fifth of the phrase span, 3/8:** 19.0%, 15.3%, 16.4%, 14.1%, 12.4%. The profile is flat to slightly early.
- **3/4:** approach 14.3%, arrival 13.9%, first bar 9.5%, elsewhere 11.2%.
- **Persistence, which is where the signal is (3/8):**
  - P(bar has a chord | previous bar has one) = 574/781 = 73.5%, vs 202/1724 = 11.7% when it has none (base rate 31.0%).
  - When the previous bar has chords and the top-line figure is restated (`analysis.keyboard_texture.classify`: exact, transposed, diatonic, contour): same chord slots 135/179 = 75.4%, chords dropped 14.5%.
  - With a new figure: same slots 16.5%, dropped 33.9%.
  - Phrases with at least one chord: 196/342 = 57.3%. Within those, chord share is spread evenly (under 10% 26%, 10–25% 22%, 25–50% 30%, 50% or more 22%).

### (f) Octave doublings — `s60_octaves.py`
- **3/8:** 227/1743 = 13.0% of chords (2.0% of RH onsets).
  - Per sonata: median 4.9% [1.6, 10.4].
  - K96 alone holds 113; the top 3 sonatas hold 158/227 = 69.6%.
  - Pure octave dyads 75.8%.
  - On the grid 97.4%; IOI an 8th 64.8%; in runs of 6+ 55.1%.
  - Doubled pitch class: root 45.8%, 3rd 25.1%, 5th 16.7%.
  - Lower staff silent 45.4%, striking 45.4%. The left hand plays the same pitch class only 11.9% of the time.
  - Phrase zone: approach 12.8%, arrival 13.2%, other 74%.
- **3/4:** 21/387 = 5.4%.
- **All metres:** 714/5323 = 13.4%; per sonata median 6.3%.

### Caveats
- The DB records staff, not hand. Two-voice onsets with the lower staff silent may be one hand or two hands on one staff (hand crossing); the DB cannot separate them.
- "+changes" membership is lenient: changed tones are added to the members, and the replaced tones are kept.

### Spelling and the ornament precedent
The writers drop `Note.ornament`: the docstring says the .note/.mid writers ignore it. Chord tones must be written to .note/.mid and must be read by the checker and by Bob. They should also carry degrees, not just pitches: for about 7% of them the speller needs a degree from the applied key.

===== headline_claims
[
 {
  "claim": "In 3/8, 15.5% of right-hand onsets are chords; per sonata the rate varies widely",
  "value": "1743/11228 = 15.5%; per-sonata median 10.8% [Q1 2.9%, Q3 20.3%], range 0-36.5%, n=22",
  "how_measured": "scarlatti.db read-only. Preferred movements with time_num/time_den = 3/8, skipping any movement with a tMovementMetre row differing from the header (K26 is dropped; 22 remain). Upper staff = the actuator with the higher avg(midiNote). Group that actuator's notes (left join tNoteJunk where null) by onset_tick; an onset is a chord if it has 2 or more DISTINCT midiNote values. Rate = chords / onset groups. Quartiles: statistics.quantiles(n=4, method='inclusive') over per-movement rates (s03_overview.py, s70_per_sonata.py)."
 },
 {
  "claim": "About 64% of 3/8 RH chords are one gesture (all notes release together); the rest are two notated voices starting together, mostly with the lower staff silent",
  "value": "shared release 1110/1743 = 63.7%; unequal & lower staff silent 504/1743 = 28.9%; gesture chords = 1110/11228 = 9.9% of RH onsets (per-sonata median 6.6% [1.4, 11.1])",
  "how_measured": "For each chord, take the max release_tick per distinct pitch; shared = all of them equal. Lower staff 'sounding' = a lower-actuator note has onset_tick equal to the chord's tick, or the running max release of earlier lower-staff onsets is > that tick; otherwise silent (s20_metric_duration.py, s21_gesture_split.py, s71_gesture_rate.py)."
 },
 {
  "claim": "In 3/8, RH chords sit on the 8th-note grid; off-8th 16ths are almost never chorded",
  "value": "on downbeat or other 8th (beat 1, 2 or 3 exactly): (568+1049)/1743 = 92.8%; chord rate on the 8th grid 1617/6701 = 24.1%, on off-8th 16ths 125/3216 = 3.9%, finer 1/1311",
  "how_measured": "Position from tNote.beat of the group (1-based, in 8ths for 3/8): downbeat beat==1; other 8th = integer beat != 1; off-8th = beat*2 integer but beat not integer; finer = the rest. Rate = chords / all RH onset groups at that position (s20_metric_duration.py)."
 },
 {
  "claim": "In 3/8, RH chords fall on 8th-length line notes, while single notes are mostly 16ths",
  "value": "chords with an IOI of one 8th: 915/1739 = 52.6%, vs singles 1864/9467 = 19.7%; median IOI 8th vs 16th; chord rate on 16th-IOI notes 7.6% vs 8th-IOI notes 32.9%",
  "how_measured": "IOI = next RH onset group's onset_tick minus this one (ticks; ppq 1440, so an 8th = 720). The last group in each movement is excluded (s20_metric_duration.py)."
 },
 {
  "claim": "92% of 3/8 RH chords are dyads, and three quarters of the dyads are 3rds or 6ths",
  "value": "dyads 1603/1743 = 92.0%; of the dyads, 3rd 768 = 47.9%, 6th 417 = 26.0%, octave 172 = 10.7%",
  "how_measured": "Interval = top minus bottom in semitones, classed by mod 12: 3/4 = 3rd, 8/9 = 6th, 0 (nonzero) = octave; compound intervals fold in (s10_size_interval_line.py)."
 },
 {
  "claim": "In 3/8, both notes of a RH dyad are members of the experts' chord label 82% of the time",
  "value": "1312/1603 = 81.8% (+changes); strict 1226/1603 = 76.5%; neither note a member 10.1%",
  "how_measured": "Label = the tScoreChord row with the largest at_tick <= the onset (last seq). Members = (root_pc + intervals of chord_type) mod 12. '+changes' also adds the pitch classes of the label's parenthesised changes, taken root-relative in the scale of the (tonicised) key; the parser's root matches root_pc on 99.8% of labels (s30_harmony.py)."
 },
 {
  "claim": "In 3/8, the added tone of a 3rd or 6th dyad is the diatonic 3rd or 6th below the top in the local key",
  "value": "3rds 599/697 = 85.9%; 6ths 347/416 = 83.4% (simple intervals only, under 12 semitones)",
  "how_measured": "Local key = key_pc/key_minor of the label at the onset. Scale: major, or natural minor with steps 6 and 7 allowed natural or raised. Find the top's scale step; the bottom's pitch class must be in step-2 (3rd) or step-5 (6th) mod 7 (s31_rule_fit.py)."
 },
 {
  "claim": "RH chords are a passage-level texture: a bar with chords is usually followed by another",
  "value": "3/8: P(chord bar | previous bar has a chord) 574/781 = 73.5% vs P(chord bar | previous has none) 202/1724 = 11.7%; restated-figure bars keep the same chord slots 135/179 = 75.4%",
  "how_measured": "Consecutive bar pairs where both bars have RH onsets. 'Restated' = analysis.keyboard_texture.classify on the top note per onset gives exact, transposed, diatonic or contour. Same slots = identical offsets of the chord onsets within the bar (s51_persistence.py)."
 },
 {
  "claim": "Parallel-third runs in 3/8 move by step, with both voices going the same way",
  "value": "consecutive 3rd->3rd dyad pairs: top moves 1-2 semitones 297/354 = 83.9%; same direction 309/354 = 87.3%; 64.8% of all chords are in runs of 2 or more",
  "how_measured": "Run = a maximal stretch of adjacent RH onset groups that are all chords (rests do not break it). For each adjacent pair in a run where both are dyads of class 3rd, compare the two top pitches and the signs of the top and bottom moves (s40_runs.py)."
 },
 {
  "claim": "Phrase position barely changes the chord rate in 3/8",
  "value": "chord share of RH onsets: approach bar (bar before a cadence mark) 258/1537 = 16.8%; arrival bar 151/1046 = 14.4%; first bar of a phrase 242/1479 = 16.4%; elsewhere 1174/7636 = 15.4%",
  "how_measured": "Arrival bar = onset_tick // bar_ticks + 1 of each tScoreMark row with kind='cadence'; approach = arrival - 1; first bar of a phrase = bar of each phrase mark with value '{' or '}{'. Zones are non-exclusive; 'elsewhere' = no zone (s50_phrase.py)."
 },
 {
  "claim": "In 3/8, chords are concentrated in a few sonatas",
  "value": "top 4 sonatas by count (K96 273, K7 248, K21 202, K97 198) hold 921/1743 = 52.8%; 5/22 sonatas are under 2%; octave doublings 227/1743 = 13.0% of chords, of which K96 alone holds 113",
  "how_measured": "Per-movement chord counts from the same reader, sorted by count. An octave doubling = any added pitch with (top - p) % 12 == 0 (s70_per_sonata.py, s60_octaves.py)."
 }
]

===== design_implications
What a generator should do to place right-hand chords like Scarlatti, numbers for 3/8.

1. **Represent only the gesture class.** `Note.chord` = extra pitches, same hand, same duration as the line note. That matches the 63.7% of RH chords whose notes all release together. The other 36.3% are two notated voices; 79.6% of those have the lower staff silent and 88% stand alone in runs of 1. They are sub-voice polyphony and fall under the refused split, so do not imitate them with chord tones.
   - The ornament precedent fits only half-way. The .note/.mid writers drop `ornament`; chord tones must reach .note/.mid, the checker and Bob.

2. **The line is the top note.** The evidence for this is only modest: the top wins one-sided step connections by a per-sonata median of 61.6%, and about 1.3–1.7 to 1 pooled. The deciding argument is consistency: `figure_plan.yaml` was mined on the top note per onset (`_staff_bars` takes `max(midiNote)`), so adding tones below the line keeps the mined figure table valid.

3. **Decide chords per passage, not per note.**
   - Chord bars persist: P(next bar has chords | this one does) is 73.5%, vs 11.7% otherwise.
   - A restated figure keeps its chord slots 75.4% of the time.
   - So chord-ness belongs to the figure: the figure-plan step should choose it for a whole passage and restate it whenever the figure is restated. Do not sprinkle chords across notes.
   - Phrase position does not matter: approach, arrival, first bar and elsewhere all sit at 14–17%. No cadence rule is needed.

4. **Choose density per piece.**
   - Per-sonata chord rate in 3/8: median 10.8% [Q1 2.9%, Q3 20.3%]; 5 of 22 sonatas are under 2%.
   - Gesture chords: median 6.6% [1.4%, 11.1%] of RH onsets.
   - A single global 15% would match no sonata's character. Draw a per-piece level: some pieces nearly chordless, others with long chord passages.

5. **Where in the bar.**
   - Only on 8th-grid line notes (downbeat or other 8th: 92.8% of chords, about 89% of gestures) whose duration is at least an 8th (chord rate 32.9% on 8th IOIs vs 7.6% on 16ths).
   - Never on off-8th 16ths (3.9% rate) or anything finer (0.1%).
   - Downbeat and other 8ths have the same rate (25.1% vs 23.6%); this is a grid effect, not an accent.
   - Commonest chord bar: three 8th-note dyads (19.3% of chord bars). A passage of such bars is the target texture.

6. **Which tone.**
   - Dyads only at first (92%; 3-note 5.5%, 4-note 2.6%).
   - Pick the added tone from the line note's role in the chord sounding there:

     | Line role | Add below |
     |---|---|
     | Root | 6th (60%), or octave (25%) |
     | 3rd | 3rd (62.5%), or 6th (21%) |
     | 5th | 3rd (69%), or 5th (14%) |
     | 7th | 3rd (82%) |
     | Non-member (passing, 16.8% of gesture dyads) | diatonic 3rd (59%) or 6th (33%), moving in parallel with the line |

   - Each added tone is the diatonic 3rd or 6th below the line in the local key (85.9% and 83.4% of 3rd and 6th dyads) and a chord member (88.6% of added tones).
   - Rule order: harmony member first, diatonic interval second. Allow a non-member only when the line itself is passing inside a parallel run.

7. **Runs are parallel motion.**
   - 64.8% of chords sit in runs of 2 or more (22.7% in runs of 16 or more).
   - Keep the interval class fixed through a run (64.5% of all-dyad runs: 3rds 48.8%, 6ths 14.5%).
   - The line moves by step (3rds: 83.9% by step, 87.3% same direction).
   - In practice: within a chosen passage, put a parallel 3rd (or 6th) under each 8th of the line, swapping 3rd and 6th to stay a chord member on strong 8ths.

8. **Octave doublings are optional, not default.**
   - 13.0% of 3/8 chords, but per-sonata median only 4.9%, and K96 alone holds half of them.
   - When used: pure octave dyads (75.8%), mostly on the root (45.8%), in 8th-note passages.

9. **Left hand.** About half of 3/8 RH chords have the lower staff sounding (gesture & LH sounding = 45.6% of chords). An always-on left hand is therefore compatible with the gesture class. The "lower staff silent" texture is a separate texture decision (a bar of LH rests), not a chord rule. Its pooled 47% is concentrated: per-sonata median 22.2%.

10. **Spelling.** The chord field should carry each tone's degree, not just its pitch. 7.5% of dyad bottoms are outside the local key, and 73% of those come from applied (`/x`) labels, so their letter is not fixed by (pitch, local key). For the diatonic majority the degree is the line degree minus 2 (3rd) or minus 5 (6th), mod 7. A pitch-only field would leave the speller guessing for about 1 tone in 13.

11. **Byte-identity.** Every other genre leaves the field empty, so nothing else changes. Nothing in the measurements requires another genre to touch it.
