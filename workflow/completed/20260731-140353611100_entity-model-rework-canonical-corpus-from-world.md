## 2026-07-31 (14:03) — Entity model rework: canonical corpus from world entities, 14 tables to 7

Operator-driven rework of the corpus schema, designed from the world entities rather
than from the tables that exist. Design only -- nothing implemented, canonical.db is
under the rebuild hold. Filed as docs/Tier3_Design/canonical_entity_model.md (ENT),
with three SVG diagrams beside it.

THE DIAGNOSIS
The current schema has one structural defect that produces the rest: a note's movement
is expressed by a RANGE PREDICATE, not by a key -- tNote JOIN tTrack JOIN tSource JOIN
tEncoding WHERE tick_lo <= onset_tick < tick_hi. Two consequences, both live defects:
tTrack and tEncoding are orthogonal parents of tNote (the track/channel mess in schema
form), and tMovement keyed (work, ordinal) forces two files encoding one suite to be
fused by ordinal -- which is finding #0217 exactly.

THE MODEL  note -> actuator -> movement -> file -> work. One path, every arrow a
foreign key and one sentence about the world. Seven tables: tWork, tCatalog, tComposer,
tFile, tMovement, tActuator, tNote (+ tInstrument / tActuatorInstrument).

RULINGS E1-E12 (operator, 2026-07-30), each grounded in a measurement:
  E1  work key = catalog + catalog_number. No variant.
  E2  a MOVEMENT BELONGS TO ITS FILE. Reverses SPEC section 2 -- and restores the
      operator's own 2026-07-28 wording ("a movement lives in exactly one source")
      that the implementation review had restated away. 406 of 1233 movements are in
      more than one file today; the machinery that fused them caused #0217.
  E3  tNote carries no movement FK -- it is transitive. Measured: every note in an
      encoded file already falls in exactly one window (0 in two, 0 in none).
  E4  a file holds movements of exactly one work. Measured true: 0 of 1595.
  E5  MIDI transport coordinates elided at load, never stored.
  E6  actuator identity = distinct (track, channel) PAIR, not the channel. Measured:
      a channel-only rule flattens 14 movements to a single line and fuses lines in
      114 more (9.3%).
  E7  actuator ordinal = MIDI order; ordinal is NOT register. Measured over 1202
      multi-actuator movements: top-first 787, bass-first 9, interleaved 406.
  E8  an instrument change starts a NEW actuator, so instrument stays single-valued.
      Measured: 66 of 1226 movements shift; composable 2-4 slice 833 -> 819.
  E9  program numbers elided into instruments; GM->instrument map is DATA (A003).
      No row for synth patches (~13%), anachronisms, or GM 0 -- operator: "unset,
      don't assert a piano in Bach, HE ONLY SAW PIANOS LATE IN LIFE".
  E10 an unsegmented file is not a reject -- it is a file with ONE movement. 239 files
      and 982,861 notes rejoin the corpus at no cost.
  E11 the catalogue is a BUILD-TIME lookup; everything captured in the DB. Dissolves
      #0218: no standing join remains to break.
  E12 versions are not a work-level entity. Measured: 84 of 1261 BWV numbers carry >1
      catalogue record, only 34 have music, and the residue whose MOVEMENT CONTENT
      differs is ~6 works (244, 245, 249, 1050, 1080, 1019). Two files with their own
      movements covers them; a version table for six works does not earn its place.

THE LOADER CONTRACT  It elides the coordinates -- unrecoverably, so it needs a certify
re-read check, not trust. And it must RESCUE THREE THINGS FIRST, because tEvent dies
with tTrack and nothing reconnects them afterwards: program_change (10,209) ->
instrument, track_name (31,610) -> tMovement.title (track 0 carries e.g.
"BWV.827/3 Partita #3 <Corrente>", which is where last week's dance names came from),
marker (21,066) -> boundaries. The other ~185,000 events are transport.

WHAT SURVIVES UNTOUCHED  SPEC section 4 -- track is an actuator, voice is an inference,
and the corpus still makes no inference. The actuator becomes a ROW and the coordinates
stop being stored; the reasoning is unchanged and section 4a (why the voice surface was
excised) is not reopened. SPEC section 3: onset_tick stays -- track and channel are how
the file was packed, a tick IS the timing.

OPEN  O1 one movement reaches 111 actuators under E8 (rapid program changes -- junk-file
candidate, needs an answer before the loader runs). O2 the 50 unidentified files /
185,816 notes have no work and tFile.work is NOT NULL. O3 tFile vs tSource naming.
O4 where tTempo/tTimeSignature/tKeySignature land (18/26/103 files carry them on >1
track, so the move needs a dedupe rule). O5 title precedence, track_name vs catalogue --
measured 7 disagreements over the 166 new records, 4 of them #0217's mislabels.

DOC-DRIFT REGISTER  Section 6 of ENT lists what must change in the same commit as the
implementation: SPEC 2/4/7/8/10, POP D2 (retired -- the family work exists to solve a
problem E1+E12 remove) and POP 1a, CLAUDE.md's tick-window read instruction, and
findings #0217 + #0218 (closed by the model, not fixed).

DIAGRAMS  docs/Tier3_Design/canonical_schema_er.svg (the current 14 tables),
entity_model_er.svg (the proposed 7, with what disappears and what is rescued),
catalogue_join_surface.svg (what reaches the corpus from the catalogue and where the
three known defects sit). All hand-authored and therefore drift-prone; once the model
is real they should regenerate from canonical_schema.py plus live counts.

CHECKS  lawcheck clean on the design doc; validate.py OK (211 findings). No code
changed, no DB touched.
