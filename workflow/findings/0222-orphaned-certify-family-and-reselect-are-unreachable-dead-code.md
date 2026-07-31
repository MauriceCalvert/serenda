---
id: 222
slug: orphaned-certify-family-and-reselect-are-unreachable-dead-code
severity: low
disposition: open
scope: corpus/tools/canonical
rules: [A007]
blocked_by: []
---

# Eight `certify_*` modules, `canonical_reselect.py` and `encoding_quality.py` are unreachable

## What

The entity-model repoint (this branch) wired `certify_fields`, `certify_decoration` and
`certify_interpret` into `canonical_certify.certify()` as invariants 11, 13 and 14. Eight
older `certify_*` modules were left untouched and are now provably unreachable, along with
one tool and one module that only they and it import:

| module | state |
| --- | --- |
| `certify_agreement.py` | not registered; references the retired `movement_segment` pass |
| `certify_counts.py` | not registered; recounts `tEncoding.notes`/`tracks`/`channels` |
| `certify_junk.py` | not registered |
| `certify_structure.py` | not registered |
| `certify_selection.py` | not registered; expects `only_encoding`, the writer produces `only_file` |
| `certify_loss.py` | not registered |
| `certify_recount.py` | not registered |
| `certify_determinism.py` | not registered |
| `tools/corpus/canonical_reselect.py` | **unimportable** — imports the vanished `select_canonical` and `encoding_quality.measure_quality` |
| `encoding_quality.py` | **unimportable** — imports the vanished `quantise_streams.source_shortfalls`; its only importer is `canonical_reselect` |

## Repro

```bash
.venv\Scripts\python.exe -c "import corpus.tools.canonical.encoding_quality"
```

fails with `ImportError: cannot import name 'source_shortfalls'`. And:

```bash
grep -rn "check_agreement\|check_counts\|check_junk\|check_structure" src tools tests
```

returns nothing outside the modules' own definitions — `canonical_certify.certify()` runs
exactly `_inv1_roster .. _inv10_no_vpiece` plus the three layer gates.

## Why this was not fixed here

Deliberately out of the repoint's scope, and **deletion is not obviously safe**. Being
unreachable proves these modules do not RUN; it does not prove that every rule they state
is covered by the surviving invariants. `canonical_certify`'s own docstring records the
principle that governs the decision — half the old battery checked failures the entity
chain now makes structurally impossible, and *"keeping them would have read as coverage"* —
but applying it needs a check-by-check read, not an import-graph argument.

`encoding_quality` is a different case: it is the retired per-ENCODING quality vector, whose
successor `movement_quality.measure_quality` is live and in the chain. It is dead by
succession rather than by neglect, and it goes when `canonical_reselect` does.

## Proposed resolution

For each of the eight, read its check list and confirm every rule it states is either
(a) structurally impossible under the entity chain, or (b) covered by an invariant that
runs. Delete on that basis, and register anything that survives the read. Retire
`canonical_reselect.py` with `encoding_quality.py`: `canonical_build.py` already exposes
`select_preferred(..., adopt=adopt)` behind `--adopt`, so a second selection entry point is
an A007 duplication that has already drifted once (`only_encoding` vs `only_file`).
