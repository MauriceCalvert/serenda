---
id: 152
slug: converge-two-figuration-planners
severity: low
scope: src/composition_model/fortspinnung_model.py, src/composition_model/fortspinnung_sections.py, src/composition_model/fortspinnung_grid.py, src/figuration/fortspinnung/, src/composition_model/figuration.py
rules: [A007, A008, D005]
blocked_by: []
disposition: open
---

# Converge the two figuration planners (fortspinnung tower vs figuration form)

genre_taxonomy.md §7 "Debt & risks" names it: the figuration model and the
fortspinnung tower **each own a planner/journey**, and "a later convergence
finding should fold the tower's engines into the figuration form's planner so
the two idioms share one spine." Phase 1 deliberately co-located rather than
converged ("do not let Phase 1 balloon"), and the convergence was never
ticketed. This is that ticket.

## What has already been resolved (the plan-first split, 2026-07-11)

The tower no longer REVERSE-ENGINEERS a `FormalPlan` from a finished render.
`compose_full_prelude` is split into `plan_full_prelude` -> `TowerPlan` (cheap,
no note render) and `render_full_prelude`; the registry's three planning seams
call the cheap plan and only `render_body` renders (once), so planning precedes
rendering (A008), the grid and the notes derive from one plan, the length is
read off the plan (`close_end`, no render), and the executor asserts its close
matches the plan-predicted end. The whole-tower recomposition dropped from up to
4x per piece to 1x. Byte-identical (fortspinnung_*_42 pinned).

## What remains (the actual convergence)

The two planners are still SEPARATE representations:

- The **figuration form** plans at the BAR-quantised `FigurationSpec`
  (start_bar/bars/from_key/progression) over a shared `HarmonicGrid`, rendered by
  the shared figure engine (figure-family idioms).
- The **fortspinnung tower** plans at the CHORD-grained `PlanStep` (its own
  key/engine-step/texture/figure per chord, keys changing mid-bar on a 5/16
  grid), with its own journey (`grand_journey` / forms.yaml tours), its own
  engine library, and its own bespoke close.

They do not share a spine. `FortspinnungModel.build_sections` therefore emits ONE
whole-piece placeholder `FigurationSpec` and builds the modulating grid per
`PlanStep` out of band, because a per-key-run bar tiling trips R016
section-boundary faults (#0122): the tower's off-bar 5/16 harmonic rhythm crosses
bar-quantised tile edges.

## Repro / observable

`compose_fortspinnung(home_key="C", seed=42)`: `result.plan.figurations` is a
single span `[FigurationSpec(start_bar=1, bars=total_bars, progression=(1,)*N)]`
(placeholder, not real sections), and the tower's journey/engine/texture planner
(`figuration/fortspinnung/plan.py`, `forms_recipe.py`, `engine_library.py`) is
wholly disjoint from `composition_model/figuration.py`'s `_figuration_spans` +
`plan_figuration_progression`. Two planners, one Form.

## Resolution path (design, ear-gated + byte-sensitive)

Either enrich the shared section/grid domain vocabulary so a `FigurationSpec` +
`HarmonicGrid` can carry chord-grained, off-bar, texture-bearing content (touches
`common.domain`, the shared planner and the checker), and re-express the tower's
plan through it; OR keep the tower's `PlanStep` stream as the idiom's native plan
and accept two planners as the ear-approved status quo. The first is the real
convergence and the "balloon" Phase 1 refused; the second is where the code is
today. Any move MUST preserve the ear-approved fortspinnung_*_42 pitches.

## Related

- **#0123** (open) — verbatim interior laps — is a defect INSIDE the tower's
  private planner (`plan.py` `_spin`/`_leg`), exactly the machinery a convergence
  would fold in; fix it in whichever planner survives.
- **#0122** (open) — seam parallel perfects / the R016 boundary faults that made
  a per-key-run tiling infeasible and forced the single placeholder span.
