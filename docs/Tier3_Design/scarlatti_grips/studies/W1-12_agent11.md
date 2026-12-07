> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== verdicts
[
 {
  "claim": "1. 3/8 RH: share of onsets that are chords, and per-sonata spread",
  "reproduced": true,
  "own_value": "1750/11228 = 15.6%; per sonata median 11.0% [Q1 2.9, Q3 20.3; min 0.0, max 36.5; n=22]; 8/22 under 5%; top 5 sonatas hold 1107/1750 = 63.3%",
  "note": "Exact match (v03_chord_rates.py). Seven of the 1750 are unison duplicates: two voices of one staff on the same pitch, where the DCML transcription cuts one note to gate 0. Counting only groups with 2+ distinct pitches gives 1743/11228 = 15.5%. 3 of the 22 sonatas have no RH chords at all, so the RH chord rate is concentrated, not evenly spread."
 },
 {
  "claim": "2. 3/8 LH chord rate and spread; 3/4 LH twice as chordal; all metres",
  "reproduced": true,
  "own_value": "3/8: 1212/6604 = 18.4% (median 16.1 [5.6, 31.0], max 58.2; 4/22 under 5%; top 5 hold 677/1212 = 55.9%). 3/4: 567/1522 = 37.3% (median 41.3 [22.6, 50.5], n=9). All 66: 3207/18124 = 17.7%. 2+ distinct pitches: 3/8 1202/6604, 3/4 551/1522 = 36.2%",
  "note": "Exact match. The 3/4 figure rests on 9 movements, and the top 5 hold 469/567 = 82.7% of its chords. The 3/4 count includes 16 zero-gate unison duplicates, and the ratio is still about 2x without them (36.2 vs 18.2). It is a side comparison: G3c is in 3/8."
 },
 {
  "claim": "3. RH chords are beat-level dyads of a 3rd/6th; almost never on a 16th off-beat",
  "reproduced": true,
  "own_value": "Dyads 1609/1750 = 91.9% (3-note 96, 4-note 45). 3rd 696 + 6th 416 = 1112/1609 = 69.1%; octave 164/1609 = 10.2%; 10ths 71; unison 7. Chord rate by position (ticks from origin_tick, beat = 720 ticks): downbeat 571/2260 = 25.3%, other beats 1053/4441 = 23.7%, off-beat 126/4527 = 2.8%. On downbeat or beat: 1624/1750 = 92.8%",
  "note": "Exact match. Positions taken from ticks give the same numbers as the DB's beat column. There is no downbeat preference (25.3 vs 23.7). Only simple intervals are counted as 3rd/6th; with compound 3rds/6ths (10ths, 13ths) the share is higher. The 7 unison 'dyads' are transcription duplicates."
 },
 {
  "claim": "4. Chords come in passages; half of RH chords sound with the LH staff silent",
  "reproduced": true,
  "own_value": "Over all bars in the span: P(bar has an RH chord) 794/2587 = 30.7%. P(chord bar | previous bar a chord bar) 575/790 = 72.8%; 219 runs, mean 3.63 bars. LH silent at the RH chord onset 820/1750 = 46.9% (silent for the whole chord 810/1750); baseline, LH silent under single RH notes 1502/9478 = 15.8%",
  "note": "The numbers reproduce. The analyst's denominator 2565 equals 2587 − 22, so it appears to exclude each movement's first bar; this does not matter. CAVEAT: the 46.9% is a pooled figure that hides strong concentration. K21 (196/203), K7 (150/248) and K97 (126/198) hold 472/820 = 57.6% of the silent cases. The per-sonata median is 16.1% [Q1 0.0, Q3 62.1], and 8 of the 19 sonatas with chords never have the LH silent under one. 'Half of RH chords' does not describe a typical sonata. (v04_context.py, v08_texture_classes.py)"
 },
 {
  "claim": "5. A same-duration chord field covers most LH chords but only ~2/3 of RH chords",
  "reproduced": true,
  "own_value": "RH 1109/1750 = 63.4% (per sonata median 70.4 [58.2, 85.3], min 15.8, n=19 with chords); LH 1109/1212 = 91.5% (median 94.7 [82.2, 97.4]). Where the RH gates differ: another tone longer than the top 281, shorter 352, zero-gate duplicate 8. 3/4 RH 248/429 = 57.8%; all metres RH 3334/5480 = 60.8%, LH 2816/3207 = 87.8%",
  "note": "Exact match (that both hands come to 1109 is a coincidence). It depends on choosing the top as the RH line note; the RH-top definition is itself unsupported (see flaws). In 36.6% of RH chords the staff holds two voices of different lengths, which a same-duration chord field cannot represent."
 },
 {
  "claim": "6. The LH line note of a chord is its bottom (the expert bass)",
  "reproduced": true,
  "own_value": "Bottom pc == DCML bass_pc 1042/1212 = 86.0%; top 284/1212 = 23.4%; all metres 2912/3207 = 90.8% vs 911/3207 = 28.4%",
  "note": "Exact match. Labels are matched by the largest (at_tick, seq) at or before the onset; tScoreChord ticks are in the notes' tick frame, and no group falls before the first label. Caveat: 344/1212 = 28.4% of 3/8 LH chords are octaves or unisons, where the bottom and top pitch class are the same. Without them the bottom matches the bass in 786/868 = 90.6%. Baseline: 3322/5392 = 61.6% of single LH notes match the bass. The claim stands."
 },
 {
  "claim": "7. G3c LH arpeggiates triads where Scarlatti steps or repeats",
  "reproduced": true,
  "own_value": "3rds: G3c 294/671 = 43.8% (per piece 41.9, 43.6, 45.6, 44.1) vs corpus 1042/6582 = 15.8% (per-sonata median 13.6, max 29.3). Repeats: 1/671 = 0.1% vs 662/6582 = 10.1% (per-sonata min 0.8). Steps: 87/671 = 13.0% vs 2109/6582 = 32.0%",
  "note": "Exact match (v05_texture.py). The G3c .note files parse cleanly: 0 bar mismatches, and neither track has a multi-note onset. CAVEAT: scarlatti_Am_2 and scarlatti_G_2 are the same seed-2 surface in two keys (514 rows each, identical offsets, durations and tracks; 418/513 moves share contour). So the evidence is 3 independent surfaces, not 4, and 'all 4 G3c above the max' overstates independence. The effect is large enough that the conclusion stands."
 },
 {
  "claim": "8. G3c RH has no wide leaps and no long scale runs",
  "reproduced": true,
  "own_value": "Moves of an octave or more: 7/1119 = 0.6% (per piece max 0.9) vs 726/11206 = 6.5% (per-sonata min 1.2, median 4.5). Moves inside runs of 4+ steps one way: 33/1119 = 2.9% vs 2033/11206 = 18.1%. Longest run 5, 5, 5, 5 vs corpus per-sonata median 9 [7.25, 11.75], range 4..22",
  "note": "Exact match. It inherits the RH-line-is-top convention, which the data do not support (see flaws), and the duplicated seed-2 surface (3 independent pieces). The direction is robust."
 },
 {
  "claim": "9a. G3c LH never rests (bars with nothing sounding)",
  "reproduced": true,
  "own_value": "G3c 0/258 vs corpus 329/2587 = 12.7% (per sonata median 4.2 [0.9, 22.4], max 40.7)",
  "note": "Exact match. A bar counts as sounding when a gate interval [onset, release) overlaps the bar."
 },
 {
  "claim": "9b. G3c LH changes bar texture class half as often (20.5% vs 41.5%)",
  "reproduced": false,
  "own_value": "Reading the stated class list literally (a single-onset bar counts as 'pulse'; 'repeated' = all onsets one pitch): G3c 23/254 = 9.1% vs corpus 903/2565 = 35.2%, about a quarter as often. With the analyst's code taxonomy, read after I had my own number (a single onset is 'held' or 'chord-held'; 'repeated' = half or more of the moves are 0, including the move in from the previous bar): 52/254 = 20.5% vs 1065/2565 = 41.5%, reproduced exactly",
  "note": "The definition is unsound for a headline. The class scheme is ad hoc and order-dependent, and its text does not say where a one-onset bar goes, so the ratio moves from 0.26 to 0.49 with the taxonomy. Only the direction (G3c changes LH texture less) is robust. Under either taxonomy 'pulse' (3 or fewer onsets) takes most G3c bars (227/258 or 169/258)."
 },
 {
  "claim": "10. G3c pieces are about half the length of a 3/8 sonata",
  "reproduced": true,
  "own_value": "G3c 52, 66, 70, 70 bars (median 68) vs corpus 3/8 per-sonata median 114.5 [Q1 75.75, Q3 151.5; 24..247]",
  "note": "Exact match. The ratio is 68/114.5 = 0.59, so 'about half' is generous. 3 of 22 sonatas (24, 26, 67 bars) are shorter than 70. Both sources write repeats once: the corpus's last note falls inside its last score measure (not unfolded), and no G3c bar k equals bar k+L for a half-length L. The span includes any anacrusis bar. Two of the four G3c lengths are the same seed-2 surface."
 }
]

===== method_flaws
VERDICT: 10 of 11 verdicts reproduce. I split claim 9 in two: the rest-bar half reproduces; the texture-class-change half does not, because its taxonomy is unsound. The flaws below change interpretation, not the headline numbers.

FLAWS
1. RH line = TOP is assumed, never tested, and the data do not support it (v06_extra.py, v07_rh_line.py). In 3/8, for an RH dyad next to a single RH note, the BOTTOM tone is closer in pitch to the note before in 423/732 = 57.8% of cases and the top in 283/732 = 38.7% (after: 429/750 vs 300/750). Testing which tone moves by step or repeat from the note before AND to the note after gives top 71, bottom 62, both 4, neither 420, which settles nothing; per sonata, top/(top+bottom) has median 52.3% [Q1 8.3, Q3 79.3]. Claims 5 and 8 and the proposed chord field's 'line' depend on this convention. LH = bottom IS supported (claim 6).
2. The 46.9% LH-silent-under-RH-chord figure is concentrated (v08_texture_classes.py). K21, K7 and K97 hold 472/820. Per sonata: median 16.1% [Q1 0, Q3 62.1], and 8 of the 19 sonatas with RH chords never have the LH silent under one.
3. Zero-gate unison duplicates count as 'chords' under the 2+ notes definition. There are 215 such notes, all at the same pitch and onset as a partner: two voices of one staff on one pitch, which the DCML transcription cuts to gate 0 (dcml_programme S1). Effect: 3/8 RH 7/1750 and LH 10/1212, negligible; 3/4 RH 42/429 = 9.8% of its 'chords'; all-metre RH 157/5480. Counting 2+ distinct pitches (equivalently, dropping zero-gate notes) fixes it.
4. The G3c set is not 4 independent pieces. scarlatti_Am_2 and scarlatti_G_2 are the same seed-2 surface in two keys: identical offset, duration and track columns (514 rows), with 418/513 moves sharing contour. The 'all 4' statements in claims 7 and 8 count it twice.
5. Claim 9b's taxonomy is ad hoc and order-dependent: see verdict 9b (9.1% vs 20.5% for G3c, depending on where a one-onset bar is put).
6. Claim 4's denominator is 2565 rather than all 2587 bars, apparently excluding each movement's first bar. Immaterial (30.8% vs 30.7%).

CHECKED AND CLEAN
- Upper staff: the higher-mean-pitch actuator is ordinal 1 in 66/66 single-metre movements. Hand crossing exists: the upper staff's top is below the lower staff's bottom at 862/12510 = 6.9% of common onsets (K36 103/250, K48 99/341). Chords are counted per staff, which is the DCML staff, so this does not change any count.
- Junk notes: tNoteJunk has 0 rows, so excluding them changes nothing.
- Grace notes and ties: tools/corpus/dcml_note_read.py drops gracenote rows and merges each tie chain into one note. The DB therefore holds no grace notes and no split ties. tNoteDeco is a per-note melodic-decoration table (63979 rows = every note), not ornaments. The very short notes (80–144 ticks, 87 in 3/8) never share an onset, so they are never chord partners.
- Ticks per bar: ppq 1440, so a 3/8 bar = 2160 ticks. bar = floor((onset − origin_tick)/tpb) + 1 for every note in all 66 single-metre movements.
- Metre changes: K31, K33 and K51 are excluded. K33 is headed 3/8, so 3/8 has 22 movements, not 23.
- Repeats are written once in both sources.
- G3c .note files: CSV with no '##' header lines. bar = floor(offset/0.375) + 1 for every row, and neither track has a multi-note onset, so G3c truly has zero chords.

EXTRA MEASUREMENTS FOR THE DESIGN (3/8 unless stated)
- Chord tones and the expert chord (v06_extra.py): non-line RH tones are in the label chord (root_pc + chord_type) 1625/1936 = 83.9%, LH 1333/1499 = 88.9%. Every tone of the group is in the label chord: RH 1340/1750 = 76.6%, LH 1063/1212 = 87.7%. Baseline for single notes: RH 6911/9476 = 72.9%, LH 4820/5391 = 89.4%.
- Spelling (finding 0179): non-line tones diatonic to the DCML local key (minor = natural plus raised 6/7): RH 1794/1936 = 92.7%, LH 1425/1499 = 95.1%. About 1 RH chord tone in 14 is chromatic, so a chord tone needs its own degree/inflection; it cannot borrow the line note's.
- LH chord composition: 3rd/6th incl. compound 467/1212 = 38.5%; octave 334 = 27.6%; 3-note 237 = 19.6%; 4th/5th 112 = 9.2%; 4–5 note 24; other dyad 28; unison duplicates 10.

SKEPTIC HEADLINES (each re-measurable; scripts named)
H1 3/8 RH chord rate 1750/11228 = 15.6%, per-sonata median 11.0 [2.9, 20.3], top 5 = 63.3%. Method: same-onset groups of the higher-mean-pitch actuator. (v03_chord_rates.py)
H2 3/8 LH chord rate 1212/6604 = 18.4%, median 16.1 [5.6, 31.0]. (v03_chord_rates.py)
H3 RH chords: 92.8% on downbeat or beat positions; 69.1% of dyads are simple 3rds/6ths. (v03_chord_rates.py)
H4 Only 1109/1750 = 63.4% of RH chords have all tones with the top note's gate; LH 1109/1212 = 91.5%. (v04_context.py)
H5 LH chord bottom pc = DCML bass_pc 86.0%, 90.6% without octave-only chords; single LH notes 61.6%. (v04_context.py)
H6 RH top is not demonstrably the line: the bottom tone is nearer the adjacent single note 57.8% vs 38.7%. (v06_extra.py)
H7 LH silent under RH chords 820/1750 = 46.9% pooled, but per-sonata median 16.1% and 3 sonatas = 57.6%. (v04_context.py, v08_texture_classes.py)
H8 G3c LH moves by a 3rd 43.8% vs corpus 15.8% (max 29.3); repeats 0.1% vs 10.1%. Am_2 and G_2 are one surface. (v05_texture.py, v06_extra.py)
H9 G3c RH octave-or-more moves 0.6% vs 6.5%; longest step run 5 vs median 9. (v05_texture.py)

All scripts are in C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\verifier\ (vlib.py, v00–v08). The DB was opened read-only, no repo file was edited, and nothing was committed.
