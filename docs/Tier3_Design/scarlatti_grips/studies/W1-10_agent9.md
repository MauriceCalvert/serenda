> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== verdicts
[
 {
  "claim": "In 3/8, about 18% of left-hand onsets are chords (3/4 36.2%; 66 movements pooled 17.4%).",
  "reproduced": true,
  "own_value": "3/8: 1202/6604 = 18.2%; 3/4: 551/1522 = 36.2%; pooled (66): 3158/18124 = 17.4%. Per-sonata 3/8: median 16.1% [Q1 5.6%, Q3 30.2%], n=22, 2/22 sonatas with no LH chord, top-5 sonatas (K44 173, K57 163, K96 123, K62 117, K97 94) hold 670/1202 = 55.7%. 3/4: median 41.3% [20.6, 50.0], n=9, top-5 hold 462/551 = 83.8%. Pooled: median 15.5% [3.2, 30.5]. RH for reference: 3/8 1743/11228 = 15.5% (median 10.8% [2.9, 20.3]).",
  "note": "Exact match (v10_rate.py). Caveat for the design: the rate is unevenly spread. The 3/8 interquartile range runs from 5.6% to 30.2%, and five sonatas hold over half the chords. The 3/4 figure rests on 9 sonatas, 5 of which hold 84%. Counting note ROWS instead of distinct pitches would add 10 false LH chords in 3/8 (49 pooled). These are zero-length same-pitch duplicates; the claim's distinct-midiNote definition avoids them."
 },
 {
  "claim": "LH chords in 3/8 sit on the 8th grid; none falls on the second 16th of the bar.",
  "reproduced": true,
  "own_value": "Chords at 16th slots 0/2/4: 552+256+342 = 1150/1202 = 95.7%. Slot 1: 0/375 onsets are chords. Off the 16th grid: 0/277. Slot 3: 20/408, slot 5: 32/346. Chord rate at slot 0 (downbeat) is 552/2170 = 25.4%. Per sonata, the share of chords on 8ths has median 100% [Q1 100%, Q3 100%] over the 20 sonatas with chords.",
  "note": "Exact match (v20_metric.py). The slot taken from beat equals (onset_tick - origin_tick) mod ticks-per-bar at ppq 1440 for every LH onset in the 66 movements (0 mismatches), so the grid is sound. 52/1202 = 4.3% of chords sit on the off-8th 16ths 3 and 5. 'On the 8th grid' is a strong tendency, not a rule."
 },
 {
  "claim": "Bars of six 16ths in the left hand essentially never carry a chord.",
  "reproduced": true,
  "own_value": "3/8, LH cell [1/16 x6]: 287 bars, 1722 onsets. Chord onsets: 1/1722; bars with a chord: 1/287. These bars come from 15/22 sonatas (K48 43, K98 39, K36 35, K57 34, ...). The same holds for the other 16th cells: [1/16 x4, 1/8] 0/140, [1/32 1/32 1/16 1/8 1/8] 0/85. For contrast: [1/8 x3] 752/2571 = 29.2%, [3/8] 153/521 = 29.4%, [1/4 1/8] 137/588 = 23.3%.",
  "note": "Exact match (v30_cells.py, the miner's bar_cell rule). The single 'chord' is K57 bar 10, pitches (38, 65), a span of 27 semitones. It is a held bass plus the start of a figure (two layers of one staff), not a chord. The true count is therefore 0. The finding is not confined to a few sonatas."
 },
 {
  "claim": "LH chords come in runs, not alone.",
  "reproduced": true,
  "own_value": "3/8: P(C|C) 981/1196 = 82.0%, P(C|S) 218/5386 = 4.0%. Chords standing alone: 84/1202 = 7.0% (per-sonata median 4.6% [0.8, 11.9], n=20). Chords in runs of 3 or more: 1020/1202 = 84.9%. 3/4: P(C|C) 389/546 = 71.2%, P(C|S) 157/967 = 16.2%, alone 76/551 = 13.8%. Pooled: P(C|C) 2440/3140 = 77.7%, P(C|S) 703/14918 = 4.7%, alone 298/3158 = 9.4%.",
  "note": "Exact match (v40_runs.py). Runs are counted over consecutive LH onsets regardless of rests between them. The effect is far larger than any rest artefact could produce."
 },
 {
  "claim": "The bottom of a LH chord is the expert harmonic bass; its top almost never is.",
  "reproduced": true,
  "own_value": "Bottom pc == bass_pc: pooled 2863/3158 = 90.7% (downbeats 1199/1234 = 97.2%). 3/8: 1032/1202 = 85.9% (downbeats 534/552 = 96.7%; per-sonata median 95.5% [84.0, 100]). 3/4: 511/551 = 92.7%. Base rate for a single LH note == bass_pc: 3332/5402 = 61.7% (3/8). Top == bass for non-octave chords: pooled 10/2174 = 0.5%. The non-tautological test (chords whose bottom is NOT the bass, top == bass): pooled 10/295 = 3.4%, 3/8 5/170 = 2.9%.",
  "note": "Numbers match (v51_bass.py, v99_flaws.py). The 0.5% top test is nearly tautological: in 1879 of the 2174 non-octave chords the bottom already is the bass, so the top cannot share its pitch class. The proper test gives 3.4%, and the conclusion still holds. The claim quotes pooled figures only; the target metre 3/8 is lower, at 85.9%. Also, 1053/1202 = 87.6% of 3/8 LH chords have all their pitch classes inside the labelled chord (root_pc + chord_type intervals). About 12% of chords carry a non-chord pitch class, so a chord tone's degree cannot always be read from the label (relevant to the speller)."
 },
 {
  "claim": "The oom-pah-pah (bass then two chords) is essentially absent from 3/8. Three chords on the 8ths, or a chord held through the bar, are the chordal bars, and both are spread across sonatas.",
  "reproduced": false,
  "own_value": "Off-16th LH onsets ignored, 2585 bars: 'S.C.C.' 10 = 0.4% (6/22 sonatas, none with 5 or more); 'C.C.C.' 209 = 8.1% (15/22; 10/22 with 5 or more; top-3 sonatas 78/209 = 37.3%; per-sonata median 4.9% [0, 11.0]); 'C.....' 153 = 5.9% (13/22; only 7/22 with 5 or more; top-3 K97 39, K62 36, K96 24 = 99/153 = 64.7%; per-sonata median 1.1% [0, 7.4]). Dropping bars with an off-16th onset (2523 bars) gives 9 / 207 / 153.",
  "note": "The counts reproduce within 2 bars (v60_patterns.py, v61_pattern_spread.py). The analyst's 9/207/153 over 2585 mixes the two treatments of off-grid onsets, which is harmless. The conclusion fails in part. 'C.C.C.' is spread, but 'C.....' is concentrated: 3 sonatas hold 65% of it and the median sonata has 1.1%. 'In 13/22 sonatas' counts presence, not spread. 'C.....' also means 'no further LH onset', not 'held': only 109/153 = 71.2% of those chords last the whole bar."
 },
 {
  "claim": "In 3/8, octave dyads are concentrated in a few sonatas and come as octave bass lines.",
  "reproduced": true,
  "own_value": "3/8: 334 octave dyads (334/1202 = 27.8% of LH chords) in 17/22 sonatas. Top-5 sonatas: K44 93, K97 88, K96 42, K7 32, K76 19 = 274/334 = 82.0%. In runs of 3 or more consecutive octave dyads: 274/334 = 82.0%; within those runs the bottom pitch moves at 229/253 = 90.5% of steps. Per-sonata octave rate per LH onset: median 1.2% [0.2, 6.7]. 3/4: 133, top-5 = 96.2%, but only 37/133 = 27.8% in runs of 3 or more. Pooled: 844, top-5 = 361/844 = 42.8%, runs of 3 or more 552/844 = 65.4%.",
  "note": "Exact match (v70_octaves.py). The two 82.0% figures are a coincidence of equal counts. The 'octave bass line' reading holds in 3/8: runs move, and the median bottom is MIDI 45. It does not hold in 3/4, where most octaves are isolated. Concentration is a 3/8 fact; pooled, the top-5 share is only 42.8%."
 },
 {
  "claim": "LH chords stay within one octave and triads are always in close position.",
  "reproduced": true,
  "own_value": "Span <= 12: pooled 3116/3158 = 98.7%, 3/8 1193/1202 = 99.3%, 3/4 542/551 = 98.4%. 3-note chords with span > 12: 3/8 0/238, 3/4 2/109, pooled 5/563. True triads (3 distinct pitch classes) within an octave: 3/8 221/221 = 100%, pooled 448/451 = 99.3%.",
  "note": "Match (v80_span_register.py). Definitional caveat: a 3-note chord is not always a triad. 17/238 (3/8) and 112/563 (pooled) 3-note chords hold only 2 pitch classes (an octave with an inner third or fifth). Restricted to real triads, the claim still holds."
 },
 {
  "claim": "Octave dyads sit low, while 3rd/6th dyads sit around middle C.",
  "reproduced": true,
  "own_value": "3/8 lower pitch, median [Q1, Q3] inclusive: octave dyads 45 [41, 48], n=334; 3rd/6th dyads 60 [56, 64], n=467. LH single notes: 58 [51, 64], n=5402. 3/4: octave 45 [41, 50], n=133; 3rd/6th 57 [53, 60], n=218. Pooled: octave 44 [40, 48]; 3rd/6th 59 [55, 63].",
  "note": "Exact match. 3rd/6th dyads sit in the LH's ordinary register (single-note median 58). Octaves sit about 13 semitones lower. The 3rd/6th class includes 3 compound intervals (10ths) in 3/8, which is negligible."
 },
 {
  "claim": "The tones of a LH chord almost always share one written length, so a 'same duration as the line note' field fits about 9 chords in 10.",
  "reproduced": true,
  "own_value": "LH, one release_tick for all tones (max per pitch): 3/8 1110/1202 = 92.3%; 3/4 441/551 = 80.0%; pooled 2817/3158 = 89.2%. The chord overlaps the next LH onset: 3/8 83/1196 = 6.9%; 3/4 108/546 = 19.8%; pooled 323/3140 = 10.3%. LH gates on the 64th or triplet grid: 8092/8092 (3/8), 22056/22056 pooled. Mixed-release 3/8 chords: line (bottom) longest 34, shortest 51, between 7. Chords touched by an overlap_truncated release doubt: 1/1202. RH, for the same field: 3/8 one release only 1110/1743 = 63.7%, overlap with the next RH onset 631/1739 = 36.3%; pooled 3335/5323 = 62.7%; 29/13156 RH gates in 3/8 are off-grid (tuplets).",
  "note": "The LH numbers match exactly (v90_gates.py). Grace notes are dropped and tie chains merged at transcription (tools/corpus/dcml_note_read.py), so gates are notated lengths. The design inference holds for the LH only. RH chords share one length only about 2 times in 3, and over a third ring past the next RH onset. A single shared duration would misrepresent about a third of RH chords. In 3/4 it fits only 80% of LH chords."
 },
 {
  "claim": "In 3/8, cadence arrivals carry a LH chord about half as often as an ordinary downbeat.",
  "reproduced": true,
  "own_value": "3/8: 289 cadence marks; a LH onset at at_tick for 234/289 = 81.0% (unmatched: 30 LH held over, 25 LH silent). Chord at the arrival: 29/234 = 12.4%, against 552/2170 = 25.4% at LH downbeats. Arrivals on the downbeat: 216/234; chord there 28/216 = 13.0%. Sonata-matched expectation (each sonata's own downbeat rate x its arrivals): 55.0 chords expected, 29 observed. By type: PAC 12/129, HC 4/51, IAC 9/42. 3/4: 30/65 = 46.2% against 236/454 = 52.0%. Pooled: 114/655 = 17.4% against 1234/4426 = 27.9%.",
  "note": "Exact match (v95_cadence.py), and the sonata-matched control confirms it, so this is not a sonata-mix artefact. Small numbers: 29 chords. It holds in 3/8 only; in 3/4 arrivals are about as chordal as downbeats. 19% of marks have no LH onset at the arrival and are excluded."
 }
]

===== method_flaws
VERDICT: 10 of the 11 claims reproduce exactly in their numbers. Claim 6 fails in its conclusion ('C.....' is concentrated in 3 sonatas, not spread). The design-relevant flaws are: the near-tautological top==bass test (claim 5), the LH-only scope of the shared-duration claim (claim 10; the RH fits about 2 in 3), and an unsupported RH 'line = top' convention.

CORPUS FACTS (my scripts: C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\adv_chords_x7\, v_common.py plus v01..v99. My first copies sat in scratchpad\verifier\, where another agent overwrote v00_schema.py. Use adv_chords_x7.)
(1) tNoteJunk has 0 rows, so junk exclusion does nothing here.
(2) tNoteDeco is NOT grace notes. It holds melodic decoration for all 63,979 notes. Grace notes are dropped and tie chains merged at transcription (tools/corpus/dcml_note_read.onset_notes), so grace notes and ties cannot contaminate chords. The shortest chord tone in 3/8 is a 16th (106 chords); none is shorter.
(3) Duplicates: 215 zero-length same-pitch duplicates exist (two voices of one staff striking one pitch, cut at the later onset). Counting note rows instead of distinct pitches would invent 10 LH chords in 3/8, 49 pooled and 157 RH. The analyst's distinct-midiNote definition is correct. 317 notes carry overlap_truncated release doubts; they touch 1/1202 LH chords in 3/8.
(4) Metre and grid: the metre-change skip is correct. The 3 skipped movements (K31 2/4, K33 3/8, K51 4/4) are exactly the 3 whose bar/beat do not map to a constant bar length. That leaves 22 movements in 3/8, 9 in 3/4 and 66 in all. In the 66, the slot from beat equals (onset_tick - origin_tick) mod ticks-per-bar (ppq 1440) for every LH onset (0 mismatches). Anacruses are numbered bar 1 with beat > 1, which is consistent.
(5) Upper staff by mean pitch: this rule always picks actuator ordinal 1 (DCML staff 1) in all 69 movements, so it never misidentifies the staff. But a staff is not a hand. In K36 (55%) and K48 (41%), both 3/8, and in K47, K95, K54 and K99 (over 30%), many lower-staff onsets sound above the upper staff's lowest sounding pitch (overall 1355/18124 = 7.5%). These movements hold few LH chords (K36 18, K48 38 of 1202).

CLAIM-SPECIFIC
- Claim 5: the top test is nearly tautological. Proper test: among chords whose bottom is not the bass, top == bass in 10/295 = 3.4% (3/8: 5/170). The claim quotes pooled figures only; in 3/8 the bottom matches the bass in 85.9%, against a 61.7% base rate for single LH notes. 12.4% of 3/8 LH chords contain a pitch class outside the labelled chord (root + chord_type), so a chord tone's degree for the speller (finding 0179) cannot come from the label alone.
- Claim 6: counts depend on how off-16th onsets are handled (10/209/153 vs 9/207/153). 'C.....' is concentrated (K97, K62, K96 hold 65%) and is a held chord in only 71%.
- Claim 8: 3-note chords are not all triads; 17/238 hold only 2 pitch classes.
- Claim 3: its single exception (K57 bar 10, span 27) is a held bass plus a figure, not a chord.

THE STUDY'S DEFINITIONS
- LH line = bottom: supported (bottom == bass 85.9-92.7%, 96.7% on downbeats).
- RH line = top: NOT supported by voice-leading. For RH chords between two single RH notes, prev->tone->next is smoother through the BOTTOM in 350/612 = 57.2% vs the top in 219/612 = 35.8% (3/8; pooled 51.6% vs 42.8%). RH chord bottom == bass 39.5% vs top 19.6%. The design's line-note convention for the right hand needs its own justification.
- 'Same duration' field (claim 10) fits the LH (92.3% in 3/8) but not the RH (63.7%, with 36.3% of RH chords overlapping the next onset).
- Per-sonata spread: LH chord rate in 3/8 has median 16.1% [5.6, 30.2], and the top 5 sonatas hold 55.7%. Several headline rates are carried by a few sonatas (octaves: top 5 hold 82%), and 3/4 rests on 9 movements.
- G3c .note parse: not applicable; no claim reads a .note file.
