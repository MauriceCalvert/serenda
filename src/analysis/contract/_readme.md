# analysis / contract

The analysis harness's **output contract**. A workflow does not hand back a free-form blob:
it hands back a validated record whose shape is frozen here, so a consumer can rely on the
fields without re-reading the producer.

- `contract_schema.py` — load a workflow result and validate it against its declared schema.
- `schema_form.py` — the form-workflow result contract (frozen dataclasses).
- `schema_opening.py` — the opening-workflow result contract (frozen dataclasses).
- `dossier.py` — render a validated result to a readable prose dossier.

## Outputs

A validated result object for downstream code, and — from `dossier.py` — a prose dossier
written to the path given on its command line.
