---
id: 221
slug: ent-loader-contract-requires-inverting-the-phase-order
severity: high
disposition: implemented
scope: corpus/tools/canonical, docs/Tier3_Design/canonical_entity_model
rules: []
blocked_by: []
---

# ENT's entity chain forces load, identify and segment into ONE pass, and the design does not say so

## What

`canonical_entity_model.md` section 3 specifies what the loader *elides* and what it must
*rescue*, and treats that as the whole of the loader's change. It is not. The chain
`tNote → tActuator → tMovement → tFile → tWork` plus `tFile.work NOT NULL` (E4) makes the
current phase order **unexecutable**, and nothing in ENT records this.

Today the build is a sequence of passes over a growing database:

```
phase 0  load      every .mid  ->  tSource, tTrack, tNote, tEvent
phase 1  identify  catalogue   ->  tWork,  then source -> work keys
phase 2  segment   windows     ->  tMovement, tEncoding
```

Phase 0 can write notes before anything knows what work the file encodes, because
`tNote.track → tTrack.source → tSource` needs no work. Under ENT there is no such path:
a note needs an actuator, an actuator needs a movement, a movement needs a file, and a
file needs a work. **A note cannot be stored until its file has been identified and
segmented.** Equally, a file that identifies to nothing has no row to hang notes on, so
the 50 unidentified files stop being "loaded but rejected" and become "never stored" —
which is why `tFileReject` has to be keyed by *path* rather than by a file id.

## Why it matters

Three things follow, and each is a design decision ENT leaves unmade:

1. **Phases 0, 1 and 2 merge into one per-file pass**: parse → identify → segment →
   derive actuators → write, or write a reject. `read_source` is already a pure parse
   returning a `SourceParse`, so the restructuring is contained — but it is a
   restructuring, not an edit, and the phase table in SPEC section 8 no longer describes
   the build.

2. **The elision has no second chance, and neither does anything else.** ENT section 3
   makes this point for `program_change` / `track_name` / `marker` only. It is true of
   every judgement the pass makes: once the file is written there is no `tEvent` to go
   back to, so a movement's ordinal, its title, its metre and its actuator set are all
   decided in that single pass or not at all.

3. **`tMovement.preferred` needs a competition set that E2 deliberately removed.** E14
   keeps the selection verdict and E2 abolishes cross-file movement fusion, so nothing
   any longer states which movements encode the same music. The set is recoverable as a
   *query* — two movements of one work sharing an ordinal — and that is almost certainly
   what E2 intends ("a catalogue record `807/6` titles *every* file's movement 6"), but
   it is inferred here rather than ruled, and it is what certify must gate: at most one
   `preferred` movement per (work, ordinal).

## Repro

Not a runtime repro — a shape one. With the ENT schema in place
(`canonical_schema.py` on `s/entity-model`) the existing loader cannot run:

```
python -m pytest tests/corpus/canonical_load_notes_test.py -q
# 12 failed -- load_writer.py:18 OperationalError: no such table: tSource
```

That is the finding, not a bug to patch: the writer is correct for the old chain and
impossible under the new one.

## Fix direction (not applied)

Record the merged pass in ENT section 3 and rewrite SPEC section 8's phase table with it,
then build it as one module boundary: a pure `plan_file(parse, works, rules) -> FilePlan |
FileReject` and an imperative `write_file(conn, plan)`. The purity split is what keeps the
single pass testable, since there is no longer an intermediate database state to inspect
between load and segment.

State the (work, ordinal) competition set as a ruling in ENT beside E14, so certify has
something to gate rather than something to guess.

## Resolution

Ruled into ENT 2026-07-31, as **E17** (load, identify and segment are one per-file pass)
and **E18** (the set a `preferred` movement is preferred within is the query
`(work, ordinal)`, not a stored fusion). ENT section 3 gains the merged pass and the two
consequences that follow from it -- a refused file is never stored, so `tFileReject` is
keyed by path; and nothing has a second chance, not just the three rescues, because after
the write there is no `tEvent` to return to.

Section 6's doc-drift register gains SPEC section 8's phase table, which no longer
describes the build, and retires POP section 1a's "26 colliding keys, first row wins" --
the catalogue is one record per key now and its parser refuses a repeat.

Built in the same commit as the ruling.
