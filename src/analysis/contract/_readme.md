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
convention in `analysis_harness.md` §15a — `docs/Tier3_Design/<slice>_analysis/` holding the
dossier, the result, the args AND the corpus stamp, without which a later reader cannot tell
which corpus generation the claim describes.
