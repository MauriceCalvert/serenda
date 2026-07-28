## 2026-07-28 (15:51) — Canonical corpus spec: movement is the unit, track is an actuator, record never fix

Corpus rewrite spec. docs/Tier3_Design/canonical_corpus_spec.md supersedes
bach_clean_spec.md; the bach.db -> bach_clean.db fork model is retired.

WHY A REWRITE AND NOT A REPAIR. The root cause is BarokV4/source/main/midireader.py, and
the reason it stayed invisible is that serenda patches around it. The loader drops empty
tracks unrecorded; collapses a 12-to-281-event tempo map into one averaged number; keeps
only the FIRST time signature and never writes tTimeSignature at all; reads time_num/
time_den from Meta on a Piece created four lines earlier, before that meta exists, so every
piece is quantised as 4/4; passes quarter notes to a bar function documented in whole notes;
loses a still-sounding pitch on re-onset; drops zero-length notes; and swallows meta errors
with a bare except. rawDuration being a GATE TIME -- the finding that cost the requantise
project half its premise -- originates at time_qn - start_time here.

Then setmetadata.py, by its own docstring, does "tempo to 99, drop empty tracks" and
rewrites bar and beat. So bach.db shows ZERO empty tracks while the sources are 92% empty
(370 chunks sampled, 342 with no notes); bar/beat look right despite the 4/4 defect because
they were recomputed downstream; tempo is the constant 99 standing in for a 270-event map
(fallback is a sin -- in the corpus itself); and #0203 follows directly. A predicted 4/4
fingerprint is ABSENT from the data for exactly this reason -- I predicted it, measured, and
the refutation is what exposed the patch chain.

MEASURED THIS SESSION, all re-derived from the source MIDIs because no DB column could be
trusted: 309 surplus rows survive dedup (882 rows over 573 distinct work+movement keys);
223 single-track pieces exist and 0 survive the 2-to-4-voice rule -- a 100% kill of two-part
inventions and WTC preludes (BWV776/777/779/782/783/786/846) whose lines share one track;
444 pieces carry >4 tracks, up to 34; the ::mvt splitter fired 5 times in 877 files, its
note partition exact but its suffix off by one (the SECOND movement is labelled mvt1).

THE DESIGN. The movement is the fundamental unit. One database (canonical.db), no fork --
"clean" is a named selection, never a smaller copy. Nothing is deleted; rows are marked and
demoted with the reason kept. Four identities separated: tWork (catalog+number+variant,
generic so TWV/HWV/K/RV fit) -> tMovement -> tEncoding (a half-open TICK window into a
source) -> tVoice -> tNote. Notes are never copied; a split is metadata, so re-splitting is
an UPDATE rather than a rebuild -- which matters because splitting is the thing most likely
to be wrong.

TRACK == ACTUATOR (operator). This is the load-bearing distinction and it corrected my own
framing: a track is not an encoding artefact kept for provenance, it is the physical
producer -- hand, manual, pedalboard, instrument, player. Given and certain. A VOICE is an
inference. They are independent in BOTH directions: one actuator carries several voices, one
voice moves between actuators. So tNote.voice is NULLABLE, tVoice carries separation method
and confidence, and the corpus is complete and valid without voice separation at all. The
old rule failed not because it counted tracks but because it counted tracks while CLAIMING
to count voices, then deleted on the result.

NO tVoice.role COLUMN, and the reason is the existing roster's own law. contrapuntal_roles.md
already has the right vocabulary -- lead, follower, countermelody, free, walking, filler,
pedal -- but P1/P2 say exactly one voice is the foreground figure at any instant and the lead
HANDS OFF across phrases. A role is a property of a voice over a SPAN, so stamping it on a
line is false the moment the subject moves. Roles arrive in decoration as spans, reusing that
roster unduplicated (A007). Asked to suggest a vocabulary, the honest answer was that the
vocabulary exists and the column does not belong.

SATB is likewise retired: vocabulary.md S4 says a voice is its role and its pair, NOT its
register name, and four letters cannot label a 34-track cantata once deletion stops.

GIVEN IS TICKS, not whole notes -- rawOffset today is the importer's own arithmetic
(ticks/ppqn/4) with the defects above upstream of it. Derived columns carry a derivation
stamp so staleness is detectable rather than discovered by accident, which is the cure for
#0203. The canonical SELECTION is itself derived and stamped: improve requantisation and the
winner may change, so a rebuild REPORTS the difference instead of swapping it, and operator
pins are immune.

Ten invariants, each shipping a reject fixture (E007). The first is the one that matters:
COUNT(tNote) == the file's note_on count and COUNT(tTrack) == its chunk count. The old
loader fails it on both, and it would have caught every defect above on the first import
rather than after a corpus rebuild and two findings.

RETIREMENT (operator): bach_clean.db outright, bach.db read-only for provenance -- enforced,
not intended, since setmetadata/corpus_normalise/ensure_vpiece/build_baroque all write to it
today and certify must assert nothing opens it read-write. Consequence #0201 did not state:
every mined artefact plus the 3,766 samples/*.note are FROZEN until canonical.db exists.
0201 updated: steps 1 and 4 blocked on the spec, steps 2 and 3 unaffected.

bach_clean_spec.md carries a SUPERSEDED banner in the same commit (doc drift is a defect).
Open: the vMovement column list, and how voice separation earns its confidence.
