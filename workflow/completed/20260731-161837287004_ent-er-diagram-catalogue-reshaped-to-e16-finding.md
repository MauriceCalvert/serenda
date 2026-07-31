## 2026-07-31 (16:18) — ENT: ER diagram, catalogue reshaped to E16, findings 0219/0220 settled

Branch `s/entity-model`. Work against `docs/Tier3_Design/canonical_entity_model.md` (ENT).

## Landed and verified

**Deliverable 1 -- `docs/Tier3_Design/entity_model_er.svg`.** The entity model as it
stands: seven entities on one chain, five optional-fact relations, two lookups.
Theme-aware via `prefers-color-scheme`, self-contained, no external assets. Every row
count is a PROJECTION computed by querying `corpus/canonical.db` under the ENT rules,
labelled as such and not copied from prose -- tFile 1,834, tMovement 1,881,
tActuator 8,178, tNote 3,687,677, tActuatorInstrument 4,484, tInstrument 20,
tMovementMetre 3,718. Layout is machine-checked: 0 box overlaps, 0 edge/text
collisions, nothing off-canvas.

**Deliverable 2 -- `docs/Tier6_Reference/bach_catalogue.yaml` to the E16 shape.**
2068 flat records tagged `kind: work|movement|section` become 1497 works
(BWV 1282, BWV Anh 215) nesting 356 movements over 162 works. `kind` is gone: a record
is a work by being top-level and a movement by being nested.

  * versions collapse (E12): 139 dotted-version work rows + 6 section rows written
    another way; 90 work keys and 65 movement keys held several rows and became one.
    Naming the survivor takes ONE principle -- use the evidence where there is
    evidence, file order only where there is none. Version-numbered rows order by
    version and the HIGHEST wins; unversioned collisions keep POP section 1a's
    first-in-order. That distinction is load-bearing: first-in-order alone named
    BWV 4 after its LOST early reading.
  * `kind: section` dissolves. The 218 Anhang rows keyed `I 3` / `II 42` / `N 213` are
    Wikipedia table rows, not BWV numbers -- measured, the roman is the DIVISION and
    the numbering runs 1-213 continuously across the four, so it is a property and not
    part of the key. They are now 215 `BWV Anh` works keyed by the bare number, which
    is the same key the corpus already mints from filenames: all 20 `BWV Anh` works it
    holds gain a real title in place of the collection filename they carried.
  * the Christmas Oratorio parts become works `248I`..`248VI` + `248VIa` (operator
    ruled). Folding them into BWV 248's movement list was impossible: that list is
    already the continuous 1-64 numbering and ordinal 5 collides.
  * the 8 `deest` rows are dropped and named in the header (operator ruled) -- no
    catalogue number, so no work key under E1.
  * work-level kern columns are renamed `time_sig_aggregate` / `meter_aggregate` /
    `score_keys_aggregate`, so E13's "a work-level metre is a summary, never a
    movement's metre" is enforced by the name rather than remembered.

  `catalogue_parse.py` rewritten for the nested shape: no `variant`, no skipping. The
  old reader COUNTED records whose key would not normalise and carried on -- quiet loss
  dressed as tolerance -- and now every malformed record throws with the offending
  value. `tests/corpus/canonical_catalogue_test.py` keeps the well-formed contract and a
  new `canonical_catalogue_reject_test.py` carries one fixture per assertion (E008), split
  along that seam. 28 tests, green.

**#0219 CLOSED, with a different root cause than the finding assumed.** The four works
were never dropped in transcription -- they are in the file, misfiled. Three
(541, 545, 706) have a Wikipedia BWV cell carrying a cross-reference (`541 528/3`), which
the markdown conversion read as the key, so the row failed the `kind: work` shape and
landed as a movement with its key/scoring/date intact. 897 has movements and no parent.
Two MORE works had the same defect and are fixed with them (870b, 872a), found because
E16 requires every movement to nest under a work and the conversion refused to run with
an orphan. The finding's own repro now returns `[]`: the catalogue is complete over
BWV 1-1128.

**#0220 cause ESTABLISHED.** `Allein Gott in der Hoh sei Ehr_BWV711.mid` re-read from raw
SMF bytes outside the loader: `01 02 24 08` at tick 0, then `03 02 24 08` at tick 192 --
one crotchet later at ppq=192. A numerator-1 time signature is an ANACRUSIS marker, not a
metre, and the loader parses it correctly. Corpus-wide, 269 of the 285 such events with a
successor (94.4%) are followed by a real metre exactly one such bar later; the 16 residue
are longer pickups of the same species. So neither of the finding's two candidates was
right: the repair is not a data filter and not a parser fix but a rule in the metre
READING, which is where the schema now puts it (`METRE_MIN_NUMERATOR`, CHECK constraints
on `tMovement.time_num` and `tMovementMetre.num`). Stays open until the reading half and
its certify gate land.

## Deliverable 3 -- foundation only, and the branch does NOT build

Written to the design and validated in isolation:

  * `canonical_schema.py` -- the ENT DDL. One chain, `tFileReject` keyed by path,
    `tMovementMetre`, `tActuatorInstrument`, `preferred`/`preference_reason` on
    tMovement, and `ordinal_authority` / `title_authority` / `metre_authority` applying
    E13's authority idiom to E15's ordered title sources and E2's ordinal witness.
  * `canonical_constants.py` -- the rosters, each rendered into a CHECK by the DDL and
    consulted by the writer, so neither can drift.
  * `gm_instruments.yaml` + `instrument_map.py` -- E9's map as DATA, TOTAL over 0..127
    (a program in neither list throws). Applied to the live program population it
    reproduces E9's predicted picture exactly: harpsichord 30.4%, organ 15.6% with the
    16-20 family collapsed, then flute, oboe, violin, recorder, bassoon, cello, viola;
    24.5% correctly unnamed.

**STOPPED there deliberately.** Swapping the schema breaks the existing loader battery
(12 failures, `no such table: tSource`), which is not a bug but the finding below.
Continuing would have left half the pipeline speaking the new schema and half the old,
with no green build -- against "the chain runs entire or not at all". Nothing is merged;
`master` is untouched.

**#0221 FILED (high).** ENT section 3 treats the loader change as elision plus three
rescues. It is more: `tNote -> tActuator -> tMovement -> tFile -> tWork` with
`tFile.work NOT NULL` makes the current phase order unexecutable -- a note cannot be
stored until its file has been identified and segmented -- so phases 0, 1 and 2 MERGE
into one per-file pass, and SPEC section 8's phase table stops describing the build.
Two decisions ENT leaves unmade fall out of it, including the competition set
`preferred` needs, which E2 deliberately abolished and which is recoverable only as the
query (work, ordinal).

## Not started

Deliverable 3's pipeline (loader write side, identification, segmentation, quantise,
selection, certify, views, the `src/analysis/` repoint, phases 8-9) and deliverable 4
(the CLI end to end + runbook). Deliverable 4 cannot run before deliverable 3 does.
