# analysis / worksets

**Work-set declarations** — one YAML per corpus slice, naming which composer DB and which
pieces an analysis pass runs over. A work-set is the unit of every mining and measurement
move: nothing in the harness analyses "the corpus", it analyses a named, reproducible slice.

- `bach_concerto.yaml`, `bach_invention.yaml`, `bach_prelude.yaml`, `wtc_prelude.yaml` — the
  Bach slices.
- `rameau_clavecin.yaml`, `telemann_fantaisie.yaml` — the non-Bach slices.

Read by `analysis/io/worksets.py`, which resolves a declaration to a concrete piece list.

## Outputs

None — declarative input. The resolved piece list is what downstream passes act on, and it is
committed alongside discovery results (`corpus_ids.json`) so a run can be reproduced.
