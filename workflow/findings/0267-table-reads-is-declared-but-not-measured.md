---
id: 0267
slug: table-reads-is-declared-but-not-measured
severity: low
disposition: open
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
