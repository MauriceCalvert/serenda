---
id: 348
slug: device-schedule-executor-doc-stale
severity: low
disposition: open
scope: docs
rules: []
blocked_by: []
---

## Problem

`docs/Tier3_Design/device_schedule_executor.md` carries PRE-EXISTING drift, independent of the
unified-close Stage 3 change: it names `resolve_total_bars` as the device-schedule length method in
several places (lines 66, 421, 551), but that method was renamed `body_bars` in the earlier
length-as-output work (`planner_authority_specs.md` S4.2) -- there is no `resolve_total_bars` in
`src/` (verified by grep). The same passages still describe the retired `_DEVICE_SPAN_BARS` /
`_CADENCE_ALLOWANCE_BARS` constants. This drift is on `master` (7 `resolve_total_bars` references
there), so it predates this session.

The unified-close Stage 3 change (worktree `s/unified-close-stage3`) reconciled the passages it
made stale in the same edit (the `_MIN_TOTAL_BARS` -> `MIN_BODY_BARS` rename, and the "length sums
the whole chain INCLUDING D.close" claim, now "body sums the BODY devices; the close appends" --
§1.2 code snippet and the falsification bullet). The remaining `resolve_total_bars` references are
outside that change's reach.

## Repro

```
grep -n "resolve_total_bars" docs/Tier3_Design/device_schedule_executor.md
```

Four matches; three (lines 66, 421, 551) name a function that does not exist. The fourth (line 105)
is a Stage-3 note that deliberately cites the historical name.

## Impact

Low: a design doc naming a renamed function. No runtime effect. But a reader tracing the length
model from this doc looks for a `resolve_total_bars` that is not there.

## Fix sketch

Rename `resolve_total_bars` -> `body_bars` at lines 66, 421, 551, drop the `_DEVICE_SPAN_BARS` /
`_CADENCE_ALLOWANCE_BARS` mentions (those constants are gone), and reconcile the length section with
the current `device_schedule_model.body_bars` + `close_append` append. One focused doc pass; no code
change.

## Update 2026-09-05 — WIDER than doc-only: the same stale name is in 5 source comments

The Problem section says "there is no `resolve_total_bars` in `src/` (verified by grep)". True of the
**function** — no definition, no call site — but not of the **text**: re-grepped at `b5e79e44`, the
retired name is still narrated in five source comments/docstrings, which drift exactly as the design
doc does and mislead a reader tracing the length model from the code side:

```
src/composition_model/device_schedule_geometry.py:96   "...so plan_spine, resolve_total_bars and build_spans get the same plan."
src/planner/formal_planner.py:118                      "device_schedule self-sizes via resolve_total_bars (sum of the walked devices'"
src/planner/formal_planner.py:121                      "canon (finding #0136) self-sizes via resolve_total_bars to a whole number of"
src/planner/formal_planner.py:134                      "device_schedule self-sizes (resolve_total_bars); this range is the required"
src/planner/formal_planner.py:137                      "canon self-sizes (resolve_total_bars draws 5-7 ground cycles); this range is"
```

The live method is `composition_model.base.body_bars` (`src/composition_model/base.py:138`), overridden
per model. So the Fix sketch's "one focused doc pass; no code change" becomes **one pass over the doc
plus these five comments** — still no behaviour change. Doc drift is a defect wherever it is written,
and a comment naming a function that does not exist is the same defect as a doc naming it.

Two of the five also carry the canon length model (`formal_planner.py:121,137`), which the canon
reduction/restructure is about to change — so this pass should be sequenced AFTER that lands, or
scoped to the three non-canon references, to avoid writing a comment that is stale again next week.
