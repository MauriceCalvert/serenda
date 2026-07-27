---
id: 199
slug: specified-constraints-never-enforced
severity: medium
disposition: open
scope: subject_generator/theory
rules: [A007, E008]
blocked_by: []
---

# Three specified constraints exist as constants but are never enforced

Found by the `src/` dead-code sweep (vulture + module-reachability). These three
constants are **defined, documented in a live spec, and read by nothing**. Unlike
the rest of the sweep's haul they were NOT deleted: a constant that a spec demands
but no code consumes is an unimplemented constraint, not cruft. Deleting it would
silently retire the requirement.

| constant | defined | specified in |
|---|---|---|
| `KAD_MIN_NOTES` (2) | `src/theory/sg_constants.py:76` | `docs/Tier2_Architecture/subject_architecture.md:228`, `src/subject_generator/rules.md:162,408` |
| `FORT_MIN_NOTES` (3) | `src/theory/sg_constants.py:77` | `docs/Tier2_Architecture/subject_architecture.md:227`, `src/subject_generator/rules.md:162,409` |
| `MIN_INDEPENDENCE_THRESHOLD` (0.50) | `src/subject_generator/subject_scorer.py:51` | `docs/Tier4_Specs/subject_scorer.md:49,327` |

## Repro

```sh
git grep -w -c KAD_MIN_NOTES -- '*.py'          # 1 -- the definition, nothing else
git grep -w -c FORT_MIN_NOTES -- '*.py'         # 1
git grep -w -c MIN_INDEPENDENCE_THRESHOLD -- '*.py'   # 1
```

Each is a single hit: the assignment. No solver constraint, no scorer rejection,
no test references any of them.

## What the specs claim

- `subject_architecture.md` S? : "Fortspinnung at least `FORT_MIN_NOTES` (3), the
  Kadenz at least `KAD_MIN_NOTES` (2)." The subject solver therefore admits a
  1-note Fortspinnung or a 1-note Kadenz today, both of which the architecture
  says are illegal.
- `subject_scorer.md:327`: a candidate is rejected when
  `result.cell_independence <= MIN_INDEPENDENCE_THRESHOLD`. No such rejection
  exists in `subject_scorer.py`, so cell-dependent subjects survive scoring.

## Resolution options (operator's call)

1. **Implement** — wire each constant into the constraint/rejection the spec
   describes, with reject fixtures (E007: a validator that has never failed proves
   nothing). This is the reading that keeps the specs true.
2. **Retire** — if the constraints were deliberately dropped, delete the three
   constants AND the spec paragraphs in the same commit (doc drift is a defect).

Do not do neither: the current state is a silent doc/code disagreement.

## Related

Swept in the same pass (deleted, not filed): `src/common/tempi.py` +
`tempi_vocabulary.py` (the *rejected* bpm-to-word direction per archived finding
0022/0065), `src/episode/span_builder.py`, and 17 unreferenced constants.
