---
id: 0277
slug: the-workflow-result-comes-back-by-value-so-the-return-path-caps-slice-size-harder-than-the-args-path-did
severity: high
disposition: open
scope: src/analysis/workflows, tools/analysis/dossier.py, .claude/skills/banalyser
rules: [E007]
blocked_by: []
---

# The workflow RESULT comes back by value, so the return path caps slice size harder than the args path ever did

## Repro

[#0276](0276-args-json-handoff-does-not-scale-past-a-small-slice.md) fixed the hand-off INTO a
workflow: `args` is now `{repo_root, slice}` and the launch value fell from 60,908 bytes to 92.
The hand-off OUT is untouched and is the same defect mirrored. Each workflow ends

```js
return { ...result, dossier }
```

and that value reaches the CALLER, which must then write it to `<kind>_result.json` so
`dossier.py` can render it (SKILL.md §4). Nothing between the workflow and the file is
mechanical: the caller materialises the whole result in its context and re-emits it.

Measured 2026-08-05 on the committed inventions pair — **15 movements**, the smallest slice
the harness has:

```
data/mined/inventions/opening_result.json   154,572 bytes compact  (160,116 on disk)
  profiles   70,369    15 rows      4,691 bytes per movement
  vocab      42,754
  taxonomy   11,076
  reuse      11,286
  dossier    11,051
  verds       7,962
data/mined/inventions/form_result.json      147,759 bytes compact  (153,695 on disk)
  profiles   69,497    15 rows      4,633 bytes per movement
```

The per-movement term is the one that scales. At the preludes' 92 movements the profiles
alone are ~431KB and the whole result ~515KB, **twice per run** at `grammar` depth — against
the 60,908 bytes that #0276 called unreachable. So the args fix did not make a 92-movement
banalysis cheap; it moved the wall from the front of the run to the back, where the cost is
now paid after ~103 agents have already been spent rather than before.

## Why this is a defect and not a cost

The same three reasons #0276 gave, and the first is worse here.

1. **It is transcription, and nothing downstream can detect a slip.** `dossier.py` validates
   the result through `contract/contract_schema.py`, which asserts every declared field is
   PRESENT — it does not and cannot check that a profile's `head_gesture` still says what the
   agent said. A structurally intact result with one mangled sentence renders a plausible
   dossier. That is exactly the hazard #0276 was filed about, on the other side of the run.
2. **The expensive half is spent before the wall is met.** A payload too big to hand over
   fails at launch, for nothing. A result too big to write back fails after every agent has
   run, and the analysis is then only recoverable out of the runtime's own
   `journal.jsonl` — an internal transcript format, not an artefact the harness owns.
3. **It is the reason a 96-movement run stays expensive after #0276.** Reporting the args fix
   as "the preludes are now reachable" without this would be a false clean bill: the launch is
   O(1), the return is not.

## Repair candidates (not yet ruled)

- **The Synthesis phase writes the file itself** rather than returning it — the agent already
  receives `JSON.stringify(result)` to write prose from, and it has file tools, so it could
  write `<DIR>/<kind>_result.json` and return only a path plus a byte count the script asserts
  against. The likely shape, and the smallest change.
- **Each phase's agent writes its own fragment** beside the payload (`profiles/<n>.json`, one
  per movement, as `payload/feats/<n>.json` already is), with a deterministic Python assembler
  building the aggregate. Symmetric with the #0276 design — no model ever handles the whole —
  but it needs its own decisions: where the fragments live, whether they are committed, and how
  the assembler validates a partial set.

The second is the honest mirror of #0276 and the first is what an afternoon buys. Neither is
ruled here.

## What this does NOT block

The #0276 fix stands on its own evidence and does not depend on this: the launch value, the
byte-identical payload regeneration, and the loader's reject fixtures are all measured on the
input side. What this bounds is the *dossier* leg — producing `<kind>_dossier.md` /
`<kind>_result.json` for a large slice — which is why the preludes still have none.
