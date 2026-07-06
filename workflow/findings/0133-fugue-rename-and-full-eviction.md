---
id: 133
slug: fugue-rename-and-full-eviction
severity: low
scope: data/genres/fugue_2.genre.yaml, data/genres/full.genre.yaml, src/planner/formal_planner.py, tests
rules: []
blocked_by: []
disposition: open
---

# Housekeeping: `fugue_2` → `fugue` rename and evict the `full` test genre

genre_taxonomy.md Phase 3 rulings S1.4 and "fugue_2 → fugue" call for two
cosmetic clean-ups, deferred from the taxonomy build to avoid churning ~10 test
files in the same change as the architecture:

1. **`fugue_2` → `fugue`.** Drop the Forces suffix (voice count is `voice_count`,
   not the name). The occasion is already `fugue`; the legality matrix maps it to
   preset `fugue_2` (a temporary `preset:` override) precisely so the rename is a
   later, isolated step. Rename `data/genres/fugue_2.genre.yaml` → `fugue.genre.yaml`,
   set `name: fugue`, drop the `preset: fugue_2` line from `legality.yaml`'s fugue
   entry, and update `GENRE_MIN_BARS`/`GENRE_BARS_RANGE` keys plus the ~8
   test/tool references (`exordium_writer_cli.py`, `brief_resolver_test`,
   `cs_suspension_two_voice_test`, `fugue_entry_overlap_test`, `lab_core_test`,
   `lab_manual_help_test`, `POC/chain_poc.py`).
2. **Evict `full`.** It is a test-only every-archetype audition bed (ruling S1.4);
   move `full.genre.yaml` out of `data/genres/` to a test-fixtures location and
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
