---
id: 0267
slug: table-reads-is-declared-but-not-measured
severity: low
disposition: implemented
scope: tools/analysis/analysis_engine.py, tests/analysis
rules: [E007, D003]
blocked_by: []
---

# `TABLE_READS` declares which corpus tables the engine reads and nothing MEASURES the declaration, so it can go stale exactly the way the assert message it replaced did

## Problem

[#0258](0258-tier2-layers-are-gated-then-never-read.md) is closed: phase 1's message no longer
claims a consumption that does not exist, the gate covers all eighteen phase-8/9 tables, and
`TABLE_READS` records per table whether the engine reads it and why not.

But `TABLE_READS` is a **declaration a reader can check against the code**, not a measurement.
That is precisely the state `FLAGS` was built to escape: the engine's module-level flag list is
declared AND then falsified by `--coverage`, which runs every phase under coverage.py and prints
every file at 0% — *"a module that appears there and is not in `FLAGS` is an unexercised module
nobody declared, which is the whole point of measuring rather than reasoning"*
(`analysis_engine.py` docstring).

There is no equivalent for tables. A phase that starts reading `tTheme` tomorrow, or one that
stops reading `tCadence`, moves the code and leaves `TABLE_READS` saying the old thing.

## Root cause

`tools/analysis/analysis_engine.py` — `TABLE_READS` is a module constant with no consumer. The
`--coverage` path measures `src/analysis/` MODULES (`analysis_coverage.run_measured`); nothing
observes SQL.

## Fix sketch

#0258's own F2 names the shape, and it is cheap because the harness is the checker: wrap
`sqlite3.connect` with a trace callback, run the phases over a small slice, and compare the
declared-read set against the observed-read set minus phase 1's own `COUNT(*)` statements.

Both directions, or it degenerates:

* a table declared READ that only the gate touches must FAIL — that is the trace #0258
  measured, as it stood;
* a table a phase reads that is ABSENT from `TABLE_READS` must FAIL — plant a throwaway
  `SELECT` from `tSection` and the checker must fire. Without this the checker is satisfied by
  declaring nothing.

## Reject fixtures (E007)

Both of the above, plus the negative that stops it becoming a ban: `tKeyArea` IS read (by
`corpus_key.stated_key`'s Tier-2 fallback and by phase 5b) and must not be reported.

## Severity

Low. The declaration is currently TRUE — it was written against a measured trace on
2026-08-02 — so this is a decay risk rather than a live defect. It is filed because the same
decay is exactly what #0258 was: a sentence that was true when written and false when read.

## Resolution

Implemented 2026-08-25 (findings-remainder pass). `tests/analysis/table_reads_test.py` measures
the declaration, and — as filed — the decay had **already happened**: on its first run it caught
`tTheme` being read while `TABLE_READS` still said "NOT read yet".

- **The trace** (`_observed_reads`) replicates `run_engine`'s phase loop with a `set_trace_callback`
  on the engine's own connection, clearing the buffer PER PHASE so phase 1's build-precondition
  gate (`COUNT(*)` over every layer table) is excluded by construction — only phases 2–12 count as
  reads. Table names come from every `FROM`/`JOIN` in the traced SQL.
- **`compare`** refuses both directions over the layer universe (`DECO_TABLES + INTERPRET_TABLES`,
  taken from the writers' own schemas so a table added to phase 8 joins the universe the day it is
  added): a table DECLARED read that only the gate touches → phantom; a universe table READ by
  phases 2–12 that is marked not-read or absent from `TABLE_READS` → undeclared.
- **Reject fixtures (E007), hermetic, run everywhere (5):** the gate-only-declared-read phantom;
  the undeclared read; a table absent from `TABLE_READS` entirely; the completeness check that
  `TABLE_READS` names the whole universe; and the **negative** that stops it becoming a ban —
  `tKeyArea` read AND declared reports nothing. The corpus-backed trace
  (`check_declared_reads_match_the_traced_run`) skips without `canonical.db` (the `canonical_db`
  fixture precedent) and passes with `SERENDA_CORPUS` set.
- **The drift it caught, fixed:** `analysis.form.tier2_report` reads `tTheme`
  (`role IN ('subject','answer','head')`, "does the head come back?") — #0259's open half landed
  and nothing updated the declaration. `TABLE_READS`'s `tTheme` entry is now empty-reason (read),
  naming phase 5b.

Caveat written down: the trace watches the engine's own connection, so a phase that opens its OWN
`open_ro` (the gesture/figure legs, which mine the DB-free decorated route and are declared
not-read for exactly that reason) is outside the trace — acceptable, since every declared-read
table is read on `ctx.conn` by phase 5b / `corpus_key`.
