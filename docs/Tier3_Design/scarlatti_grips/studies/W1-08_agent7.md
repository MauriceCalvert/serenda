> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== report
## Hands, playability and ornaments in scarlatti.db (66 single-metre sonatas)

I read the database read-only from D:/projects/serenda/corpus/scarlatti.db (mode=ro). The scripts are in `C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\hands_play\`. `hp_lib.py` is the shared reader; each `sNN_*.py` produces one block of numbers.

**Scope**
- 69 sonatas. K31, K33 and K51 change metre and are skipped, as `mine_keyboard_texture` does. That leaves 66: 22 in 3/8, 9 in 3/4, 35 in other metres.
- tNoteJunk is empty, so no notes are excluded as junk.
- Upper staff = the actuator with the higher mean pitch. This matches DCML staff 1 exactly: the same-onset group counts agree note for note (RH 5480, LH 3207).
- Every number below is per staff. A staff is not always the physical hand (see crossing).

**Timing and chord labels**
- `release_tick - onset_tick` is the written length; the DCML writer emits written durations. It equals the gap to the next onset in the same hand for 54453/60277 = 90.3% of notes. 317 notes are truncated overlaps (tNoteReleaseDoubt).
- `root_pc` and `bass_pc` are absolute pitch classes. The lowest LH note at a label tick equals `bass_pc` in 8610/9540 = 90.3% of cases.
- Chord members are taken as root + `chord_type`: M, m, o, +, Mm7, mm7, MM7, o7, %7, mM7. It (5 labels) is excluded.
- The changes written in parentheses (1661/12283 = 13.5% of labels, e.g. V(64)) are ignored, so suspension tones count as non-members.

### 0. Baseline, and the finding that changes the design
- **Chord onsets** (≥2 notes at one tick in one staff):
  - RH: 3/8 1750/11228 = 15.6%; 3/4 429/3280 = 13.1%; pooled 5480/32277 = 17.0%. Per-sonata median 0.13 [Q1 0.031, Q3 0.268], max 0.71.
  - LH: 3/8 1212/6604 = 18.4%; 3/4 567/1522 = 37.3%; pooled 3207/18124 = 17.7%. Per-sonata median 0.156 [Q1 0.034, Q3 0.305], max 0.77.
  - Chords are concentrated in some sonatas, not spread evenly.
- **Members sharing one release ("struck")**:
  - RH: 3/8 1109/1750 = 63.4%; pooled 3334/5480 = 60.8%.
  - LH: 3/8 1109/1212 = 91.5%; pooled 2816/3207 = 87.8%.
- **How DCML notates these groups** (`s05`, `s06`):
  - RH pooled: 1701/5480 = 31.0% are ONE MuseScore chord (one stem). 3779 = 69.0% are notes in different voices (3400 single notes + 379 mixed). Of those multi-voice groups, 2149 have unequal lengths: a held note against a moving voice.
  - LH pooled: 2444/3207 = 76.2% are one chord.
  - In 3/8: RH one chord 626/1750 = 35.8%; LH 957/1212 = 79.0%.
  - Inside one chord_id, members sound equally long (ties followed) 98.6% (RH) and 99.5% (LH).
- **Mixed-length groups** (`s19`): RH 2146.
  - The longer member is the top 51.2% and the bottom 47.9%.
  - The held note lasts a median 1/4 bar ([1/4, 1/3]); ≥1 bar only 39/2146.
  - About 1.3 hand onsets fall under it: an eighth held against two sixteenths.
- **Unisons** (same pitch twice in one staff): 157 RH and 49 LH groups, all of them mixed-length. Struck chords hold none (0/3334 RH, 0/2816 LH).

### Line note (top for RH, bottom for LH): the data does not support it
- Nearest-member test (`s03`), on chords flanked by single notes:
  - RH: top 783/2002 = 39.1%, bottom 948/2002 = 47.4%, tie 13.0%.
  - LH: bottom 134/322 = 41.6%, top 126/322 = 39.1%.
- Stepwise test (`s16`): 70–80% undecided, because chords sit in leaps or in runs.
- Struck chords in runs mostly move in parallel (section b2), where both members are "lines".
- The RH line (top) note is an expert non-member in 846/3334 = 25.4% of struck chords.

### (a) Texture density (`s07`)
- **Notes attacked per onset** (both staves):
  - 3/8: 1: 7205/13265 = 54.3%; 2: 34.6%; 3: 8.0%; 4: 2.6%; 5+: 0.5%. Mean 1.60; per-sonata mean median 1.55 [1.49, 1.67].
  - Pooled: 1: 21288/37891 = 56.2%; 2: 31.8%; 3: 9.1%; ≥4: 3.0%; max 9.
- **Notes sounding per onset** (held notes counted):
  - 3/8: 1: 7.2%; 2: 8674/13265 = 65.4%; 3: 18.3%; 4: 8.1%; 5+: 1.0%. Mean 2.30; max 7.
  - 3/4: mean 2.81; ≥4 sounding 27.0%.
  - Pooled: mean 2.34; ≥4 sounding 3747/37891 = 9.9%; max 9.
- **Who attacks**, pooled (RH, LH): (1,0) 43.1%; (1,1) 22.2%; (0,1) 13.0%; (2,0) 8.1%; (1,2) 4.2%; (2,1) 3.9%; (2,2) 1.0%.
- The LH is silent at 19.0% of onsets (3/8: 17.5%).

### (b) Span (`s08`, `s08b`)
- **RH attacked chords**, pooled n=5480: median 6, p95 15, p99 20, max 40. >12 semitones: 415 = 7.6%.
  - Struck: median 4, p95 12, max 28, >12 112/3334 = 3.4%.
  - Mixed-length: p95 16, >12 14.1%.
  - 3/8 struck: p95 12, max 24, >12 47/1109 = 4.2%.
  - The 112 wide struck RH chords: 98/112 occur with the LH silent (the other hand is free). Their spans are mostly 15–16 (tenths). They are spread over 17 sonatas, led by K20 (16), K5 (14) and K14 (14).
- **LH attacked chords**, pooled n=3207: median 8, p95 12, p99 14, max 27. >12: 42 = 1.3%.
  - Struck: p95 12, max 22, >12 17/2816 = 0.6%.
  - The octave (12 semitones) is the commonest single span: 982/3207.
  - 3/8: p95 12, max 27.
- **Sounding stretch in one hand** at an onset it attacks (held notes included):
  - RH: p95 16, >12 1020/9107 = 11.2%.
  - LH: p95 12, >12 117/3873 = 3.0%.
- **Both hands, top to bottom** (RH top − LH bottom): p50 16, p95 34, max 51. Per-sonata max median 42 [36, 45.8]. 3/8: p95 34, max 51.

### (c) Gap between the hands (`s09`)
Gap = RH lowest sounding − LH highest sounding.
- **At onsets where either hand attacks a chord**:
  - Pooled n=5552: min −31, p5 3, Q1 6, median 12, Q3 16, p95 26.
  - Crossing (gap < 0): 157 = 2.8%. Shared pitch: 10 = 0.2%. Gap of 1–2 semitones: 69 = 1.2%.
  - Crossing occurs in only 8 of 65 sonatas: K47 84, K56 37, K99 24, K100 8. Per-sonata median 0.
  - 3/8: n=1886, crossing 2/1886, shared 0, p5 3, Q1 7, median 12.
- **At all onsets**: crossing 1971/29367 = 6.7%, in 18 of 66 sonatas (K99 294, K48 275, K36 206, K50 168); shared pitch 0.5%.

### (d) Both hands chording at the same onset (`s10`)
- Pooled: 491/37891 = 1.3% of onsets; 491/12510 = 3.9% of onsets where both hands attack.
- 3/8: 165/13265 = 1.2%. 3/4: 109/3534 = 3.1%.
- Per sonata: median 0.0004 [0, 0.016]; **33 of 66 sonatas have none**.
- Where (enrichment against all onsets):
  - Downbeat: 222/491 = 45.2% vs 14.0% of all onsets (×3.2).
  - Cadence arrival tick: 22/491 = 4.5% vs 2.0% (×2.2); 14 of these 22 are PAC.
  - Last 2 bars of a half: 6.5% vs 4.8% (×1.36), a weak effect.

### (e) Dissonant one-hand chords (`s12`)
Dissonant = a pair at a 2nd, 7th or tritone.
- **RH**: 488/5480 = 8.9% of chords (3/8: 190/1750 = 10.9%). Per-sonata median 0.047 [0, 0.109].
  - Interval as written: tritone 44.9%, 7th 31.8%, 2nd 15.0%. 61.5% are mixed-length.
  - All tones are expert members (chord sevenths) in 282/488 = 57.8%.
  - Non-member tones (226): top 164, bottom 55. Shorter than the others 58.4%.
  - They leave by step down 44.2%, step up 27.4%, held through the next onset 17.3%, leap 7.5%.
  - That is an appoggiatura on top in a two-voice texture.
- **LH**: 380/3207 = 11.8% (3/8: 163/1212 = 13.4%). Per-sonata median 0.071 [0, 0.165].
  - Interval: 2nd 46.3%, tritone 26.3%, 7th 25.3%. Struck 92.4%.
  - All members in 74.5%.
  - Non-member tones (107): re-struck at the next onset 60.7%, step down 25.2%.
- **Metric position** is no different from chords in general (RH downbeat 24.6% vs 23.8%; LH 40.0% vs 39.2%).

### (f) Cadences (`s11`, `s11b`)
- **Final arrival of each half** (the half's last cadence mark), 134 halves:
  - Types: PAC 126, IAC 4, HC 4.
  - Attacked (RH, LH): (1,1) 83/134 = 61.9%; (1,2) 9.0%; (2,1) 6.7%; (0,2) 4.5%. A 4-note-or-more chord: 6/134.
  - 3/8: (1,1) 28/44 = 63.6%; all 44 are PAC.
  - Pitch content: notes are the chord root 281/326 = 86.2%, third 7.7%, fifth 6.1%.
  - LH chords at the arrival: 30/134, of which 25/30 are octaves. RH chords: 26/134.
  - After the arrival, the half continues for a median 8.5 onsets [0, 16].
- **Last onset of each half**: on a downbeat in 3/8 for 42/44. Pooled it is only 82/138, because the last onset can be an upbeat into the repeat.
- **Last bar** of each half: median 1 onset per hand.
- **Cadence arrivals in general** (pooled):
  - PAC 341: RH chord 17.0%, LH chord 12.3%, both 4.1%.
  - HC 236: RH 19.9%, LH 15.3%.
  - IAC 141: RH 31.9%.

### (g) Ornaments and grace notes (`s04`, `s13`)
- **The database holds neither.** tNoteDeco (63979 rows, one per note) is melodic decoration: interval, contour, beat strength, degree, inflection. `dcml_note_read.onset_notes` drops every grace-note row, and articulations are never imported.
- Counted instead from the DB's own source TSVs (D:/downloads/DCML/scarlatti_sonatas-main, read-only), pooled:
  - **RH**: grace notes 229/38351 note onsets = 6.0/1000 (appoggiatura 81, grace16 69, grace32 63, acciaccatura 9). Ornaments 703 = 18.3/1000 (ornamentTrill 644, ShortTrill 53). 680/703 sit on single notes, not chords. Per sonata median 17.2/1000 [2.1, 30.7], max 89.8.
  - **LH**: grace notes 32/22107 = 1.4/1000. Ornaments 139 = 6.3/1000 (trill 91, trill spanner 33), all on single notes. Per sonata median 0 [0, 2.8].
  - 3/8 RH: ornaments 314/13164 = 23.9/1000, of which 190 are on a single note on the downbeat.

### (h) Doubling and parallels (`s14`, `s15`, `s15b`)
- **Doubling across the hands**, at onsets where both attack and one chords (pooled 4103, all labelled):
  - A pitch class in both hands: 1862 = 45.4%.
  - Doubled pitch classes: root 46.6% (×1.46 its base rate), third 23.4% (×0.81), fifth 21.3% (×0.94), non-member 5.3% (×0.47), seventh 3.3% (×0.66).
  - Leading tone doubled: 56/844 = 6.6% (3/8: 32/309 = 10.4%); 52 of the 56 are in V or vii° chords.
- **Doubling inside a hand**: LH octaves fall on the root 628/790 = 79.5% and the third 15.2%. RH: root 39.4%, third 29.0%.
- **Parallel fifths/octaves** (exact interval kept, both tones attacked, move ≤5 semitones), on successive onset pairs:
  - Line-to-line (RH top against LH bottom) in chordal texture: 47/11815 = 0.4% of pairs, or 47/1665 = 2.8% of similar-motion pairs. Present in 22 of 64 sonatas.
  - Single-note texture: P8 102/2950 = 3.5% of similar-motion pairs, concentrated in octave-unison passages (one sonata at 0.57).
  - Chord tones against the other hand, with no line-to-line parallel (cross-inner): 532/11815 = 4.5%. Present in 50 of 64 sonatas; per sonata median 0.030 [0.008, 0.055].
  - Inside one hand (mostly LH octave runs): 635/11815 = 5.4%, in 39 of 64 sonatas.
  - 3/8: line-to-line 14/3512 = 0.4%; cross-inner 153/3512 = 4.4%; inside a hand 285/3512 = 8.1%.
  - **Scarlatti keeps the outer lines clean and writes parallels between chord tones freely.**

### Placement and content of struck chords (`s17`, `s20`)
- **Rate**: RH 3334/32277 = 10.3% of RH onsets (3/8: 1109/11228 = 9.9%; per-sonata median 0.066 [0.014, 0.111]). LH 2816/18124 = 15.5% (3/8: 1109/6604 = 16.8%; median 0.14 [0.054, 0.263]).
- **Metric position**, 3/8 RH: chords fall on the eighth-note beats (beat 1: 12.5%, beat 2: 14.7%, beat 3: 16.8%) and almost never between them (sixteenths: 3.3–4.2%; 32nds: 0%). 3/8 LH: beat 1 22.2%, beat 2 17.7%, beat 3 20.0%.
- **Outer interval**:
  - RH 3/8: 3rd 46.6%, 6th 26.7%, 8ve 13.8%, 10th 3.6%, 5th 3.6%, tritone 2.3%.
  - LH 3/8: 3rd 32.6%, 8ve 31.1%, 6th 16.7%, 5th 8.7%.
- **Chord size**: RH dyads 3072/3334 = 92.1%. LH dyads 2191/2816 = 77.8%, triads 530 = 18.8%.
- **Added tones** that are expert chord members: RH 2502/3334 = 75.0% of chords; LH 2544/2816 = 90.3%.
  - LH line note is the root 52.0% or the third 33.4%; it adds the root (the octave) 31.3%, the fifth 31.1%, the third 22.3%.
  - RH adds the third 28.7% or the root 28.0%.
- **Runs**:
  - LH: 2231/3207 = 69.6% of chords sit in runs of 5 or more; 10.4% stand alone.
  - RH: 2410/5480 = 44.0% in runs of 5 or more; 2009 = 36.7% alone. Per-sonata alone share median 0.375 [0.155, 0.674].
  - Inside runs, successive chords keep the interval number: RH 1768/2858 = 61.9% (3rds 1104, 6ths 395, 8ves 241); LH 1068/2450 = 43.6% (8ves 492, 3rds 465).
  - Lone chords fall on the downbeat more often: LH 52.9% vs 37.6% in runs.

### Spelling of chord tones (`s18`, TSV `tpc`)
The written interval from the line note equals a plain diatonic reading of the semitones for:
- RH one-chord groups: 1779/1828 = 97.3%.
- LH one-chord groups: 2986/3102 = 96.3%.
- Multi-voice groups: 94–96%.

The rest:
- Tritones, spelled either A4 or d5: RH 2.3%, LH 3.5%.
- Chromatic spellings (d7, A2, d4, A5): ≤1%.

So a chord tone's letter cannot always be read from the line note plus its semitone offset, and the speller (L025) needs a degree for each chord tone.

### The playability contract, as measured
1. **Span per hand** for a struck chord ≤ 12 semitones: RH 3222/3334 = 96.6%, LH 2799/2816 = 99.4%. A RH tenth (15–16) is allowed only while the LH is silent (98 of 112 wide cases). Never wider than 24.
2. **Gap between the hands** at a chord onset ≥ 1 semitone, and no key shared by both hands (shared 10/5552). Normal minimum about 3 (p5); median 12.
3. **No crossing at a chord onset.** It happens in 157/5552 cases, all in 8 sonatas that use crossing as their device (K47, K56, K99, K100).
4. **Both hands together**: total span ≤ about 34 (p95); max 51.
5. **Notes sounding**: ≤ 4 in 98.5% of onsets (pooled 34155/37891 sound 1–4); max 9.
6. **Chord size**: RH ≤ 2 tones (92%), LH ≤ 3 (97%).
7. **No unison** inside a struck chord (0/6150).

===== headline_claims
[
 {
  "claim": "RH same-onset 'chords' are mostly NOT one-duration chords: members share one release in only 60.8% of RH groups vs 87.8% of LH groups",
  "value": "RH 3334/5480 = 60.8% (3/8: 1109/1750 = 63.4%); LH 2816/3207 = 87.8% (3/8: 1109/1212 = 91.5%)",
  "how_measured": "s03_baseline.py: per movement (66, metre-changing K31/K33/K51 skipped), upper staff = actuator of higher mean midi; group non-junk tNote by onset_tick within an actuator; a chord = >=2 notes; 'one release' = len({release_tick}) == 1"
 },
 {
  "claim": "In the DCML source notation most RH simultaneities are written as separate voices, not one chord; most LH ones are one chord",
  "value": "RH one chord_id 1701/5480 = 31.0%, separate voices 3779/5480 = 69.0%; LH one chord_id 2444/3207 = 76.2% (3/8: RH 626/1750 = 35.8%, LH 957/1212 = 79.0%)",
  "how_measured": "s05_tsv_voices.py over D:/downloads/DCML/scarlatti_sonatas-main/notes/*.notes.tsv (K031/K033/K051 skipped): drop gracenote rows and tie continuations (tied 0/-1), group by (staff, mc, mc_onset), >=2 notes; class by number of distinct chord_id / voice. Group totals equal the DB's chord counts (5480/3207)"
 },
 {
  "claim": "A struck chord stays within an octave in each hand; wider RH struck chords (mostly tenths) occur almost only while the LH is silent",
  "value": "struck span <=12: RH 3222/3334 = 96.6%, LH 2799/2816 = 99.4%; p95 12 both; RH >12 112 cases, 98/112 with LH sounding nothing",
  "how_measured": "s08_span.py and s08b_wide_struck.py: span = max midi - min midi of a one-release same-onset group; other-hand silence = no LH note with onset <= t < release_tick at that tick"
 },
 {
  "claim": "At onsets where either hand chords, the hands almost never cross or share a key; crossing is confined to a few sonatas",
  "value": "crossing 157/5552 = 2.8% in 8/65 sonatas (K47 84, K56 37, K99 24, K100 8); shared pitch 10/5552 = 0.2%; gap p5 3, median 12 semitones (3/8: crossing 2/1886, shared 0)",
  "how_measured": "s09_gap.py: timeline of every onset tick of either hand; sounding = notes with onset <= t < release_tick; gap = min RH sounding midi - max LH sounding midi, kept where both sound and either hand attacks >=2 notes at t"
 },
 {
  "claim": "Both hands attack a chord at the same onset only rarely, half the sonatas never, and mostly on downbeats",
  "value": "491/37891 = 1.3% of onsets (3/8: 165/13265 = 1.2%); 33/66 sonatas have none; on the downbeat 222/491 = 45.2% vs 5291/37891 = 14.0% of all onsets",
  "how_measured": "s10_both_chord.py: union onset timeline; both = RH attacked >= 2 and LH attacked >= 2 at the tick; downbeat = tNote.beat == 1"
 },
 {
  "claim": "The final arrival of each half is one note per hand, on the root",
  "value": "(1 RH, 1 LH) attacked 83/134 = 61.9% (3/8: 28/44 = 63.6%); notes there are the expert root 281/326 = 86.2%; LH chords there are octaves 25/30",
  "how_measured": "s11b_half_arrival.py: halves from tScoreMeasure.next (a measure whose next lists a target <= its own mc ends a half; the last half ends at the movement's end); arrival = last tScoreMark kind='cadence' tick inside the half that is an onset; role vs tScoreChord in force (last at_tick <= t, by seq), members = root_pc + chord_type intervals"
 },
 {
  "claim": "Scarlatti avoids parallel 5ths/8ves between the outer lines but writes them freely between chord tones",
  "value": "chordal successive pairs 11815: line-to-line P5/P8 47 = 0.4% (22/64 sonatas); cross-hand chord-tone parallels without a line-to-line one 532 = 4.5% (50/64 sonatas); inside one hand 635 = 5.4%",
  "how_measured": "s15b_parallels_split.py: successive ticks of the union timeline where both hands sound; parallel = tones x1->x2, y1->y2 with x2,y2 attacked at t2, x2-x1 == y2-y1 == d, 0<|d|<=5, (x1-y1) mod 12 in {0,7}; line = RH top / LH bottom sounding; chordal = some hand sounds >=2 at t1 or t2"
 },
 {
  "claim": "Struck chords fall on the eighth-note beats in 3/8, not between them, and come in parallel runs",
  "value": "3/8 RH struck-chord rate: beat 1 12.5%, beat 2 14.7%, beat 3 16.8% vs 3.3-4.2% on sixteenths, 0% on 32nds; LH chords in runs of 5+ 2231/3207 = 69.6%; successive RH chords in a run keep the interval number 1768/2858 = 61.9% (3rds 1104, 6ths 395)",
  "how_measured": "s20_struck_where_what.py (tNote.beat rounded to 1/4 beat; rate = struck chords / hand onsets at that position) and s17_runs.py (run = maximal consecutive hand onsets each with >= 2 notes; number classes 3/4 st = 3rd, 8/9 = 6th, 12 = 8ve)"
 },
 {
  "claim": "The DB holds no ornaments or grace notes; in the DCML source, trills sit on single RH notes",
  "value": "tNoteDeco = melodic decoration, one row per note (63979); grace rows dropped by dcml_note_read.onset_notes. Source: RH ornaments 703/38351 = 18.3 per 1000 note onsets (trill 644), 680/703 on single notes; LH 139/22107 = 6.3/1000; grace notes RH 229 = 6.0/1000, LH 32 = 1.4/1000",
  "how_measured": "s13_ornaments.py: notes.tsv 'gracenote' column; chords.tsv 'articulation' values starting 'ornament' plus the 'Trill:prallprall' spanner column; chord vs single from the notes in the same chord_id; denominator = non-grace tie-start notes per staff"
 },
 {
  "claim": "The proposed line note (RH top, LH bottom) is not supported by melodic proximity",
  "value": "nearest member to the single-note neighbours: RH top 783/2002 = 39.1% vs bottom 948/2002 = 47.4%; LH bottom 134/322 = 41.6% vs top 126/322 = 39.1%; RH top note an expert non-member in 846/3334 = 25.4% of struck chords",
  "how_measured": "s03_baseline.py: chords whose previous and next onsets in the same hand are single notes; the member minimising |m-prev|+|m-next|; non-member share from s20_struck_where_what.py"
 }
]

===== design_implications
The `chord` field should hold struck, one-duration chords only.
- That is what the proposal can represent: RH 3334/32277 = 10.3% of RH onsets (3/8: 9.9%), LH 2816/18124 = 15.5% (3/8: 16.8%).
- It covers 88% of LH chords but only 61% of RH chords.
- The other 39% of RH same-onset groups are notated as two voices by DCML: a beat-long note held against two sixteenths, held equally often on top (51%) and bottom (48%). They are the refused sub-voice case.
- Leave them out. Do not stretch the field with a per-tone duration unless the operator rules a held chord tone to be one gesture.
- A chord tone never repeats the line's pitch (0 unisons in 6150 struck chords).
- Each chord tone needs its own degree for the speller. The interval to the line is not a plain diatonic reading for 3-6% of chord tones (A4/d5, d7, A2).

The line note need not be an extreme of the chord.
- The data does not support RH top / LH bottom as the line (RH nearest-member test: top 39%, bottom 47%).
- The RH top is a non-member in 25% of struck chords, typically an appoggiatura with a member below it.
- So the field should allow tones above or below the line. In practice: RH adds a 3rd or 6th below the line (3rd 47%, 6th 27%, 8ve 14% in 3/8). LH adds an octave, 3rd, 6th or 5th above the bass.

Which tones:
- 75% (RH) and 90% (LH) of struck chords add only expert chord members.
- LH: bass on the root (52%) or third (33%); adds the root as an octave (31%), the fifth (31%) or the third (22%).
- RH: adds the third or the root.

How many: RH dyads 92%; LH dyads 78%, triads 19%; 4 or more notes under 3%.

Where:
- Only on beat-level onsets: in 3/8 the eighths, about 12-17% of beat onsets carry a RH chord; about 4% of sixteenth onsets; never 32nds.
- LH chords favour the downbeat when isolated (53%).
- Chords come in runs: LH 70% in runs of 5 or more. RH: 44% in runs of 5 or more, 37% alone.
- Runs move in parallel: RH 3rds/6ths 62% of successive pairs; LH octaves/3rds 44%.
- Chord density is a per-sonata or per-section texture choice, not an even sprinkle. Per-sonata interquartile range of struck rate: RH 1.3-11%, LH 3-27%.

Both hands chording at once is rare (1.3% of onsets; 33 of 66 sonatas never do it). Reserve it for downbeats and cadence arrivals (×3.2 and ×2.2 their base rate).

Cadences: the final arrival of each half is one note per hand on the root (62%), with an optional LH octave. Do not build big final chords.

Dissonance:
- A chord seventh or tritone that is an expert member is fine in either hand.
- A RH non-member tone is the top, shorter than the others, and resolves down by step.
- LH 2nds are struck and re-struck (61% re-struck at the next onset).
- These are costs, not vetoes, per the 'out of the rut' rule.

Ornaments: trills belong on single RH notes (97%). The planner should not put an ornament and chord tones on the same note.

Checker consequence: parallel fifths/octaves should be judged line to line only.
- Parallels between chord tones (cross-hand 4.5% of chordal successions, in 50 of 64 sonatas; inside a hand 5.4%, i.e. LH octave runs) are idiomatic.
- If the parallels rule (a warning, so a cost) is applied to chord tones, it will fight every LH octave run and every RH third over a moving bass.
- Doubled roots are preferred (×1.46). A doubled leading tone occurs at 6.6% of leading-tone onsets, in dominant chords, so it is allowed.

Playability contract:
- Struck span ≤ 12 per hand. A RH tenth (15-16) only while the LH is silent.
- At least 1 semitone between the hands, no shared key, typical minimum about 3.
- No crossing at a chord onset.
- Total span ≤ about 34 semitones (p95).
- ≤ 4 notes sounding (98.5% of onsets).
