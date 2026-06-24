---
id: 94
slug: model-snapshot-gate-is-opt-in
severity: low
scope: tests/cs_solver_model_snapshot, workflow
rules: [A005, D010]
blocked_by: []
disposition: open
---

# The CP-SAT model-snapshot order-gate runs only under SERENDA_MODEL_SNAPSHOT=1

## Repro

`tests/cs_solver_model_snapshot_test.py` is the byte-identity instrument that
catches a CP-SAT constraint/term re-order even when the engraved `.note` is
unchanged (the order golden under `tests/golden/cs_model_snapshot/`). But the
golden-compare cases are gated on the env var `SERENDA_MODEL_SNAPSHOT=1` and
are SKIPPED in a plain `python -m pytest tests/` / `runtests.cmd` run. So the
default commit/CI path does not enforce model-order byte-identity — only the
coarse `.note` guard (12 inputs) runs, and a re-order among contributors that
are inert on those inputs would pass undetected.

## Why it matters

The Wave-4 contributor-protocol refactor
(`docs/Tier3_Design/wave4_contributor_spec.md`) relocates CS-specific model
contributions and relies on the model-snapshot as the per-step proof. Between
the explicit `SERENDA_MODEL_SNAPSHOT=1` runs the orchestrator performs, an
intermediate commit could land an order regression the default suite misses.

## Suggested fix

Wire `SERENDA_MODEL_SNAPSHOT=1` into the pre-commit hook (alongside
`validate.py`) for the duration of the Wave-4 work, or make the order-golden
cases always-on if their cost is acceptable (they build CpModels, no full
render, so they are fast). Until then the gate is enforced only by the
orchestrator running it explicitly at each sub-wave — which is the current
mitigation, not a structural guarantee.
