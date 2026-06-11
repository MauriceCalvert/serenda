---
id: 1
slug: r014-relaxation-order-hardcoded
severity: medium
disposition: implemented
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

## Resolution

Implemented 2026-06-11 (v1_4_plan M2, OD-7 ruled in scope). The
weight migration half landed earlier as data/rules/sg_tunables.yaml
(lab session, 2026-06-11). This change adds the ordering half:
`subject_generator/relaxation.py` loads data/rules/relaxation_order.
yaml — previously a LEGACY file nothing read — and sg_constants
calls `assert_r014_ordering` at import, i.e. on every compose,
sweep subprocess, and lab shadow run. The guard asserts (1) the
file mirrors R014's eight tiers exactly (ids per tier, ascending
order), so the data cannot drift from laws.md silently; (2) no
tunable softens a never-relax class (tiers 1-3) into a weight; (3)
every sg penalty knob mapped to an R014 class (SG_PENALTY_TIERS —
today oscillation_penalty -> tier 5) is a non-negative integer and
cross-tier magnitudes are monotone with severity. The map activates
pairwise as more R014 classes gain knobs; it directly guards the
OD-2 calibration moves. Fixtures in tests/relaxation_test.py
include rejection cases (softened hard class, negative penalty,
missing mapped knob).
