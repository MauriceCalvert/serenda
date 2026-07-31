## 2026-07-31 (14:44) — Entity model: O1-O5 all closed, E8 retracted, E13-E15 added

Worked through the five open items of the entity-model design (ENT). All five closed.
Two of them refuted a ruling I had put in front of the operator, which is the point of
having measured them before building.

O1 -- E8 RETRACTED. "An instrument change starts a new actuator" produced a movement
with 111 actuators. The exploding files are all ORGAN works and the program changes are
REGISTRATION -- stops drawn on one manual, not a second player. bwv0538_01 cycles Church
Organ / Reed Organ / Bassoon / Flute. Corpus-wide: of 1765 consecutive program-change
transitions on a stream, 777 (44%) are no-ops and 399 (23%) stay inside GM 16-20. After
E9's own mapping collapses organ stops and drops synth patches, only 222 of 988 real
changes alter the instrument -- 102 of 8444 streams, 1.2% -- and the survivors are
organ->ocarina, organ->recorder, piano->tuba. The rule bought 1.2% and it was noise.
Instrument is now read ONCE at the movement's start; later changes go with the
transport. Actuator identity is E6 alone; the composable 2-4 slice stays at 833.

O2 -- CLOSED, no model change. tFile.work stays NOT NULL. The 50 unidentified files are
four unrelated groups: 8 files / 15,923 notes are CATALOGUE GAPS (BWV 541, 545, 706, 897
-- finding #0219; exactly 6 numbers are absent from BWV 1-1128 and two of those are not
real gaps); 2 files / 53,874 notes are redundant anthologies (WTC Book 1 and the 3-part
Sinfonias in ONE file each -- and every constituent work is already encoded
individually); 8 are Anna Magdalena Notebook filename-parse misses; ~32 files / 109,239
notes are not Bach at all (J.C. Bach sonatas, Op.16/17, Handel, Beethoven Op.129).

E4 CORRECTED as a side effect. It was stated as measured fact -- "0 of 1595 files span
more than one work" -- which is true and misleading: the measurement ran over files that
already had encodings, and anthologies were refused before it. E4 is a LOADER POLICY, not
an observation. Same class of error as E8.

O3 -- CLOSED. The MIDI file entity is tFile; tSource is retired. The original reason died
with E12, but three replaced it: E12 puts the reading label on the file so the word is
wanted as an attribute (tFile.source = 'altnickol'); in Bach scholarship a source is a
manuscript, not a 1997 MIDI; and the churn is 39 occurrences, all inside
src/corpus/tools/canonical/. The first count of 47 files was substring noise from
SubjectSource / subject_source -- which is itself the argument.

O4 -- CLOSED as E13. The premise was wrong: metre, key and tempo are neither one question
nor file facts. TEMPO IS DROPPED ENTIRELY (operator: "tempo is really a personal,
performance thing") -- 111,497 events, 59/file, 736 distinct values in one file, changing
inside 82% of movements, with 988 instants where two tracks state different tempi at
once. METRE changes and is modelled: 89 of 1226 movements after excluding malformed
events. KEY does not: 23 of the 29 apparent changes involve C major, a sequencer reset.
The catalogue is CANONICAL for key and metre (operator ruling) but cannot serve yet --
time_sig covers 33.2% of works, only 190 movement records join a corpus movement, just 24
carry a time_sig (2%), and the values are AGGREGATES as the catalogue's own header warns
(29 of 38 work-level time_sig strings hold more than one metre). So: interim -- catalogue
where it speaks, MIDI elsewhere, tMovement.metre_authority records which.

Finding #0220 filed: 294 numerator-1 time signatures (1/4, 1/8, 1/16) over 128 sources,
poisoning 74 of 1226 movements' canonical metre. Cause NOT established -- 128 distinct
sources points at the files, but a denominator mis-parse would look identical; the
finding names one small file to re-read to settle it.

todo.md: the kern-derived key+metre lookup, scoped honestly. The collections the
catalogue already cites cover 166 of 1226 movements (14%) and include NO suite, partita,
lute or organ work. Mining what is cited takes coverage from 2% to 14% and stops.

E14 -- tEncoding. Keep the verdict, drop the workings. Its 8 quality metrics are read by
nothing outside the build and its own three tests: inputs to one decision, frozen into
columns forever. Selection had a job in 406 of 1233 movements and the metrics decided 372
of them. The verdict survives as tMovement.preferred + preference_reason, and it cannot be
cheapened to a per-file rule -- the bwv* family wins 238 and the named family 125, so
"always trust collection X" would be wrong 31% of the time.

O5 -- CLOSED as E15. Title precedence is catalogue -> track name -> filename. Coverage of
1226 movements: filename 823, track-0 <...> title 288, catalogue 184, none-of-the-three
147. The filename ranks LAST because it is the only source making no checkable claim, and
it caused #0217. The track name outranks it because it states its own BWV and ordinal --
238 of 288 corroborate the movement they sit on.

E2 CORRECTED, and this is the one that mattered. Its first form keyed `ordinal` to the
FILE. That is degenerate: 1585 of 1595 files hold exactly one movement, so nearly every
ordinal would be 1 and a suite's movement order would be destroyed -- BWV 807's Bourree I
and its Gigue both "movement 1". Ordinal is the movement's position in the WORK. UNIQUE
(file, ordinal) still holds, two files of one work may each carry a movement 6, and that
repairs E11's keying: a catalogue record 807/6 titles every file's movement 6.

CHECKS  validate.py OK (213 findings); lawcheck clean on the design doc; all three SVGs
parse. No code changed, no DB touched.
