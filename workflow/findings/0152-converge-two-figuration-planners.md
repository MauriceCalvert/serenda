---
id: 152
slug: converge-two-figuration-planners
severity: low
scope: src/composition_model/fortspinnung_model.py, src/composition_model/fortspinnung_sections.py, src/composition_model/fortspinnung_grid.py, src/figuration/fortspinnung/, src/composition_model/figuration.py
rules: [A007, A008, D005]
blocked_by: []
disposition: implemented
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

## Resolution (2026-07-12, s/fs-converge — bounded shared-spine convergence)

Operator scope ruling: **bounded shared-spine**, not the full balloon. The two
figuration idioms now share ONE spine and ONE render path; the tower's
chord-grained tour/engine/head-rider planner stays the idiom's native content
behind a clean, honest boundary.

**What the goal required that a naive "one planner" does not address (stated up
front, Designing rule):** the two *note generators* are genuinely different idioms
— the tower is a perpetual head-rider on a 5/16 grid with per-chord
dialogue/suspension; the figure engine tiles bar-quantised figure-family cells.
Fusing the note generation *changes the pitches*, so a single fused planner is
impossible byte-safely. The achievable, canonical convergence is therefore a
shared SPINE with the tower's idiom logic as a first-class citizen behind it — the
"balloon" (hoisting the tower's chord-grained logic up into the bar-quantised
figure engine, and making the checker's sections Fraction-grained) was declined as
high-cost / high-risk / zero-audible-payoff on a severity-low pure refactor.

**Changes (all byte-identical on the fortspinnung note stream):**

1. **First-class `continuous` section** (`common.domain_plan.FigurationSpec`): a
   new `continuous: bool` marks a through-composed span whose harmony lives in the
   `HarmonicGrid`, not in a per-bar `progression`. `__post_init__` asserts
   `continuous ⟹ empty progression`, so the pre-#0152 `(1,)*total_bars` placeholder
   **lie** cannot creep back. `fortspinnung_sections.figurations` now emits one
   honest `continuous=True, progression=()` span.
2. **Unified render path**: `FigurationModel.render_body` is now idiom-AGNOSTIC —
   it loops `plan.figurations` and renders a `continuous` span via
   `render_continuous_section` (the tower events over the modulating grid) and a
   bar-tiled span via the shared figure engine. The special-cased
   `FortspinnungModel.render_body` bypass is retired to an unreachable guard;
   `FortspinnungModel` now contributes PLANNING seams only.
3. **Defensive guard**: `_figuration_bar_proto` asserts `not continuous` — a
   continuous span (grid-driven) must never reach the bar-quantised proto builder.

**Byte-identity proof:** the full C/42 note stream (pitch, onset, duration, voice,
degree) sha1 is unchanged pre/post — `62d5c0c707db989f3e5885222527f389b2005fce` —
i.e. identical to the ear-approved `fortspinnung_C_42`. Signature unchanged: 537
notes / 27 bars / 0 shared cadences / 70 grid slots / 6 faults; `fig[0].continuous`
= True, `progression` = (). The spread (G/42, F/42, A/43, Am/43, C/43, D/1000) all
compose to well-formed continuous plans.

**Tests:** 51 fortspinnung/periodic + 101 broader (compose, formal_planner, driver,
harmonic_planner, prelude, vector/idiom) pass; lawcheck clean on all touched files.
Falsifiable fixtures added in `fortspinnung_model_test.py` (the continuous span is
one whole-piece continuous span; a continuous spec WITH a progression is rejected;
a continuous span fed to the bar-proto builder raises).

**Residual (intentional debt, S7):** the tower's chord-grained tour/engine/journey
planner and its bespoke close remain native behind the continuous-section boundary.
Folding that logic into the bar-tiled figure engine is the declined balloon; it
cannot be done without changing the ear-approved pitches. **#0123** (verbatim
interior spin laps) is untouched — it is ear-gated and pitch-changing, out of scope
for this byte-identical refactor.
