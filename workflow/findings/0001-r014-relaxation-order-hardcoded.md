---
id: 1
slug: r014-relaxation-order-hardcoded
severity: medium
disposition: open
scope: subject_generator
rules: [R014, A001]
blocked_by: []
assignee:
---

## Problem

R014 mandates that the constraint-relaxation hierarchy "must be
configurable data, not embedded if-chains (A001)". In the subject
generator the hierarchy lives as hard-coded numeric penalty weights:
`ObjectiveWeights` defaults and call-site constants in
`src/subject_generator/objective.py` and `solver.py` encode the
relaxation order implicitly through penalty magnitudes. A penalty
tuning is an if-chain in numeric space.

## Repro

Read `src/subject_generator/objective.py` (ObjectiveWeights
construction sites): weights are Python literals, not loaded from
`data/`. Contrast with the episode solver, which already does this
correctly (`data/episode/solver_config.yaml`, ~30 externalised knobs).

## Impact

Re-tuning the relaxation order requires code edits; the de-facto
hierarchy can drift from the R014 priority list silently, and there is
no single place to audit whether the weights respect the mandated
ordering.

## Fix sketch

Promote the subject-generator objective/penalty weights to a YAML file
mirroring `data/episode/solver_config.yaml`, with the R014 ordering
expressed explicitly and a load-time assertion that weight magnitudes
respect it.
