## 2026-09-21 (23:09) — #0416 closes into #0417: the close's TREBLE half is outside Bach's whole range

Drained #0416 and #0417 together -- they were batched because both scoped to
`planner.cadence_planner_octaves`. Neither root is there any more, and the measurements say so.

#0416 CLOSED `superseded` into #0417. Its scope (the MEDIAL stamp's soprano seat) has no live
defect. Only the invention stamps an interior cadence at all -- sinfonia, duetto, prelude and
toccata_prelude are `continuous_flow: true` -- and over 48 interior stamps in 24 inventions the
deterministic +11 occurs 0 times, the leap rate at the joint is 4.2% against Bach's own 9.1% at a
four-bar phrase barline, and the stamp's first note is inside the BODY's own script window in 39
of 48. The +11-in-77-of-80 mechanism needs a GAIT body on GAIT_MELODY_TARGET_MIDI, and no live
genre has one. No dance was composed (shelved); none was needed.

#0417 stays OPEN, and its scope is corrected off `_bass_octave_seating` (which is done) onto
`cadence.final_seat` / `cadence_gesture_render`. The ruling says the WHOLE ending is written in
the register the piece has been living in. Only the bass half had ever been measured.

Asked Bach the mirror question for the first time (`probe_close_floor.py` gained
`--voice upper|lower`; the lower default reproduces every recorded number byte-for-byte). Upper
voice, n=77: `over_ceiling` median -5, max +4, above the body's ceiling in 1 of 77; seam into the
close median 0, range -10..+19, and NO octave drop at all. Stricter than the bass, where the
floor breaks in 10 of 76.

Ours, 36 finals over five live genres: the upper voice rises an octave or more into the close in
9 (25%) against his 2 of 77 (2.6%), and prelude C/1000 goes E4 -> F6, +25 semitones, past his
maximum of +19 -- error-clean, 0 errors 0 warnings.

Two things that change what the next session does:

1. #0407's CLIMB symptom finally has a live repro -- prelude C/1000 bars 20->21, where the
   close's LOWER voice enters on D4 two semitones under where the body's UPPER voice just was.
   #0417 recorded that it had none, and makes it a required test case.
2. #0417's own last fix produced it. The bass floor left prelude C/1000 exactly one legal seat
   (`legal [-12, 0]`, `floored [0]`); the gesture seats as one rigid body by whole octaves, so
   that octave lift took the treble seam from +13 to +25. Curing the drop and leaving the climb
   is the failure this finding declares in its own words.

Refuted on the way, recorded in both findings so nothing is re-derived: re-seating a stamp on the
register script (the script is a 14-15 semitone PERMISSION, not a position -- the body misses its
own target by a median +4 before an interior stamp and -3 before the final, so it would worsen
the interior seam by about ten semitones), and having the stamp read the realised body
(`_render_cadences` runs before `_render_episodes` by design, so the notes do not exist yet and
reversing it is circular).

No src/ change, so no composed piece moved and there is nothing to audition. Two .note files
state the defect for a blind read: output/f0416_prelC1000/prelude_C_1000.note (bars 20->21) and
output/f0416_dm1001/invention_Dm_1001.note (bars 35->36).

Gates: lawcheck exit 0 on both touched modules, validate.py exit 0 (489 findings), cleanup.py
exit 0, tests/final_seat_test.py 15 passed. probe_cadence_seam_register.py is 80 statements
against the M008 cap of 80, measured directly.
