# analysis / workflows

The harness's **workflow definitions** — the scripted analysis passes an operator invokes.
Each declares the moves to run and the shape of the result, which is then validated against
the frozen contract in `analysis/contract/`.

- `form.js` — the whole-piece form workflow.
- `opening.js` — the opening / head-gesture workflow.

`analysis/run.py` prepares the argument payload these consume.

## Outputs

A validated workflow result matching `schema_form.py` or `schema_opening.py`, which
`dossier.py` can render to prose.
