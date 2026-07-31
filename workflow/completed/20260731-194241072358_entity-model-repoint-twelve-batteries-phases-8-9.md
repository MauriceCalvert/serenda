## 2026-07-31 (19:42) — Entity-model repoint: twelve batteries, phases 8+9 into the chain, certify widened

Twelve batteries and their production modules still spoke the retired 14-table schema, so
phases 8 (decorate) and 9 (interpret) were outside the build chain and the src/analysis/
harness with them. All of it now reads the ENTITY MODEL, both phases are IN the chain, and
certify gates them.

THE SEAM WAS SMALLER THAN IT LOOKED, in one direction and not the other. decorate_read.py
needed NO change: it reads only vNoteDeco/vNoteDecoStrict, built from tNoteDeco JOIN tNote,
which never touched a retired table. interpret_read.py had exactly one break (`variant`).
The real work was decorate_rows.py -- the tick-window join and the vanished `source_metre`.

THE STREAM IS NOW A FOREIGN KEY. `stream TEXT` holding '<track>:<channel>' became
`actuator INTEGER REFERENCES tActuator(ID)` across nine decoration and two Tier-2 tables.
The pair is elided at load and DROPPED (E5/E6), so there was no label left to spell; a TEXT
column could only ever be GLOB-checked for shape, where the FK makes "this row names a real
actuator" true by construction. tMotion.stream_pair -- two identities in one column because
a string could hold them -- split into actuator_a/actuator_b with CHECK (a < b).

E11 REACHED FURTHER THAN THE BRIEF SAID. interpret_classes was joining to
bach_catalogue.yaml AT INTERPRET TIME, which E11 forbids. Not a lurking bug:
interpret_occasion.work_genres said so itself, that it read the catalogue only because tWork
had no genre column and "the eventual home is a tWork.genre column at the next rebuild".
That rebuild landed, so the function retired and `catalogue_path` left the pass entirely.

CERTIFY NOW COVERS THE LAYERS. certify_fields (inv 11), certify_decoration (13) and
certify_interpret (14) were written but never registered -- certify ran inv 1-10 only, so
2.3M decoration rows and 2.0M Tier-2 rows were ungated. All three are wired, with the core
field roster re-declared for the entity schema (75 columns). Order was deliberate: the gate
landed first, the chain admitted the phases second.

RETIRED, NOT REPOINTED. canonical_segment_test tested `segment_all` -- a separate phase 2
writing tEncoding tick windows -- which E17 merged away, and four of its checks asserted
behaviour E10 and E2 explicitly REVERSED. The battery goes; its two checks whose subject is
still live (ordinal gaps never renumbered, the _00 series shift) moved to
canonical_file_plan_test, since nothing else covered them. movement_segment, segment_writer,
segment_index, load_source and load_writer deleted with it.

WHAT THE CONFIRMING RUN CAUGHT, and it is the point of running one. The full chain exited 0
with every test green, and reported `suspensions: 0` over 1,987,312 notes of Bach. That is
not credible, and it was MY regression: interpret_roles._verticals cast the actuator columns
to str, correct while the stream was a label and silently wrong after the re-key -- a string
key matches no int key, so every candidate list came back empty and the pass floored to zero
without raising. The unit checks stayed green because they pass ints in directly; nothing
covered the caller's cast. Fixed, and pinned by check_verticals_carry_integer_actuators,
verified to FAIL on the reintroduced bug. The pass now finds 18,379 suspensions across 1,191
movements (~15 each).

Certify then caught the second one: tNote.bar/beat licensed NULL only where the movement
carries no metre. Measured -- 217 movements withhold bars but only 138 have no metre; the
other 79 state a time_num whose metre MAP is unusable (a change falling mid-bar), which no
column predicate can see. Also measured: 0 movements withhold partially. The licence now
says exactly that, which is STRICTLY STRONGER than the first version, because a partial
withholding is a defect class the time_num phrasing could never detect.

FULL CORPUS, GREEN: 1,790 files / 1,976 movements / 8,268 actuators / 3,532,494 notes;
decoration 2,315,552 tNoteDeco + 7,777,302 tVertical + 4,776,523 tMotion; Tier 2 1,987,312
roles, 676,267 harmony spans, 25,210 key areas, 3,182 cadences. certify GREEN, 0 violations,
237 field columns declared. Tests 500 passed / 0 failed (tests/corpus + tests/analysis).

COST TO NOTE: phases 8+9 in the default chain take the corpus from 285 MB to 1.54 GB.

NOT DONE, DELIBERATELY -- finding 0222. Eight orphaned certify_* modules, canonical_reselect
and encoding_quality are unreachable dead code. Unreachable proves they do not RUN; it does
not prove every rule they state is covered by a surviving invariant, and that is a
check-by-check read rather than an import-graph argument. Flagged for the operator.

Docs updated in the same change: CLAUDE.md, workflow/runbook.md, Tier1 axes.md,
analysis_harness.md, and supersession banners on canonical_corpus_spec.md and
canonical_corpus_population.md. workflow/completed/ and findings/ left alone -- they record
what was true when written.
