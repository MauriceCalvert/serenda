# analysis / contract

The analysis harness's **output contract**. A workflow does not hand back a free-form blob:
it hands back a validated record whose shape is frozen here, so a consumer can rely on the
fields without re-reading the producer.

- `contract_schema.py` — load a workflow result and validate it against its declared schema.
- `schema_form.py` — the form-workflow result contract (frozen dataclasses).
- `schema_opening.py` — the opening-workflow result contract (frozen dataclasses).

The renderer is an entry point and lives outside this package
(`tools/analysis/dossier.py`, A010): it validates a result through `contract_schema.py`
before rendering, so a malformed result fails at the contract rather than producing a
plausible-looking dossier.

## Outputs

A validated result object for downstream code. The committed record of a run is the dossier
convention in `analysis_harness.md` §15a — `<kind>_dossier.md` + `<kind>_result.json` in
`data/mined/<slice>/` (re-homed 2026-08-04), beside the `provenance.json` whose corpus stamp
tells a later reader which corpus generation the claim describes.
