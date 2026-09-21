## 2026-09-21 (21:09) — #0476 closed: one beat authority, and 3/8's beaming did move

Finished the WIP a killed session left on s/f0415-spun. The WIP was SOUND in direction and
WRONG in three places; none of it was thrown away.

SOUND: retiring output.rhythm_split's private `is_compound` (which read "/8 with a numerator
divisible by three" and so made a 3/8 bar ONE dotted-quarter beat) and settling 3/8 as SIMPLE
TRIPLE on the notation convention, which is what theory.metre.is_compound_metre, theory.metre_beats
and analysis.io.ornament_collapse already said. rhythm_split was the only dissenter. The 3/8 split
rows it added -- a quarter kept whole on beats 1-2, and attacked only, the quarter syncopating from
beat 2 -- are 3/4's rows halved, the way 3/2's are already 3/4's doubled.

WRONG, and fixed here:

1. It removed the private PREDICATE but restated the FORMULA -- `Fraction(3 if compound else 1,
   den)`, verbatim theory.metre.beat_length. That leaves the same decision in two homes, which is
   the fault the finding is about (A007, L017). rhythm_split.beat_length now DELEGATES and keeps
   only its own A003 refusal for a metre with no split table.

2. It claimed "BEAMING is unaffected and always was", in the docstring and in notation_output.md.
   FALSE. output.beam_units takes its beat from rhythm_split, and _joins lets a beam bridge an
   internal rest only WITHIN one beat -- so 3/8's rest-bridge narrows from the whole bar to one
   eighth. The beam TABLES are untouched and a 3/8 bar still beams as one group; it is the bridge
   that moves, and it moves to exactly 3/4's behaviour halved. Both documents now say so and
   tests/notation_stems_beams_test.py::Check38BeamsAsSimpleTriple pins both sides.

3. Its docstring carried a corpus census I could not reproduce. Re-read from canonical.db: the
   two headline figures are right (3/8 116,406 of 127,047 notes at most an eighth, 0.916, against
   6/8's 71,668 of 79,320, 0.904 -- the same profile to within a percentage point, so note length
   cannot separate the two and the CONVENTION decides), but "116,410" is four off and neither
   "spans the whole bar or more" figure reproduces at all. Restated to what the DB says, and the
   census moved out of a function docstring into the finding.

FOUND while checking, and deliberately NOT changed: theory.tempo_notation.metronome_unit carries
the same den==8 and num%3==0 test and groups 3/8 with the compound metres. That is CORRECT. It
answers the FELT beat -- 3/8 is conducted one-in-a-bar -- and the operator's ear set it twice
(dotted-quarter 56 "brisk" 2026-08-25; the 6/8 / 9/8 "half speed" refusal that re-anchored every
compound metre on 3/8's pace, 2026-09-17). planner.tempo dispatches on it and two test modules pin
3/8 as that anchor. The two layers disagree about 3/8 because they are not asking the same
question, and metronome_unit's docstring now says so rather than inviting the next session to
"fix" an ear-approved reading.

CROSS-CHECK, two live-genre pieces, read, no dance composed. prelude Bb/1 IS a 3/8 piece and is
the only seed that exercises the changed metre: 29 bars, 252 notes, 0 errors, 2 warnings, and its
.note is byte-identical (md5) to the same seed on the merge-base engine -- rhythm_split is imported
only by src/output/*, so the sounding surface cannot move. With the surface thus held fixed the
engraved .ly changes exactly as predicted: dotted eighths 5 -> 0, ties 3 -> 8, the beats-1-2 quarter
(10) and the whole-bar dotted quarter (3) both preserved. toccata_prelude G/1, the genre whose data
file the ruling's first half edits, composes 4/4 with 3/8 still excluded: 29 bars, 543 notes, 0
errors, 1 warning. Bob was not consulted and should not be: the notes did not move, only their
spelling, and he reads notes.

Also corrected because they stated the refuted premise: theory.metre.is_compound_metre's own
docstring called 3/8 "a single beat" while returning False for it, and cadences.md S7 listed 3/8
under "(compound)". Two pre-existing L028 false positives surfaced by linting those two files
explicitly (a numerator's divisibility is a count, not clock arithmetic) carry the standard trailing
justification, matching the one already on has_half_bar in the same file.

#0415 is LEFT OPEN and untouched except for one correction: its "READY FOR CODE" banner sat above
the very measurement that refutes the ruling it advertises. The banner now says the line is spent
and points at the measurement. The finding's premise stands; what it needs is a fresh ruling.
