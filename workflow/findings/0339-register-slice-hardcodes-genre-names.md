---
id: 339
slug: register-slice-hardcodes-genre-names
severity: medium
disposition: open
scope: planner.register_driver_step
rules: [M010]
blocked_by: []
---

## Problem

New campaign code hard-codes genre names (`src/planner/register_driver_step.py`):

```python
_REGISTER_SLICE: dict[str, str] = {"prelude": "preludes", "invention": "inventions"}   # :31
...
if plan.genre == "canon":                                                              # :42
```

`plan.genre` is the `data/genres/` roster value (`driver_pipeline.py` sets it from
`brief.genre`). M010: a genre is data — code naming one is coupled to the most volatile layer in
the tree, and existing violations are "enumerated and cleared under their own finding, not
grandfathered by date"; this module is NEW (created at bf453a4b), so no grandfathering applies
at all. The M010 carve-outs fail here: these are roster genre names, not corpus labels, not
rejection fixtures. (`"canon"` is a named technique in M010's carve-out list, but line 42
compares it against the genre ROSTER value, so it rides the same fix.) Whether membership moves
to data or is enumerated was the E007 review-gate; **operator ruling 2026-08-28: move the slice
membership into the genre YAML** (the `schedule_type` pattern — a declared key resolved into
the plan, read by the driver; no genre string in code).

Found by the 2026-08-28 multi-agent adversarial review (0db021cf..8b42434c); CONFIRMED by an
adversarial verifier (baseline absence, no enumerating finding, carve-outs checked).

## Repro

`git grep -n '"prelude"\|"invention"' src/planner/register_driver_step.py` — lines 31 and 42 as
above; no `# lawcheck:` justification, no finding enumerates the module.

## Coverage

`check_m010`/lawcheck coverage of this site: none flagged it (`--new-only` ran clean at the S1
gate per §13.8 — worth checking why the checker missed a roster genre string in new code, and
whether that is a checker scope gap).

## Impact

Renaming or splitting a roster genre silently changes which pieces get a register authority;
the register slice membership — a musical/campaign decision — hides in a planner module instead
of the genre's own file.

## Fix sketch

Per the operator ruling: declare register-authority membership in `data/genres/<genre>.yaml`
(e.g. a `register_slice: preludes` key, plus whatever marks the canon degenerate path), resolve
it into the plan/brief the way `schedule_type` is resolved, and have
`run_register_plan` read the declared value — `_REGISTER_SLICE` and the `== "canon"` branch
deleted. Genre-name-free; adding a genre to the authority becomes a data edit.
