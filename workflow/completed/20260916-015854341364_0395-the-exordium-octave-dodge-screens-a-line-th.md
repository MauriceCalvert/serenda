## 2026-09-16 (01:58) — #0395: the exordium octave dodge screens a line that leaves MIDI instead of pricing it

duetto G/1005 crashed instead of composing. Traced it before changing anything, which
the finding had never done for this seed.

WHICH EVENT. data/exordia/standard_exposition.yaml has three events: subject (voice 0,
onset 0), answer (voice 1, at subject_end) and counter_subject_with_answer (voice 0, at
subject_end). dodge_octave calls _find_safe_octave only on an event that OVERLAPS another
voice's rendered notes, so the subject (nothing has sounded) and the answer (its onset is
exactly the subject's end, so no note overlaps) are never dodged. The counter-subject
sounds against the answer and is the only event ever dodged.

WHICH OCTAVE. That event is on voice 0, which already holds an octave, so choose_octave
returns it unchanged -- the subject's octave 4 from the brief. _find_safe_octave walks
default + direction * offset for offsets 0..3, so it prices 4, 5, 3, 6, 2, 7, 1 and exits
early only on a penalty of exactly 0.0. Octave 7 is the eleventh of twelve evaluations.

WHICH LINE. counter_subject_with_answer is CS1 transported by the answer's per-note shift.
The drawn row prize_C_15_23 has cs_pitch_levels [0, 6, 9, 12] -- twelve diatonic steps
before any shift -- and the shift moves its opening degree 3 to 6, which is exactly the
"opening=(6, oct 7)" the assert names. That line at octave 7 leaves MIDI 127.

WHY NOTHING SCREENED IT. dodge_octave passes band_is_hard=is_own_body, and a duetto is one
harpsichord body, so the hard-band filter is off and every octave is PRICED through the
STRICT converter. The inconsistency is inside one module family: _least_breach_octave,
_pick_voice_octave and _octaves_in_band all sweep octaves through the SCREENING
degrees_to_midi_or_none and skip a non-viable one. _find_safe_octave was the only sweep
that did not.

FIX (L003). _score_octave_penalty converts through the screening variant and returns None
for an octave whose line leaves MIDI; _find_safe_octave skips those, and refuses naming the
seat when nothing in the sweep can sound. Not a fallback: it removes candidates, never adds
one.

RESULT. All four predictions held. P1, the important one: ten duetto G seeds composed on the
branch and on master content are byte-identical, 12 of 12 files by md5, with seed 1005 the
only addition. That REFUTES the finding's own worry that screening would change chosen
octaves -- a MIDI-leaving octave never produced a seat, it aborted the compose, so nothing
that sounds today could have depended on one. 1005 now composes, 49 bars, 0 errors.

Also learned: my first must-reject fixtures used pitch level 40 from degree 1, which breaks
the degree/pitch-level agreement both converters assert -- only the MIDI range screens -- so
they failed on the invariant without ever reaching the screen. Multiples of 7 fix it.

Also confirmed in passing: #0377's Task 1 works on a refusal path it was not built for. This
seed now writes its .brief and .trace, which is how the plan and the drawn row were readable
without a debugger. #0395's claim that a failed seed writes neither is corrected in place.
