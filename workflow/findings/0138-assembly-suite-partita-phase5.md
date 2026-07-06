---
id: 138
slug: assembly-suite-partita-phase5
severity: medium
scope: src/publisher, tools/compose.py, data/taxonomy/legality.yaml
rules: [A006]
blocked_by: [137]
disposition: implemented
---

# Phase 5: the assembly container (suite / partita)

genre_taxonomy.md Phase 5 (ruled in scope, §9.4) is the endgame: a `suite` /
`partita` container that sequences movements, each its own (occasion, form, idiom)
triple, with key-unity + inter-movement contrast (genre_pluralism.md §5). It sits
**above** the Form axis — no model surgery — but it does need a movement-sequencing
driver and an assembly output bundle.

The `assembly` Form and the `suite`/`partita` occasions are already placed in the
legality matrix (`forms.assembly.legal_idioms: []` — a container takes no idiom of
its own; each movement resolves its own triple). Selecting one today throws
(`get_model('assembly')` — not a model; the assembly is orchestration above the
Form axis, not a spine grammar).

## Repro

`python tools/compose.py --occasion suite` → the vector resolver pins
`(suite, assembly, idiom=None)`, then the driver has no assembly orchestrator.

## Scope

- An assembly orchestrator (likely in the publisher layer or a new `assembly/`
  package, A006/A008 — imperative shell) that composes a list of movements
  (allemande–courante–sarabande–gigue for a classic suite; free order for a
  partita), enforces a shared home key with per-movement mode/contrast, and bundles
  them. Blocked by nothing structurally, but best after Phase 4 (finding #0137) so
  a suite can include sectional movements (an overture-led suite).

## Resolution

The assembly layer is built above the Form axis (no model surgery):
`src/assembly/suite_composer.py` `compose_suite()` sequences a movement list
(data: `data/taxonomy/suites.yaml`, A003) through the shared `compose()` driver,
binding KEY UNITY (one home key across all movements) and INTER-MOVEMENT CONTRAST
(distinct occasions/forms), each movement at a decorrelated per-movement seed
(A005). Shipped: suite = allemande-courante-sarabande-minuet; partita =
prelude-allemande-sarabande-gavotte (all shipped, fault-clean movements). `compose.py`
routes an assembly occasion (`--occasion suite`/`partita`) to the suite composer,
writing each movement to `out/N_<movement>/`. `tests/assembly_test.py` pins the
movement order, key unity, fault-clean movements, and rejects an unknown assembly.
Gigue and the unusual-metre dances join the suites once their presets ship
(finding 0136). `--publish` for a whole suite is a follow-on.
