---
id: 94
slug: model-snapshot-gate-is-opt-in
severity: low
scope: tests/cs_solver_model_snapshot, workflow
rules: [A005, D010]
blocked_by: []
disposition: implemented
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

## Resolution

Made the model-snapshot order-golden compare ALWAYS-ON in the default suite,
matching the `cs_byte_identity_guard_test.py` convention (the COMPARE runs
unconditionally; only the REGEN is env-gated). No pre-commit hook is needed —
this is the structurally stronger option: a contributor constraint-emission
re-order now fails a plain `python -m pytest tests/` / `runtests.cmd` run, in
CI, and in any worktree, with no env-var ceremony and no hook-install step
that a fresh checkout would silently lack.

Changes in `tests/cs_solver_model_snapshot_test.py`:
- `check_model_snapshot_matches_golden` no longer skips on absent
  `SERENDA_MODEL_SNAPSHOT`; it always runs and compares against the committed
  golden. The compare logic is factored into a shared
  `_assert_text_matches_golden(case, text)` so the always-on guard and the
  falsifiability fixture drive ONE comparison path (A007).
- Regeneration split into its own env-gated case
  `check_regenerate_model_snapshot_goldens` (gated on
  `SERENDA_REGEN_GOLDENS=1` only — `SERENDA_MODEL_SNAPSHOT` is no longer
  required to regen). Module docstring updated (doc drift is a defect): the
  former "OPT-IN ... SERENDA_MODEL_SNAPSHOT=1" paragraph now documents the
  always-on behaviour and the `SERENDA_REGEN_GOLDENS=1`-only regen recipe.

Falsifiable fixture (CLAUDE.md): `check_default_gate_rejects_a_reordered_model`
captures a real model, asserts it matches the golden, then re-orders two
adjacent `constraints {` blocks (via `_reorder_two_constraints`) and feeds the
result through the SAME `_assert_text_matches_golden` the default suite runs,
asserting it raises. Because that comparison is itself unguarded, a passing
self-test proves a real re-order would turn the default suite RED. Verified
empirically: temporarily swapping `add_min_equality`/`add_max_equality` emission
order in `solver.py` made all 5 `check_model_snapshot_matches_golden` cases FAIL
under a plain `pytest` run (they would have SKIPPED before); reverting restored
green, byte-identical to HEAD.

Byte-identity: no `src/` change; the snapshot goldens are untouched (a
`SERENDA_REGEN_GOLDENS=1` regen reproduces them byte-for-byte). No engraved
`.note` is affected.

Default run: `17 passed, 1 skipped` (the skip is the env-gated regen case).
`workflow/tools/validate.py`: OK.
