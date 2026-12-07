> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== verdicts
[
 {
  "claim": "RH same-onset 'chords' are mostly NOT one-duration chords: members share one release in only 60.8% of RH groups vs 87.8% of LH groups",
  "reproduced": false,
  "own_value": "Raw (>=2 notes, as defined): RH 3334/5480 = 60.8% (3/8 1109/1750 = 63.4%, 3/4 248/429 = 57.8%); LH 2816/3207 = 87.8% (3/8 1109/1212 = 91.5%, 3/4 441/567 = 77.8%). This matches exactly. With unison duplicates removed (>=2 distinct pitches, zero-gate notes dropped): RH 3335/5323 = 62.7% (3/8 1110/1743 = 63.7%); LH 2817/3158 = 89.2% (3/8 1110/1202 = 92.3%). Per-sonata one-release share: RH q1 45.6%, median 70.6%, q3 86.8% (n=58); LH q1 83.0%, median 92.9%, q3 100% (n=62). Score cross-check: same tie-merged notated duration RH 3307/5480 = 60.3%, LH 2822/3207 = 88.0%.",
  "note": "Every number reproduces, but the wording does not. 'Mostly NOT one-duration' is contradicted by the claim's own 60.8%: most RH groups (61-63%, per-sonata median 71%) ARE one-duration chords. An accurate statement is 'about 2 in 5 RH simultaneities are not one-duration chords, against about 1 in 9 in the LH'. The release test itself is sound: release minus onset equals the notated tie-merged duration for 60162/60458 = 99.5% of notes. Scripts: v02_chords_release.py, v07_chords_clean.py, v03_tsv_voices.py, v17_db_vs_score.py."
 },
 {
  "claim": "In the DCML source notation most RH simultaneities are written as separate voices, not one chord; most LH ones are one chord",
  "reproduced": true,
  "own_value": "RH one chord_id 1701/5480 = 31.0%, separate voices 3779/5480 = 69.0%; LH one chord_id 2444/3207 = 76.2%; 3/8: RH 626/1750 = 35.8%, LH 957/1212 = 79.0%; 3/4: RH 41/429 = 9.6%, LH 355/567 = 62.6%. Distinct chord_id and distinct voice give identical counts. The group totals equal the DB's (5480/3207). Per-sonata one-chord share: RH q1 5.4%, median 33.0%, q3 75.5% (n=59); LH q1 54.2%, median 86.4%, q3 100% (n=63).",
  "note": "Exact. The caveat is that this describes how the MuseScore encoder notated the music, not the texture itself. The per-sonata spread is extreme (RH 5% to 76% interquartile), which looks like an editor's habit per sonata. 1630 of the 3779 RH 'separate voice' groups have the same sounding duration in every member, so they are rhythmically one chord written in two voices. 157 of them are unison duplicates: one key, not a simultaneity. Do not read this claim as 'Scarlatti's RH dyads are two melodic voices'. Script: v03_tsv_voices.py."
 },
 {
  "claim": "A struck chord stays within an octave in each hand; wider RH struck chords (mostly tenths) occur almost only while the LH is silent",
  "reproduced": true,
  "own_value": "Span <= 12: RH 3222/3334 = 96.6% (3/8 1062/1109 = 95.8%, 3/4 248/248 = 100%); LH 2799/2816 = 99.4% (3/8 1105/1109 = 99.6%, 3/4 436/441 = 98.9%). p95 is 12 in both hands; median RH 4, LH 8. RH > 12: 112 cases, of which tenths (15/16 semitones) are 80/112 = 71%; 98/112 = 87.5% have the LH sounding nothing. They come from 17 sonatas (K20 16, K5 14, K14 14).",
  "note": "Exact. Unison duplicates cannot affect this claim, because a struck chord needs one release and a duplicate has a zero gate. One interpretive caveat: a wide 'RH' chord with the LH silent may be shared between the hands (the free LH taking the bottom note). That is a staff fact, not proof of a one-hand stretch. Script: v04_span.py."
 },
 {
  "claim": "At onsets where either hand chords, the hands almost never cross or share a key; crossing is confined to a few sonatas",
  "reproduced": true,
  "own_value": "Literal definition: 5552 ticks (brute force), crossing 157, shared 10. With unison duplicates excluded from 'attacks >= 2': 157/5432 = 2.9%, shared 10/5432 = 0.2%; gap p5 3, median 12; 3/8 2/1874, shared 0; 3/4 25/746 = 3.4%. Crossings fall in 8 sonatas: K47 84, K56 37, K99 24, K100 8, K34/K48/K57/K95 1 each. Baseline over all both-sounding ticks: crossing 1971/29367 = 6.7%, shared 153/29367 = 0.5%.",
  "note": "Reproduced. The claimed denominator of 5552 includes 120 ticks whose only 'chord' is a zero-gate unison duplicate; the corrected denominator is 5432. The conclusion is unchanged. Four sonatas hold 153/157 of the crossings. Scripts: v05_gap.py, v05b_gap_variants.py."
 },
 {
  "claim": "Both hands attack a chord at the same onset only rarely, half the sonatas never, and mostly on downbeats",
  "reproduced": true,
  "own_value": "Raw: 491/37891 = 1.3% (3/8 165/13265 = 1.2%, 3/4 109/3534 = 3.1%); 33/66 sonatas have none; on the downbeat 222/491 = 45.2% (3/8 89/165 = 53.9%) against 5291/37891 = 14.0% of all onsets. Clean (no unison duplicates): 434/37891 = 1.1%, 35/66 sonatas none, downbeat 205/434 = 47.2%. Per-sonata rate: q1 0.0%, median 0.0%, q3 2.0%.",
  "note": "Exact, with one wording caveat. 'Mostly on downbeats' is an overstatement pooled across metres: 45% is under half. It holds only in 3/8 (54%). The accurate statement is 'strongly concentrated on downbeats', at about 3.2 times the base rate. 57 of the 491 raw ticks are unison pseudo-chords. Script: v08_both_chord.py."
 },
 {
  "claim": "The final arrival of each half is one note per hand, on the root",
  "reproduced": true,
  "own_value": "(1 RH, 1 LH) 83/134 = 61.9% (3/8 28/44 = 63.6%, 3/4 8/19 = 42.1%); notes on the expert root 281/326 = 86.2% (3/8 96/107 = 89.7%, 3/4 45/58 = 77.6%); LH chords there 30, octaves 25/30. Without the one-bar volta segments: 79/129 = 61.2%, root 269/312 = 86.2%, LH octaves 24/29.",
  "note": "Reproduced, with a segmentation flaw. The backward-jump rule turns the one-bar second ending of the second half into a third 'half' in 7 movements (K8, K18, K19, K49, K52, K56, K92). Their closing cadence is therefore counted twice. K61 has no repeat and is one segment. Four halves have no cadence onset. The conclusion survives the correction. It is a 3/8 fact more than a 3/4 one (42%). Scripts: v10_half_arrival.py, v10b_half_segments.py, v10c_half_arrival_novolta.py."
 },
 {
  "claim": "Scarlatti avoids parallel 5ths/8ves between the outer lines but writes them freely between chord tones",
  "reproduced": true,
  "own_value": "Variant A (consecutive union-timeline ticks, both hands sounding at both) reproduces exactly: 11815 chordal pairs; line-to-line 47 = 0.4% (P8 23, P5 24; 22 sonatas); cross-hand chord-tone without a line parallel 532 = 4.5% (50 sonatas); inside one hand 635 = 5.4% (39 sonatas). But octave doublings dominate: cross-hand 419/532 are octave-only and inside-hand 550/635 are octave-only. Genuine P5s between chord tones: cross-hand 113/11815 = 1.0%, inside-hand 85/11815 = 0.7%. Non-chordal pairs: line-to-line 120/16268 = 0.7% (P8 102, i.e. hands in octaves).",
  "note": "The numbers are exact, but 'freely between chord tones' is mostly one line doubled at the octave and moving as one: 79% of the cross-hand cases and 87% of the in-hand cases. That fits 'a chord is one gesture'; it is not independent parallel voice-leading. True P5s among chord tones are 1-2% of chordal pairs, still about 5 times the 24 line-to-line P5s. Line-to-line parallels are higher in plain texture (0.7%) than in chordal texture (0.4%), so 'avoids' is relative. Script: v11_parallels.py."
 },
 {
  "claim": "Struck chords fall on the eighth-note beats in 3/8, not between them, and come in parallel runs",
  "reproduced": false,
  "own_value": "3/8 RH struck rate: beat 1 283/2260 = 12.5%, beat 2 331/2257 = 14.7%, beat 3 371/2203 = 16.8%; sixteenths 48/1155, 42/1079, 33/1002 = 4.2/3.9/3.3%; 32nds 1/1269 (exact). 3/8 LH beats 1057/5200 = 20.3%. LH chords in runs of 5+: 2231/3207 = 69.6% (exact; per-sonata median 58.2%, q1 0%, q3 87.5%). RH successive chords in a run keeping the interval number (outer span, semitone classes): 1996/2858 = 69.8% (3rds 1189, 6ths 443, 8ves 319), not 1768 = 61.9% (3rds 1104, 6ths 395). Other variants: only the three named classes 1951; dyads only 1876; top-two interval 2005; diatonic number from tNoteDeco.degree 1904; both struck 1777; moving only 1762. None gives 1768.",
  "note": "Two of the three parts are exact. The interval-keep sub-number (61.9%) cannot be reproduced from the stated definition: I get 69.8%, about 8 pp higher, which strengthens the conclusion. The conclusion holds. Separately, 892/11228 of the 3/8 RH onsets lie off the quarter-beat grid (triplets). Rounding to 1/4 beat lumps them into the '32nd' and sixteenth buckets. Scripts: v12_struck_where.py, v13_runs.py, v13b_runs_variants.py, v13c_runs_degree.py."
 },
 {
  "claim": "The DB holds no ornaments or grace notes; in the DCML source, trills sit on single RH notes",
  "reproduced": true,
  "own_value": "tNoteDeco has 63979 rows = tNote's 63979 (per-note melodic description: mel_interval, contour, degree). No ornament relation exists. DB notes match the score's non-grace tie-start notes 1:1 (60458/60458; RH 38351, LH 22107). Source: RH ornaments 703/38351 = 18.3/1000 (trill-type 699, 'ornamentTrill' alone presumably 644), 679 on single notes, 23 on chords, 1 with no member; LH 139/22107 = 6.3/1000. Grace notes RH 229 = 6.0/1000, LH 32 = 1.4/1000. 3/8: RH 314/13164 = 23.9/1000, 297 on single notes.",
  "note": "Reproduced. One minor overcount: the LH 139 includes 33 'Trill:prallprall' spanner rows (24 chord rows plus 9 Spanner-event rows) for only 9-10 distinct spanners. Deduplicated, the LH figure is about 115 (about 5.2/1000). The trill count of 644 depends on whether ornamentShortTrill counts as a trill. Scripts: v14_ornaments_probe.py, v15_ornaments.py, v17_db_vs_score.py."
 },
 {
  "claim": "The proposed line note (RH top, LH bottom) is not supported by melodic proximity",
  "reproduced": true,
  "own_value": "Numerators match: RH top 783, bottom 948; LH bottom 134, top 126. The claimed denominator of 2002 includes 141 unison pseudo-chords (verified: 2002 raw, 141 with one pitch). Clean: RH top 783/1861 = 42.1%, bottom 948/1861 = 50.9%, ties 120 (100 of them top and bottom equidistant); LH top 126/283 = 44.5%, bottom 134/283 = 47.3%. 3/8 RH: top 216/612 = 35.3%, bottom 347/612 = 56.7%. Non-member among struck chords: RH top 846/3334 = 25.4% but bottom 815/3334 = 24.4%; LH top 231/2816 = 8.2%, bottom 122/2816 = 4.3%.",
  "note": "The direction holds: proximity does not favour the RH top note, and the LH is close to even. Two caveats. First, the denominators are inflated by unison duplicates, so each share is about 3 pp low. Second, the non-member statistic does not discriminate: the RH bottom note is a non-member as often as the top (24.4% against 25.4%), because parallel-3rd passing dyads put both notes outside the harmony. In the LH, the bottom note is a chord member more often than the top (4.3% against 8.2% non-member), which mildly supports the LH-bottom line. Proximity to single-note neighbours is itself a weak test of 'line'. Scripts: v16_line_note.py, v13c_runs_degree.py."
 }
]

===== method_flaws
VERDICT: 8 of 10 claims reproduce in substance. Claim 1 fails on its wording: 60.8% one-release means MOST RH groups ARE one-duration chords. Claim 8 fails on one sub-number: the RH interval-keep share is 69.8%, not 61.9%. Most counts match to the unit. Scripts are in C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\xver9\ (common.py = loader, tsv.py = independent DCML reader, v00-v17).

FLAWS FOUND
1. UNISON DUPLICATES COUNTED AS CHORDS (the main flaw). There are 210 notes in the 66 kept movements (215 in all) with release_tick == onset_tick, all flagged tNoteReleaseDoubt 'overlap_truncated'. Every one is a second score voice on the SAME key at the same onset: the MIDI overlap truncates it to a zero gate. The ">=2 notes at one onset" definition counts them as chords: 157 RH and 49 LH pseudo-chord groups (3/4 RH: 42/429 = 10%). Effects:
- Claim 1: clean RH chords 5323, not 5480; one-release share 62.7% / 89.2%.
- Claim 2: inflates 'separate voices'.
- Claim 4: denominator 5552 falls to 5432.
- Claim 5: 491 falls to 434; 35/66 sonatas have none, not 33.
- Claims 8b and 10: denominators inflated.
- Claims 3, 7 and 8a are unaffected, because a struck chord needs one release and a duplicate never 'sounds'.
Fix: define a chord as >=2 DISTINCT pitches among notes with release > onset.

2. tNoteJunk is EMPTY in scarlatti.db (0 rows), so the junk exclusion is a no-op. It is harmless.

3. UPPER STAFF is not misidentified. The higher-mean-pitch actuator is ordinal 1 in 69/69 movements. DB per-actuator counts equal DCML per-staff counts (38351/22107), and every DB note matches a score note by (staff, tick, midi): 60458/60458. However, staff is not hand. Crossing-hand sonatas (K47, K56, K99, K100 hold 153/157 crossings) and wide 'RH' chords with the LH silent (98/112) may be shared between the hands.

4. GATE vs NOTATION. release minus onset equals the tie-merged notated duration for 60162/60458 = 99.5% of notes. The rest are overlap-truncated. So 'one release' is effectively 'one notated duration' and the test is sound. Ties are merged at build time (tools/corpus/dcml_note_read.onset_notes, by staff, voice and pitch), and grace rows are dropped there. Gate equals the next same-hand onset for 90.2% of notes (score legato).

5. TICKS/BEATS are sound. ppq is 1440 everywhere. The beat-to-tick origin is consistent in 5311/5311 bars. Metre changers are K31, K33 and K51 (movements 24, 26, 39), so kept metres are 3/8 22, 4/4 16, 3/4 9, 2/4 9, 12/8 5, 2/2 4, 6/8 1. One caveat: 892/11228 of the 3/8 RH onsets lie off the 1/4-beat grid (triplets), and rounding to 1/4 beat lumps them into the 32nd and sixteenth buckets (claim 8).

6. HALVES. The tScoreMeasure.next backward-jump rule makes the one-bar volta second ending a third 'half' in 7 movements (K8, K18, K19, K49, K52, K56, K92). Their closing cadence is double-counted: 7/134. K61 has no repeat.

7. ORNAMENT SPANNERS. The 'Trill:prallprall' column is counted once per row: 24 chord rows plus 9 Spanner-event rows in the LH, for about 10 distinct spanners. That overcounts LH ornaments by about 24.

8. WORDING vs NUMBERS. Claim 1's 'mostly NOT' contradicts its 60.8%. Claim 5's 'mostly on downbeats' rests on 45.2% pooled, which is under half (54% in 3/8).

9. ENCODING IS NOT TEXTURE (claim 2). chord_id/voice is the MuseScore editor's choice, and the per-sonata RH one-chord share runs q1 5% / median 33% / q3 76%. 1630 of the 3779 RH 'separate voice' groups are rhythmically one chord (identical sounding durations).

10. OCTAVE DOUBLING INSIDE 'PARALLELS' (claim 7). Octave doublings are 419/532 of the cross-hand cases and 550/635 of the in-hand cases. Genuine P5s between chord tones are 1.0% and 0.7% of chordal pairs.

11. UNDERSPECIFIED DEFINITION (claim 8b). 'Interval number' is not defined for 3-4-note chords. No variant tried (outer span, top two, dyads only, diatonic degree, struck only, moving only) gives 1768. The range is 1632-2005 of 2858.

12. NOT APPLICABLE. No claim reads a G3c .note file, so a .note parse error cannot affect any of them.

DESIGN-RELEVANT FACTS FROM THE RE-MEASURE
- Chords are concentrated, not even. Per-sonata clean chord-onset rate: RH q1 3.0% / median 12.2% / q3 27.1% (7/66 sonatas have none); LH 2.9 / 15.5 / 30.6% (3/66 none). The top 5 sonatas carry 24% of each hand's chords.
- Pooled clean chord-onset rate: RH 5323/32277 = 16.5% (3/8 1743/11228 = 15.5%); LH 3158/18124 = 17.4% (3/8 1202/6604 = 18.2%; 3/4 551/1522 = 36.2%).
- Speller (finding 0179): the DCML notes.tsv carries a tpc (spelling) per note head, including each chord tone. Per-tone spelling is therefore recoverable from the source, which supports giving each chord tone its own spelling or degree. tNoteDeco.degree is home-key-relative and per note.
