---
id: 523
slug: staged-mined-slices-address-pre-cello-split-movement-ids
severity: medium
disposition: open
scope: data/mined (preludes, motion_preludes, inventions, canon2v), analysis.io.mined_slice, tools/analysis
rules: [L017, E007]
blocked_by: []
---

# Staged mined slices address pre-cello-split movement ids

## Problem

The #0461 corpus rebuild (`68279342`, `canonical.db` 2026-09-17 15:36) loads the six cello suites as 42 new
movements. It renumbered every movement id from about 375 upward: the ids moved by +37. Every staged slice
under `data/mined/` was mined against the earlier corpus generation. Its ids therefore now address other
music. They are still present, so a membership check does not notice.

`analysis.io.mined_slice.slice_movements` already refuses these slices on a stamp mismatch, as designed:
"artefacts are regenerated, never repointed". Every reader that joins the slice's ids directly does not:
`args.json` `nums`/`sample`/`feats`, `detected_raw.json`, and ad-hoc measurement scripts.

## Repro

Read-only, 2026-09-17. Each staged id was looked up in the live `canonical.db` and compared with the BWV and
ordinal recorded in the slice's own `args.json` `feats`.

| slice | ids | stale (now a different BWV or ordinal) |
|---|---|---|
| preludes | 92 | 91 |
| motion_preludes | 20 | 20 |
| inventions | 15 | 10 |
| canon2v | 11 | 5 |

For example, id 1091 was BWV 861 (Prelude) and is now BWV 1019, movement 2 (Adagio). BWV 861's prelude is
now id 1128.

## Impact

- **Any re-mine or banalyse that reads these `args.json` files by id measures the wrong pieces.** That
  includes the N-voice prelude design's corpus probes (`docs/Tier3_Design/prelude_voices.md` §3). Those were
  measured before the rebuild, so their numbers stand. Their S0 ratification must select by catalogue.
- **Re-mining the `preludes` slice is not neutral.** It selects `genre: prelude`, `max_actuators: 4`, so
  after the split the cello-suite preludes (BWV 1007-1012, movement 1) enter the population. The
  engine-read artefacts mined from it would change: `cell_vocabulary`, `register_frame`, `break_grammar`,
  `figure_recipes`, and so on. Composed preludes would change with them, so a re-mine is ear-gated work.
- **The engine is not affected as it stands.** The engine-read artefacts carry values, not live ids.
  `bach_finals.json`'s `movement_id` only orders the draw walk.

## Fix sketch

Regenerate each staged slice on the current corpus generation (never repoint ids). Decide at source whether
solo-string movements belong in a keyboard prelude population: the slice's `voice_roles: keyboard_2hand`
says they do not. Add the exclusion to the slice descriptor, not to a reader. A reader that joins staged ids
without `slice_movements`' stamp check is a second, weaker authority (L017): route it through the stamp
check or through catalogue selection (`analysis.io.selection`). Hear a before/after prelude set if any
engine-read artefact changes.

## Operator ruling 2026-09-21

**EXCLUDE SOLO STRINGS; REGENERATE THE STAGED SLICES.** The six solo cello suite preludes do NOT
enter the keyboard prelude population. This is not a new decision -- the slice's own descriptor
already says `voice_roles: keyboard_2hand`, and this ruling simply makes the staged ids agree with
it.

The regenerated numbers should come out identical over the same pieces, so no composed prelude
changes and no listen is owed. If any number DOES move, that is a surprise and a hard stop: stop
and report rather than accepting it.

Until this lands, every corpus probe must select pieces by catalogue name, never by stored
movement id.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
