---
id: 0205
slug: spec-catalogue-movement-row-count-wrong
severity: low
disposition: implemented
scope: docs/Tier3_Design
rules: []
blocked_by: []
---

# canonical_corpus_spec.md §9 claims "only 248 rows are movement rows" — the count is 271

## Repro

Count the `movement` rows in the body tables of
`docs/Tier6_Reference/bach_catalogue.md` (the `Kind` column of the 16 tables):

```bash
python -c "import re,io; t=io.open('docs/Tier6_Reference/bach_catalogue.md',encoding='utf-8').read(); print(sum(1 for l in t.splitlines() if re.match(r'\|[^|]*\| movement \|', l)))"
```

Result: **271**. `canonical_corpus_spec.md` §9 states: *"only 248 rows are
`movement` rows"*.

No natural slice of the catalogue reproduces 248 either (measured 2026-07-28,
full-parse of all 16 tables): single-token movement keys 260; single-token outside
the Anh section 251; plain `N/N`-shaped rows 258; distinct movement keys 204;
distinct `N/N` keys 192; rows with a work-row parent 260. Nearest are 251 and 258;
248 matches nothing, so it appears to be a stale or mis-transcribed figure rather
than a differently-sliced true one.

## Impact

Low. The caveat's *direction* is right and in fact understated — none of the nine
works the population design must split (825, 1007, 1067, 846, 147, 1080, 971, 988,
1046) has usable per-movement rows at all (846/1 and 988/1 are Anna-Magdalena
cross-references, not movement listings; 147/1080/1046 have only versioned work
rows). The wrong constant does not change any design decision, but the spec is the
operator-confirmed authority and doc drift is a defect.

## Fix

Correct "248" to "271" in `canonical_corpus_spec.md` §9. **Done**: §9 now states the
full census (1,379 work / 271 movement / 251 section) and cites the population design,
which owns the measurement (`canonical_corpus_population.md` §0).

## Provenance

Found 2026-07-28 by the canonical-population design measurement sweep (catalogue
census agent, full parse of every table row).

## Resolution

`canonical_corpus_spec.md` S9 now reads 271, with the 248 figure noted as corrected.
Confirmed against the converted catalogue 2026-07-30: `bach_catalogue.yaml` holds
1,379 `work` + 271 `movement` + 251 `section` = 1,901 records, and those counts are
now structural rather than hand-written, so the claim cannot drift from the file
again. `canonical_catalogue_test.check_real_catalogue_parses_to_the_measured_shape`
reads the real file.
