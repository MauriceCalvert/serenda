> Historical record (G3d input study, 2026-10-09): the corpus measurements stand. The `Note.chord` field it discusses was not built: G3d marks a grip tone with `Note.grip` on co-onset Notes of one voice (src/common/domain_note.py); the built design is `../design.md`.

===== verdicts
[
 {
  "claim": "In 3/8, 15.5% of right-hand onsets are chords; per sonata the rate varies widely",
  "reproduced": true,
  "own_value": "3/8: 1743/11228 = 15.5%; per-sonata median 10.8% [Q1 2.9%, Q3 20.3%], range 0-36.5%, n=22. 3/4: 387/3280 = 11.8% (median 4.4% [3.2, 13.2], n=9). All metres: 5323/32277 = 16.5% (median 12.2% [3.1, 26.7], n=66). Staff-not-hand filter (drop upper-staff onsets inside lower-staff silences of 4+ bars), 3/8: 1205/9948 = 12.1% (median 9.0% [2.9, 13.5]).",
  "note": "The number reproduces exactly under the stated definition (c01_rate.py). Two problems. (1) The dropped 3/8 movement is K33, whose tMovement.ID is 26, so 'K26' in the claim is mislabelled; K26 is not in the corpus. (2) The actuator is a notated STAFF, not a hand. 538 of the 1743 chords (30.9%) fall where the lower staff has been silent for 4+ bars. There 538/1280 = 42% of upper-staff onsets are 'chords', against 12.1% elsewhere. Those are largely two-hand or two-voice verticals (see method_flaws), so the 15.5% overstates a hand's chord rate (c13_staff_not_hand.py, c14_hand_safe_rate.py)."
 },
 {
  "claim": "About 64% of 3/8 RH chords are one gesture (all notes release together); the rest are two notated voices starting together, mostly with the lower staff silent",
  "reproduced": true,
  "own_value": "3/8: shared release 1110/1743 = 63.7%; unequal with lower staff silent 504/1743 = 28.9%; unequal with lower staff sounding 129/1743 = 7.4%. Gesture chords 1110/11228 = 9.9% of RH onsets, per-sonata median 6.6% [1.4, 11.1], range 0-32.4%. 3/4: 248/387 = 64.1% shared. All metres: 3335/5323 = 62.7% shared.",
  "note": "Exact match (c02_release.py). The interpretation is, if anything, too mild. 397/504 = 78.8% of the unequal-and-lower-silent chords sit inside lower-staff silences of 4+ bars (K21 164, K7 90, K6 68). In those passages an 8th-note voice runs against triplet 16ths, and in K6 bar 13 the 8th voice leaps across the figure (65, 77, 67, 79). That is a crossing hand, or the left hand written on the treble staff, not one hand's chord. In unequal chords the SHORTER note continues the neighbouring line: 421/530 against the previous single note, 573/624 against the next (c02b_unequal_shape.py, c12b_line_note_split.py, c13b_silent_passages.py)."
 },
 {
  "claim": "In 3/8, RH chords sit on the 8th-note grid; off-8th 16ths are almost never chorded",
  "reproduced": true,
  "own_value": "3/8: downbeat 568, other 8th 1049, so 1617/1743 = 92.8%. Chord rate on the 8th grid 1617/6701 = 24.1% (downbeat 568/2260 = 25.1%, other 8th 1049/4441 = 23.6%). Off-8th 16ths 125/3216 = 3.9%; finer 1/1311. 3/4 for contrast: quarter grid 262/387 = 67.7%; 8th grid 348/387 = 89.9%.",
  "note": "Exact match. Position was computed from onset_tick mod 2160 and agrees with tNote.beat on every 3/8 RH onset (0 mismatches). Triplet 16ths (240 ticks) fall in the 'finer' bucket (c03_metric_ioi.py)."
 },
 {
  "claim": "In 3/8, RH chords fall on 8th-length line notes, while single notes are mostly 16ths",
  "reproduced": true,
  "own_value": "3/8: chords with an 8th IOI 915/1739 = 52.6% against singles 1864/9467 = 19.7%. Median IOI 720 ticks for chords, 360 for singles. Chord rate on 16th-IOI groups 436/5702 = 7.6%, on 8th-IOI groups 915/2779 = 32.9%. Top-note gate is 720 for 1141/1743 = 65.5% of chords against 1905/9485 = 20.1% of singles.",
  "note": "Exact match (c03_metric_ioi.py). Caveat: 436 chords have a 16th IOI, mostly the unequal two-voice kind, where the 16th voice is the moving line. The IOI describes the onset stream, not the top note's length."
 },
 {
  "claim": "92% of 3/8 RH chords are dyads, and three quarters of the dyads are 3rds or 6ths",
  "reproduced": true,
  "own_value": "3/8: dyads 1603/1743 = 92.0% (triads 95, 4-note 45). Of the dyads: 3rd 768 = 47.9% (697 simple, 71 compound), 6th 417 = 26.0%, octave 172 = 10.7%; 3rd+6th 1185/1603 = 73.9%. 3/4: dyads 367/387 = 94.8%, 3rd 48.8%, 6th 30.8%, octave 5.2%. All metres: 4805/5323 = 90.3%, 3rd 52.2%, 6th 20.7%, octave 11.6%.",
  "note": "Exact match (c05_size_interval.py). For context, the 3/8 LEFT hand: 1202/6604 = 18.2% chords, octave dyads 334/1202 = 27.8%, 3rd/6th dyads 467/1202 = 38.9%, 3-note chords 238/1202 = 19.8%."
 },
 {
  "claim": "In 3/8, both notes of a RH dyad are members of the experts' chord label 82% of the time",
  "reproduced": true,
  "own_value": "With changes: 1312/1603 = 81.8%. Strict: 1226/1603 = 76.5%. Neither note a member: 162/1603 = 10.1% with changes, 210 = 13.1% strict. Top a member 1367/1603 = 85.3%; lower note a member given the top is one 1312/1367 = 96.0%. Baseline: single RH notes are members 7306/9485 = 77.0%. 3/4: 269/367 = 73.3%. All metres: 3809/4805 = 79.3%.",
  "note": "My own DCML parser (dcml.py; root agrees with root_pc on 12270/12283 = 99.9%) gives exactly the claimed counts (c06_harmony.py). Caveat: a dyad note's membership is only about 9 points above an ordinary line note's 77%. The informative fact is the conditional one: when the top is a chord tone, the added note is one 96% of the time. The 10% where neither note is a member are passing parallel 3rds/6ths, which a chord-member rule would forbid."
 },
 {
  "claim": "In 3/8, the added tone of a 3rd or 6th dyad is the diatonic 3rd or 6th below the top in the local key",
  "reproduced": true,
  "own_value": "Local key: simple 3rds 599/697 = 85.9%, simple 6ths 347/416 = 83.4%, compound 3rds 60/71. Tonicised key (the label's /X applied key): 3rds 666/697 = 95.6%, 6ths 403/416 = 96.9%. 3/4 local: 163/174 = 93.7%, 102/112 = 91.1%.",
  "note": "Exact match (c07_rule_fit.py), but the test is close to circular. For a simple 3-4 or 8-9 semitone dyad, 'bottom is scale step minus 2 (or minus 5)' just restates 'both notes are diatonic in the local key'. It does not test a choice. Most misses are chromatic notes of applied chords (55 3rds have the top itself off the local scale). In the tonicised key the rule holds about 96%. For the speller (finding 0179): a chord tone's degree is the line degree minus 2 or minus 5 in the TONICISED key about 96% of the time, so the remaining 3-4% need their own degree or inflection."
 },
 {
  "claim": "RH chords are a passage-level texture: a bar with chords is usually followed by another",
  "reproduced": true,
  "own_value": "3/8: P(chord bar | previous bar chorded) 574/781 = 73.5%; P(chord bar | previous bar not) 202/1724 = 11.7%. Same chord slots in restated pairs: 135/179 = 75.4% when the previous bar has chords; 135/153 = 88.2% when both do; 135/193 = 69.9% when either does. Within-movement null: 48.5% and 23.0%. 3/4: 129/173 = 74.6% against 46/299 = 15.4%.",
  "note": "Exact match (c08_persistence.py, which uses analysis.keyboard_texture.classify). The 179 denominator is restated pairs whose PREVIOUS bar has chords; the claim does not say so. Adversarial check (c08b_persistence_null.py): applying each movement's own chord-bar rate predicts only 48.5% and 23.0%. So the clustering is real, not an artefact of a few chord-heavy sonatas."
 },
 {
  "claim": "Parallel-third runs in 3/8 move by step, with both voices going the same way",
  "reproduced": true,
  "own_value": "3/8: 354 3rd-to-3rd pairs. Top moves 1-2 semitones 297/354 = 83.9%; same nonzero direction 309/354 = 87.3% (38 pairs have both voices static; counting static as same gives 347/354 = 98.0%). Chords in runs of 2+: 1129/1743 = 64.8%; 614 isolated chords. 6th-to-6th: top steps 125/207 = 60.4%, same sign 207/207. 3/4 3rds: steps 83/87 = 95.4%.",
  "note": "Exact match (c09_runs.py). 'Same direction' here means a strict nonzero sign; both-static pairs count as not same."
 },
 {
  "claim": "Phrase position barely changes the chord rate in 3/8",
  "reproduced": true,
  "own_value": "3/8: approach 258/1537 = 16.8%; arrival 151/1046 = 14.4%; first bar 242/1479 = 16.4%; elsewhere 1177/7643 = 15.4% (claim: 1174/7636). Onset exactly at the cadence mark 52/274 = 19.0%. First FULL bar 258/1513 = 17.1%. 3/4: 14.3% / 13.9% / 9.5% / 11.4%.",
  "note": "Matches except 'elsewhere', which is off by 7 onsets and 3 chords, an immaterial difference (c10_phrase.py). Caveat: 47/342 phrase-start marks fall off the downbeat, so the claim's 'first bar' is sometimes the upbeat bar. Using the first full bar does not change the conclusion. These are pooled rates, and per-sonata heterogeneity is large."
 },
 {
  "claim": "In 3/8, chords are concentrated in a few sonatas",
  "reproduced": true,
  "own_value": "Top 4: K96 273, K7 248, K21 202, K97 198, together 921/1743 = 52.8%. 5/22 sonatas under 2% (K2 0, K32 0, K94 0, K36 0.5%, K68 1.4%). Octave doublings 227/1743 = 13.0%, 113 of them in K96. 3/4 is more concentrated still: K87 138, K92 100, K27 60, K8 35 = 333/387 = 86.0%. All metres top 4: 1111/5323 = 20.9%.",
  "note": "Exact match (c01_rate.py). Caveat from the staff-not-hand problem: 162 of K21's 202 chords and 122 of K7's 248 sit inside lower-staff silences of 4+ bars. A large part of the concentration is two-voice, likely two-hand, texture in those sonatas, not single-hand chords (c13b_silent_passages.py)."
 }
]

===== method_flaws
All 11 claims reproduce numerically, 10 of them exactly. The only difference is 'elsewhere' in claim 10: 1177/7643 against the claimed 1174/7636, which is immaterial. Scripts are in C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9\f8a10977-010e-4be9-a5bd-b9e7e24c0934\scratchpad\advver_chords\. The shared reader is vc.py and the label parser is dcml.py; c01-c14 are per claim, a01-a07 are data probes. The flaws are in what the numbers mean:

1. STAFF IS NOT HAND (major). Each actuator is a notated staff. Mean pitch picks the upper staff correctly (ordinal 1 in all 69 movements), but no reader can pick the hand from it. In 3/8, 538/1743 = 30.9% of upper-staff 'chords' sit inside lower-staff silences of 4+ bars. There 42% of upper-staff onsets are chords (538/1280), against 12.1% elsewhere. Concrete passages:
   - K6 bar 13: an 8th voice leaps across a triplet figure (65, 77, 67, 79). That is a crossing hand.
   - K17 bar 36 and K21 bars 35-43: an 8th voice under or over triplet 16ths while the lower staff rests. That is likely the left hand on the treble staff.
   - 162/202 of K21's chords and 122/248 of K7's are in such stretches.
   Excluding them gives a hand-safe chord rate of 1205/9948 = 12.1% (per-sonata median 9.0% [2.9, 13.5]) and a gesture (shared-release) rate of 969/9948 = 9.7%. The design target for a right-hand chord should be about 10%, not 15.5%.

2. 'LINE = TOP NOTE' IS A CONVENTION, NOT A FINDING.
   - In unequal-release chords (36%), the shorter note continues the neighbouring single-note line: 421/530 against the previous note, 573/624 against the next. That shorter note is the BOTTOM 56-61% of the time.
   - In shared-release chords flanked by single notes, nearness to the neighbour is a coin toss (top 136/291 against bottom 150/291).
   - Inside parallel runs both voices move together (98% same sign), so 'top = line' is harmless there.
   - For the proposed Note.chord field this means unequal-release chords are NOT chords. They are two voices or two hands and must stay out of the model, as the operator's 'one gesture' rule says.

3. Claim 7 is close to circular. For a simple 3rd or 6th it only says both notes are diatonic in the local key. The real lever is the key: tonicised (applied) key 95.6% and 96.9%, against local 85.9% and 83.4%.

4. Claim 8's 135/179 is conditioned on 'previous bar has chords'; the claim does not say so. A within-movement null model (48.5% and 23.0%) confirms the clustering is genuine.

5. Mislabel in claim 1: the dropped 3/8 movement is K33, whose tMovement.ID is 26, so 'K26' is wrong. K33 switches between 3/8 and 4/4 at ticks 17280-51120. K31 (2/4) and K51 (4/4) are also dropped from the all-metres pool.

6. Rates are pooled onset counts dominated by a few sonatas: 3/8 top 4 = 52.8%, 3/4 top 4 = 86%. Per-sonata medians run 4-7 points below the pooled rates.

Checked and clean:
- tNoteJunk has 0 rows, so the junk join is a no-op.
- All 215 zero-gate notes are same-pitch duplicates of a sounding note, so the DISTINCT-pitch rule excludes them.
- No note with a gate under 180 ticks sits in a multi-pitch onset, so no grace notes are counted as chord partners.
- tNoteDeco covers all 63979 notes as melodic decoration; it is not a grace-note table.
- ppq is 1440 everywhere, so a 3/8 bar is 2160 ticks. The tick-derived beat equals tNote.beat for every 3/8 RH onset.
- K62's single 8640-tick measure stays on the 2160 grid.
- Notes are folded (max bar = measure count), so repeats are not double-counted.
- tScoreChord.seq is always 0.
- No claim reads .note, so no G3c parse issue applies.

Process note: I first wrote my schema probe into scratchpad\verifier\v00_schema.py, which another agent was using. That agent has since rewritten the file. All my scripts live in advver_chords\.
