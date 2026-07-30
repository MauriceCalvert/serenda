---
id: 0206
slug: bach-catalogue-coverage-header-overcounts
severity: low
disposition: implemented
scope: docs/Tier6_Reference
rules: []
blocked_by: []
---

# bach_catalogue.md's Coverage header over-counts its own rows by 16 — one per table

## Repro

`docs/Tier6_Reference/bach_catalogue.md` "Coverage" states:

> Catalogue rows: **1917** (works 1379, movements 271, sections 267).

Counting the body rows of the 16 tables (rows whose `Kind` cell is `work`,
`movement` or `section`) gives **1,901** = 1,379 work + 271 movement + **251**
section. The discrepancy is exactly 16 — the number of tables — and it sits
entirely in the section count (251 + 16 = 267): the generator evidently counted
each table's `| BWV | Kind | ... |` header line as a section row. Present since the
file's first commit (81a2126), not a later edit.

## Impact

Low. Work and movement counts are correct; only the header's section count and
total are inflated. Nothing in the tree consumes the Coverage paragraph
programmatically, but the canonical-population design (phase 1) parses this file as
its join source, so its documented row counts should be trustworthy — and the
canonical corpus spec quoted the header's total (1917) at §9.

## Fix

Correct the Coverage line to: rows **1901** (works 1379, movements 271, sections
251). If the generating script still exists, fix its row counter to skip table
header lines; the body tables themselves are sound and need no change.
The population design (`canonical_corpus_population.md`) already has the phase-1
reader parse body rows only and never trust the Coverage header.

## Provenance

Found 2026-07-28 by the canonical-population design measurement sweep (catalogue
census agent). Related: #0205 (the spec's stale movement-row figure).

## Resolution

Resolved by removing the thing that was wrong. The markdown catalogue was converted
to `bach_catalogue.yaml` on 2026-07-30 (BWV-sorted, `section`/`genre` added, the dead
`DB ids` column dropped), and the hand-written Coverage header did not survive the
move -- a YAML list has no table headers to miscount and no separate tally to drift
from its own contents.

The counts the finding established are exactly what the converted file holds:
1,379 `work` + 271 `movement` + 251 `section` = 1,901 -- not the header's 1,917 with
267 sections. The spec's S9 note was updated to say so in the past tense.
