## 2026-09-19 (14:42) — Why no bite: 531 of 1003 notes are shorter than the bow takes to speak

Operator on the calibrated Philharmonia render: *"still poor. the attack is volume only, no bow
bite, still a bit electronic"*.

**The measurement that explains it, and it is not about samples.** A real bowed note takes
100-300 ms to speak -- measured on these takes, 10 ms to 300 ms of rise before the body, with
the bow's noise living IN that rise (+19 to +22 dB over the body in the 40 ms from the sound's
first crossing). This piece plays its notes for a **median of 104 ms**. So **531 of its 1003
notes are played shorter than the rise of the recording they play**: the instrument never
arrives, and what is left of it is an amplitude ramp. That is the "volume only, no bow bite",
and no sample set fixes it, because no cellist bites in 96 ms either.

**Two attempts, both measured, both reported rather than kept.** Starting each region where the
note has fully spoken gives an even, biteless onset (what he judged). Starting it where the
sound first leaves the room floor keeps the bite but not an instrument -- these takes rise over
anything from 10 to 300 ms, so the same 100 ms window catches a different part of a different
shape on every key, and corrections ran past 20 dB. A fixed 80 ms pre-roll before the body is
the measured knee between them (+7 dB of bite for 1.7 dB of spread, over 80 takes at five
pre-rolls), and it is what the patch now uses.

**The knob that actually reconciles them is the FILL, not the samples.** At `staccato: 0.38` a
sixteenth here sounds 96 ms of its 254. At 0.85 it sounds 215 ms -- enough for the bow to grip
and the note to arrive -- and 3 notes of 1003 are left short instead of 531. That 0.38 was the
operator's ear twice over, but on patches whose samples had no attack to cut off and a looped
body to hide.

**HARD STOP taken here.** The rendered-attack metric moved opposite to the sample measurements
twice (it reads the envelope's crest, not the note's start, once notes are long), so it cannot
steer this. Two candidates are delivered instead, identical but for the fills, for the ear that
can tell:

- `d:\downloads\serenda\cello_AB\A_short_strokes\` -- fills as approved (0.38), median note
  104 ms, note-to-note level jump 4.1 dB.
- `d:\downloads\serenda\cello_AB\B_detache\` -- fills raised (staccato 0.85, non_legato 0.90),
  median note 231 ms, jump 3.6 dB.

Both on the same patch, same notes, same certificate (A4 415.44, fits 0.02-0.03 cents).
