# corpus / tools / bach_clean

The **remnant of the retired `bach_clean` fork**. The fork model and its decoration stack were
deleted when the canonical corpus replaced them; `bach_clean.db` no longer exists and is not
rebuilt.

- `dbio.py` — the DB-IO shell of that pipeline, the imperative edge kept out of the pure core.

Historical only. Any cleaning work now happens over `canonical.db`, through the
`corpus/tools/canonical/` pipeline.

## Outputs

None. The DB this wrote is retired.
