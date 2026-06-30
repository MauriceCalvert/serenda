# Component Map & Imitative-Coupling Classification

**Status:** analysis snapshot, 2026-06-30. Substrate for the planned refactor
into opaque, progressively-assembleable components (isolate from the imitative
path, then re-integrate in a deliberate order climbing periodic → … → imitation).

**Method / provenance:** derived from a six-agent read of the whole `src/` tree
plus targeted import greps (`subject_generator`, `exordium`, `entry`, `episode`,
CP-SAT). This document records *what is*, not the refactor plan. The refactor
plan (isolation order + unified interfaces) is a Tier-3 design doc to be written
on top of this; three decisions still gate it (deliverable scope, CP-SAT's fate,
interface ambition).

---

## 1. Central finding — most "imitative coupling" is a packaging accident

`subject_generator/` is **two things wearing one package name**:

1. **The imitative engine** — `generate.py`, `kopfmotiv.py`, `continuation.py`,
   `answer_generator.py`, `cells.py`, `cell_tables.py`, `codetta.py`,
   `objective.py`, `zones.py`, `layer1_harmony.py`, `transform.py`,
   `gestures.py`, and the **CP-SAT counterpoint solver**
   (`solver.py`, `countersubject.py`, `cs_contributions.py`, `solver_seam.py`).
2. **Foundational music-theory utilities** — `harmony.py` (key parsing,
   pitch-levels, spelling, `tie_suspensions`, safe-intervals), `metre.py`
   (`bar_length`, strong-beat, onset lists), `sg_constants.py`,
   `subject_writer.py` — which the **entire tree** imports.

The evidence that the pervasive coupling is to (2), not (1):

- `subject_generator.harmony` is imported by entry, scorer, cadence,
  `key_planner` (`key_planner.py:12`), `entry_planner` (`entry_planner.py:35`),
  `harmonic_planner` (`harmonic_planner.py:61`), `episode_planner`
  (`episode_planner.py:23`), `episode_renderer` (`episode_renderer.py:59`),
  `figuration/_skeleton` (`_skeleton.py:42`), `exordium_recipe`
  (`exordium_recipe.py:15`), `render_grids` (`render_grids.py:24`).
- `subject_generator.metre` is imported by scorer, cadence, `periodic`
  (`periodic.py:57`), `driver` (`driver.py:62`), `formal_planner`
  (`formal_planner.py:40`), `piece_checker` (`piece_checker.py:37`),
  `episode_planner`, `figuration/rhythm_budget`, `figuration_renderer`,
  `gait_renderer`, `ground_renderer`, `solver_types`, `melody_fill`.

Both are **pure music theory** — no imitative logic. They live inside
`subject_generator` only by history.

Meanwhile the genuinely imitative **logic** has exactly **two external
consumers**:

- `composition_model/imitative.py:167` — lazy `from subject_generator.generate
  import generate`.
- `exordium/exordium_writer.py:41` — `from subject_generator.generate import
  generate` (the audition tool).

And **CP-SAT is fully encapsulated**: `solver.py` / `countersubject.py` /
`cs_contributions.py` / `solver_seam.py` are imported only within
`subject_generator` (by `generate.py`). Nothing else in the tree touches it.

**Implication.** Hoisting the class-B utilities (below) out of
`subject_generator` into a neutral theory package severs ~90% of the apparent
imitative coupling with **zero behaviour change**. The genuinely hard isolation
surface is small and well-bounded (one assembly point: `imitative.py`).

---

## 2. Classified inventory

Classified by **coupling class** — the axis that matters for assembly. Each
component's real dependency on imitative *logic* is noted; "utilities only"
means it depends on class B (theory helpers), which carry no imitative logic.

### A — Shared contract (the interface currency)

| Component | Role | Imitative dep |
|---|---|---|
| `common/domain.py` | All frozen dataclasses (`Note`, `FormalPlan`, `HarmonicGrid`, the `*Spec`s, `GeneratedSubjectPair`, `GaitVariant`…) | none |
| `common/constants.py` | Tiered constants, flags, seed salts | none |
| `common/tempi.py`, `treatment_table.py`, `range_guard.py` | Tempo derivation, treatment map, range helpers | none |

### B — Theory utilities, mis-packaged inside `subject_generator` (the key lever)

| Component | Role | Imitative dep |
|---|---|---|
| `subject_generator/harmony.py` | Key parsing, pitch-levels, spelling, suspensions, safe-intervals | none (pure theory); depended on tree-wide |
| `subject_generator/metre.py` | Bar length, strong-beat, onset lists | none (pure theory) |
| `subject_generator/sg_constants.py` | Valid durations, scale tables | none |
| `subject_generator/subject_writer.py`, `subject_yaml.py` | Degree→MIDI helpers, YAML | none |
| `subject_generator/gestures.py::GestureSeed` | Gesture-seed dataclass (also used by `melody_core`) | type shared with the imitative engine; the *type* should hoist with B, the gesture-mining logic stays in the engine |

### C — Clean-reusable planner stages (depend on A + B only)

| Component | Role |
|---|---|
| `planner/formal_planner.py` | Master orchestrator, registry dispatch |
| `planner/key_planner.py`, `key_journey_resolver.py` | Key-bar journey, seeded jitter |
| `planner/arc_planner.py` | Tension curve, climax, register apexes |
| `planner/cadence_planner.py` | Cadence placement |
| `planner/harmonic_planner.py` | Functional harmonic grid, spelling **(one real leak — see §3)** |
| `planner/progression_planner.py` | Circle-of-fifths progressions |
| `planner/thematic_transform.py` | Invert / augment / diminish / retrograde on interval patterns |
| `planner/plan_invariants.py` | Coverage / overlap validators |

### D — Clean-reusable engines & services (principle-agnostic)

| Component | Role |
|---|---|
| `cadence/` (`cadence_policy`, `cadence_renderer`) | Slot→type→tells→template realisation; PAC/IAC/DC/HC/Phrygian, suspensions |
| `humanisation/` (9 files) | Deterministic performance pass; the singing-melody levers (`melody_legato`, `metric_articulation`, messa-di-voce) |
| `forces/playability.py` | Vertical / leap / string / harmonic vetoes (the gate a future chordal solve would need) |
| `scorer/evaluation_scorer.py` | Smoothness, harmonic quality, key-correlation dashboard (not a gate) |
| `checker/piece_checker.py` | Hard-fault gate (parallels D013, R015, R016, ranges) |
| `tracer.py` | Diagnostic `.trace` (D003) |
| `mix/` (`ensemble`, `instrument_mix`, `resolve`) | Render-layer mix plan |

### E — Reusable-but-LOCKED (general engines reachable only via the imitative path)

The highest-value assets for the rebuild: general, soft-cost, *musical* engines.
Coupling is **utilities-only** — none import subject-generation logic. The lock
is by **call-path** (only the imitative episode flow invokes them), not by
dependency.

| Component | Role |
|---|---|
| `episode/episode_solver` + `solver_path` + `solver_pair` + `solver_costs` + `solver_constraints` + `solver_types` | The **soft-cost counterpoint solver** (dual-path `_find_path` / `solve_episode_pair`, 13 melodic + 6 pairwise cost terms). The musical alternative to CP-SAT. |
| `episode/voice_leading.py` | Dissonance / crossing taxonomy (shared by the solver) |
| `episode/figure_select.py` | Diminution-figure engine (gap-fill, tiling, anti-planing, Rule-of-Three) |
| `episode/rhythm_transform.py` | Rhythm augment / diminish / dotted transforms |
| `episode/render_*` (`grids`, `knots`, `seams`, `follower`, `repetition`, `free_tail`, `solve`, `types`) | Episode realisation stack |
| `episode/episode_planner.py` | Sequential-episode planner (transposition, fragmentation schedule, drift-cap); imported by `imitative.py:41`, `section_builder.py:17`, and (one helper) `harmonic_planner.py:59` |

### F — Model-specific generators (one renderer per in-scope principle)

| Component | Principle | Status | Imitative dep |
|---|---|---|---|
| `figuration/gait_renderer.py` | Periodic (legacy gait) | live | utilities only |
| `figuration/melody_core/` (7 files) | Periodic (generative head-seeded line) | **gated** `SERENDA_PERIODIC_MELODY_CORE=1` | utilities only (+ `GestureSeed` type) |
| `figuration/ground_renderer.py` | Variation / ground | live, ear-accepted | utilities only |
| `figuration/figuration_renderer.py` | Figuration / prelude | live | utilities only |
| `figuration/_skeleton.py`, `rhythm_budget.py` | Shared render helpers for the above | live | utilities only |

### G — Imitative core (the machinery to isolate behind the interface)

| Component | Role | Status |
|---|---|---|
| `subject_generator/` generation logic | Subject / answer / CS content | parked (operator ruling) |
| `subject_generator/solver.py`, `countersubject.py`, `cs_contributions.py`, `solver_seam.py` | **CP-SAT** counterpoint (the airless route) | parked |
| `exordium/` (`recipe`, `section`, `writer`, `all_keys`, `checker`) | Exposition | parked |
| `entry/entry_renderer.py` | Subject-entry treatments (statement / inversion / stretto / fragmentation) | parked |
| `composition_model/imitative.py` | **The single assembly point** wiring G + E into the pipeline | parked |

### H — Assembly / shell (infrastructure)

| Component | Role |
|---|---|
| `driver.py` | End-to-end pipeline assembler (brief → `.note`/`.mid`) |
| `brief/brief_resolver.py` | Brief → `ResolvedBrief` |
| `composition_model/base.py` + `__init__.py` (registry) | The strategy contract (seams) + dispatch |
| `output/`, `exordium_writer` (as writer) | `.note` / `.mid` writers |

### I / J / K — Experimental, assets, unbuilt

| Component | Class | Note |
|---|---|---|
| `rtsf/` | experimental / parked | Chromatic fantasia prototype (Rohrmeier→Tymoczko→Schmidhuber→Farbood); own constants/data/tests |
| `POC/chain_poc.py` | experimental | proof-of-concept |
| `data/` (YAML rules/templates) | asset | the "rules are data" (A003) backing |
| `gestures/` | asset | mined per-composer vocab + extraction tools |
| `tools/`, `validation/` | tooling / dossier | CLIs; formal-verification dossier (Alloy, FMEA) |
| `src/chordal/` | **unbuilt** (0 files) | homophonic; charter-excluded (GP-1) |

---

## 3. The dependency edges that actually matter

Beyond the pervasive (and harmless) class-B utility imports, the real cross-edges
to be aware of for isolation are few:

1. **`imitative.py` is the sole assembly point.** It imports `exordium`
   (`:42`, `:43`), `entry.entry_renderer` (`:44`), `episode.episode_planner`
   (`:41`), and lazily `subject_generator.generate` (`:167`). Cutting / gating
   this one module detaches the entire imitative path from the pipeline.

2. **CP-SAT is encapsulated** inside `subject_generator` (used only by
   `generate.py`). It can be lifted or replaced as a unit without touching any
   other component.

3. **The episode engine (E) is locked by call-path, not dependency.** It is
   invoked only through imitative episodes (`episode_renderer.render_episode` is
   called by `driver.py:54`, but only produces notes when episodes exist, which
   only `imitative` creates). Its own imports of imitative-land are
   utilities-only. → To unlock the soft-cost solver for other principles, give it
   a driver that does **not** require a `GeneratedSubjectPair` — no dependency
   surgery needed.

4. **Two "clean" components reach into other classes — note before declaring them pure:**
   - `harmonic_planner.py:59` imports `episode.episode_planner._statement_span`
     (class C → class E). A small helper to hoist.
   - `entry/entry_renderer.py:30` imports
     `episode.render_grids.best_octave_shift_into_compass` (class G → class E).

5. **Shared types vs shared logic.** `GeneratedSubjectPair` appears in the
   signatures of the model seams (`generate_pair`, `build_sections`, …) as an
   *optional* type — `figuration`/`periodic`/`variation` pass `None`. That is
   type-level contract coupling (class A), not logic coupling; it does not block
   isolation.

---

## 4. What this implies for isolation (not yet the plan)

- The **base contract already exists** (class A): `common/domain` is the natural
  interface currency; the model-strategy seams in `composition_model/base.py`
  are an existing de-facto component boundary.
- The biggest, cheapest win is mechanical: **extract class B out of
  `subject_generator`** into a neutral theory package → classes C, D, E, F all
  become imitative-free at once.
- The **soft-cost solver (E)** is the prize — your musical alternative to the
  airless CP-SAT path — and it is unlocked by giving it a non-imitative caller,
  not by re-plumbing it.
- The imitative core (G) collapses to a small set behind **one assembly point**.
- **Hard constraint on any seam:** the cuts must fall along the pure-core /
  executor line (A005: RNG in the planner only; A008: functional core /
  imperative shell) and the byte-identity engraving boundary. An interface drawn
  across that line silently breaks determinism. Seams go where the architecture
  is already pure.

---

## 5. Open decisions gating the refactor plan

1. **Deliverable** — plan/design doc first, or begin the first isolation step.
2. **CP-SAT's fate** — retain as one assembleable component behind the soft-cost
   route, replace entirely, or keep as the isolated imitation engine.
3. **Interface ambition** — formalise the existing seams (minimal re-plumb), a
   single uniform component protocol (ports/adapters throughout), or a hybrid
   (uniform outer pipeline contract, native internals).
