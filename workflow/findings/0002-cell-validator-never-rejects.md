---
id: 2
slug: cell-validator-never-rejects
severity: medium
disposition: open
scope: subject_generator
rules: [D010, D013]
blocked_by: []
assignee:
---

## Problem

The vertical cell-compatibility validator reports 253/253 pairs clean
at all tested transpositions on every observed seed, and zero
rejections appear anywhere in the stats output. A filter that never
rejects is indistinguishable from a filter that cannot reject:
excellent constraint design and a broken/too-permissive checker produce
identical output. The 100% pass rate is currently unfalsifiable.

## Repro

Inspect `output/subjects/*.stats.txt` (also `subjects_v7/`,
`subjects_v8/`): every vertical compatibility table shows all pairs
clean; no fault counts exist in any artifact.

## Coverage

No negative tests exist for the vertical checker: nothing asserts that
a known-bad cell pair is rejected.

## Impact

If the checker regresses (e.g. the common-offset rule of D013 breaks
and parallels are only checked at attack points), generation silently
accepts faulty material and every downstream guarantee built on
"correct by construction" is void.

## Fix sketch

Mutation tests: construct cell pairs with known faults — parallel
fifths/octaves at common offsets (D013), strong-beat unprepared
dissonance (R015) — and assert the validator rejects each at the
offending transposition/offset. The suite passes only if the filter
demonstrably can fail.
