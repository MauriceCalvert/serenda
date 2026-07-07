---
id: 133
slug: fugue-rename-and-full-eviction
severity: low
scope: data/genres/fugue_2.yaml, data/genres/full.yaml, src/planner/formal_planner.py, tests
rules: []
blocked_by: []
disposition: implemented
---

# Housekeeping: `fugue_2` → `fugue` rename and evict the `full` test genre

genre_taxonomy.md Phase 3 rulings S1.4 and "fugue_2 → fugue" call for two
cosmetic clean-ups, deferred from the taxonomy build to avoid churning ~10 test
files in the same change as the architecture:

1. **`fugue_2` → `fugue`.** Drop the Forces suffix (voice count is `voice_count`,
   not the name). The occasion is already `fugue`; the legality matrix maps it to
   preset `fugue_2` (a temporary `preset:` override) precisely so the rename is a
   later, isolated step. Rename `data/genres/fugue_2.yaml` → `fugue.yaml`,
   set `name: fugue`, drop the `preset: fugue_2` line from `legality.yaml`'s fugue
   entry, and update `GENRE_MIN_BARS`/`GENRE_BARS_RANGE` keys plus the ~8
   test/tool references (`exordium_writer_cli.py`, `brief_resolver_test`,
   `cs_suspension_two_voice_test`, `fugue_entry_overlap_test`, `lab_core_test`,
   `lab_manual_help_test`, `POC/chain_poc.py`).
2. **Evict `full`.** It is a test-only every-archetype audition bed (ruling S1.4);
   move `full.yaml` out of `data/genres/` to a test-fixtures location and
   update `briefs/full.yaml`, the `formal_planner` entries, and the lab genre lists
   (`lab_core_test`, `lab_manual_help_test`).

## Repro

`python tools/compose.py --genre fugue_2 --home-key C` still works (the preset
keeps the old name); `--occasion fugue` also works (legality maps it). `full`
still ships in `data/genres/`. Both are surfaced by
`grep -rn "fugue_2\|full" data/genres tests`.

## Why deferred, not done

Pure name hygiene, zero musical value, high cross-file churn. The occasion→preset
mapping already gives `--occasion fugue` today, so nothing is blocked.

## Resolution

**Rename.** `data/genres/fugue_2.yaml` → `fugue.yaml` (`name: fugue`); dropped the
`preset: fugue_2` override from `legality.yaml`'s fugue entry, so
`Legality.preset("fugue")` now falls back to the occasion name `fugue`.
`formal_planner.GENRE_MIN_BARS`/`GENRE_BARS_RANGE` keys renamed. All live
code/test/tool references swapped (`POC/chain_poc.py`, `exordium_writer.py`,
`exordium_writer_cli.py`, `brief_resolver_test`, `cs_suspension_two_voice_test`,
`fugue_entry_overlap_test`, `lab_core_test`, `lab_manual_help_test`). Both
`--genre fugue` and `--occasion fugue` compose identically (Am/42: 46 bars, 474
notes, 0 errors).

**Evict `full`.** `data/genres/full.yaml` → `tests/fixtures/genres/full.yaml`
(out of the shipped set that `meta()`/`compose` scan); `briefs/full.yaml` →
`tests/fixtures/genres/full.brief.yaml`, both headers updated. `full` entries
removed from the two `formal_planner` dicts (+ comment now points at `invention`);
`full` dropped from the two lab-test genre tuples (it was the only loader). The
affect `Full` still ships (separate object). `gesture_sweep.py` is retired, so no
live tool defaults to the moved brief.

**Docs.** `fugue_2` → `fugue` across all live docs (definitions, index,
planner{,_architecture}, prelude_probe, composition_model_registry,
templates/imitative, tier_structure, dance_idiom_model, exordium_{design,recipe});
`genre_taxonomy.md` deferred items marked DONE. `genre_taxonomy.md:73` keeps the
`fugue_2` exemplar deliberately (it is the naming-rationale that motivated the
rename). Archived findings/logs left verbatim (frozen history).

**Verified:** lawcheck clean on touched `.py`; `brief_resolver_test` +
`lab_core_test` + `lab_manual_help_test` (72) and the two fugue-composing tests
(`fugue_entry_overlap_test`, `cs_suspension_two_voice_test`, 6) all green.
