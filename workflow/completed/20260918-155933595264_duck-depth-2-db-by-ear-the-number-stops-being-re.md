## 2026-09-18 (15:59) — Duck depth 2 dB by ear; the number stops being restated in prose

Operator 2026-09-18: "great but 3db is a bit too much. make it 2".

`data/humanisation/balance.yaml` duck_depth_db: 3.0 -> 2.0. One key; nothing else in the engine
moved. Its comment now records WHY this number is different in kind from the ones before it: every
earlier value was judged through a render that carried no ride at all (#0482, #0484), so 2.0 is the
first duck depth he has actually HEARD. 3.0 came from the 2026-09-15 flute+harpsichord A/B and
-5.0 before it was never auditioned anywhere.

DE-DUPLICATED THE NUMBER, the lesson of this whole session. Six keyboard consort YAMLs, the
consorts readme, consort_hand_binding.md and render_mix.md all restated "3 dB" in prose beside the
data that holds it -- exactly the drift that had -3.0 written in eight places when the seat moved
an hour earlier. They now name the house depth instead of quoting it. The tests do the same:
consort_duck_exemption_test and consort_mix_test read `load_house_balance().duck_depth_db` rather
than pinning 3.0, matching what the stereo-rule tests already do for the seats. An ear-tuned dB
value restated in a test only breaks when the ear changes, which is not a defect.

CONFIRMED, as predicted. CC7 127/101 (round(127 * 10**(-2/20)) = 101), plateaus held. Isolated
per-hand audio against the same render with no envelope acting: right hand +0.00 dB across bars
1-10, -1.99 dB across 11-14, +0.00 after; left hand -1.99 dB throughout except 11-14 at +0.00.
Exact complements. toccata_prelude G/4, 21 bars, 297 notes, 0 errors.

DELIVERED `d:\downloads\serenda\duck_2db`, flac + .human.mid.

202 targeted tests pass, validate 449. Nothing committed. Still owed before a commit: his ear on
flute_harpsichord, whose hands now derive -6.0/-6.0 instead of -6.0/-9.0.
