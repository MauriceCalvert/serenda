# analysis / workflows

These workflow definitions turn prepared slice evidence into whole-piece form readings or opening-gesture readings. Each phase has a result contract under `analysis/contract/`. The runner validates the prepared payload before sending any work to a model.

- `form.js` — the whole-piece form workflow.
- `opening.js` — the opening / head-gesture workflow.

`analysis/run.py` prepares the argument payload these consume.


## Run with the Codex CLI

Prepare the slice with `tools\analyse.cmd` or reuse its validated payload. Run either workflow
from the checkout that owns it. `--workers` bounds the number of simultaneous model calls.

```powershell
.\tools\analyse.cmd --catalog BWV --genre invention --name inventions --sample 3 --out output\form-analysis\inventions
node tools\analysis\run_workflow.mjs --kind form --slice-dir output\form-analysis\inventions --workers 2 --resume
node tools\analysis\run_workflow.mjs --kind opening --slice-dir output\form-analysis\inventions --workers 2 --resume
```

The runner validates the payload with the existing checker. It reads the roster directly and
runs the original JavaScript phases. Codex runs at low reasoning effort with read-only
sandboxing. The runner attaches the evidence requested by each phase because a standalone
model session can be unable to read the checkout. Opening reuse receives the source files
named by the existing prompt and the current Form registry.

Each successful profile becomes `profiles/<kind>/<id>.json` immediately. It records the
catalogue address, the corpus movement ID, an input fingerprint, and the structured profile.
`--resume` reuses profiles whose prompts, schemas and inputs match. Synthesis and verification
run again. The bounded slice result and the existing dossier renderer still produce
`<kind>_result.json` and `<kind>_dossier.md`.

## Evidence from the earlier runs

The full Python engine still covers digests, labelled device detection, gesture mining,
decoration, relations, figure recipes and invariant cells. Its bar-span evidence preserves
where devices coincide. The mined device schedule orders device starts, so its bigrams can
include simultaneous or nested activity.

The historical invention run produced fifteen individual form profiles before the return
contract changed. The original bundle can be read with
`git show 2900db5cd:data/mined/inventions/form_result.json`. Its identifiers belong to that
historical run. The current prelude payload has 91 movements and the saved prelude form
result records a 92-movement roster and 15 profiles. Keep those populations attached to
their original evidence.

## Outputs

A validated workflow result matching the form or opening contract in
`analysis/contract/`, which `tools/analysis/dossier.py` renders to prose.
