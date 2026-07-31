## 2026-07-31 (18:05) — Entity model builds and certifies GREEN over the full corpus

Branch `s/entity-model`, on @ff2d3396. The chain now runs end to end and the gate is green.

## The CLI, end to end (deliverable 4, build half)

```
tools\corpus\build_canonical.cmd E:\Music\midi\Bach
```

Run over all 1,884 sources:

```
tFile 1,790   tMovement 1,976   tActuator 8,268   tNote 3,532,494   tWork 1,507
refused: unpositioned 52, unidentified 40, multi_work 2
metre from midi 1,816 / none 138 / catalogue 22
title from filename 990 / track_name 455 / none 304 / catalogue 227
ordinal from filename 1,271 / single 494 / midi_marker 211
certify: GREEN (0 violations)
```

`workflow/runbook.md` section 0a carries the commands and this shape, so a correct run is
recognisable without re-deriving it.

## Built since the last entry

  * `canonical_views` -- vMovement / vMovementStrict / vNoteStrict on the chain. The
    tick-window predicate is gone; `preferred` replaces `is_canonical`; `duration_doubt`
    is COMPUTED rather than stored (E14 -- a stored metric can go stale against the notes
    it describes); tempo is absent; `composer` is reachable, which is what tCatalog is for.
  * `canonical_quantise` + `quantise_streams` -- MOVEMENT-scoped, which makes three things
    right that were approximations: bars number from the movement's start (they used to be
    file-absolute, so a combined file's third movement opened at bar 214), `Offset` is
    movement-relative, and "the final note" means the movement's. The gate model stays a
    FILE fingerprint: it describes the sequencer, not the music. The stream IS the actuator
    now, so the partition is a GROUP BY rather than a reconstruction from two columns.
  * `movement_quality` -- the selection vector, computed and handed over, never stored.
    `tempo_events` is dead under E13 and `gate_constant` was never rankable (D6).
  * `canonical_select` -- `preferred` over E18's (work, ordinal) sets.
  * `canonical_certify` -- rewritten, 10 invariants, 16 reject fixtures.
  * `canonical_build` + `build_canonical.cmd` -- the new phase list.

## The gate earned its keep twice on the first full run

**inv 3 was MY error, not the loader's.** I checked actuators per FILE against the file's
distinct (track, channel) pairs; ENT E5 says per MOVEMENT. A 46-movement Goldberg on two
streams holds 143 actuators while the file has 7 pairs, so the check flagged 24 sound
files. Now: the movement's own notes give back its tick span, and the pairs are re-counted
from the FILE inside that span -- the only reading that could disagree, since
`(track, channel)` is not recoverable from the corpus at all.

**inv 5 and inv 6 contradicted each other on seven movements.** inv 6 forbids a junk
preferred movement; inv 5 demanded every (work, ordinal) set have one. Measured: all seven
sets have exactly ONE member and it is junk, so no clean reading exists to prefer. That is
a legal state, now exempted and REPORTED rather than failed -- the alternative was two
invariants that can never both hold.

## A reference number was wrong, and the elision is why

`canonical_roundtrip_test` pinned bwv0846_01.mid at "37 chunks, 549 notes". Measured: 37
chunks of which **34 carry no note at all**, and the 549 notes sit on exactly three
(track, channel) pairs -- (4,11), (5,12), (6,13). Three producers of sound in a WTC
prelude, and 34 chunks of transport. The reference is now 3 actuators, which is the corpus
counting what makes sound rather than how the file was packed.

## Batteries

249 passed over every module that speaks the entity model. Repointed: the loader battery
(its second field is the ACTUATOR ORDINAL now, not the channel -- asserting on a channel
would assert on a coordinate the corpus refuses to hold), the roundtrip battery, the
excision battery, and `canonical_fixture` itself, which drives the merged pass.

Retired: `canonical_load_events_test` -- it tested tEvent storage wholesale, and tEvent is
gone. The three kinds that ARE facts about surviving entities are rescued into them and
tested where they now live. `certify_fixture`'s DDL stripper moved to `schema_fixture`, so
a schema-level fixture no longer drags in phases 8 and 9.

## Still on the retired schema (12 batteries)

`canonical_segment`, `canonical_quantise`, `canonical_select`, `canonical_labels`,
`canonical_rulings` and the whole decorate/interpret set. Their production modules follow:
phases 8 and 9 are out of the build chain, and the `src/analysis/` harness with them, so
the analysis half of deliverable 4 cannot run yet. The views are the seam that will carry
them -- they now present the same shape over the new chain.

## Docs

CLAUDE.md's Musical Analysis section rewritten: the half-open tick window is gone, the
read is `tNote JOIN tActuator JOIN tMovement`, and the actuator/instrument/preferred
vocabulary is stated. ENT section 6's register is honoured for CLAUDE.md and the runbook.
The ER diagram now carries MEASURED counts rather than projections.
