# Component Refactor Plan — Isolation, then Integration

**Status:** plan, 2026-06-30. **Transient migration plan** — archive when Part A
lands. Third of the refactor trilogy: builds on
[`component_map.md`](component_map.md) (coupling classes A–K + the central
`subject_generator`-packaging finding) and
[`component_interfaces.md`](component_interfaces.md) (the 9-port target +
isolation-blocker list). Branch `s/component-map`.

**Goal:** make the components opaque and assembleable — first **isolate** them
from the imitative/CP-SAT dependencies (Part A), then **integrate** them in a
deliberate order that climbs from periodic toward imitation by the musical
(soft-cost) route, not the airless CP-SAT one (Part B).

---

## 0. Invariants that govern every step

1. **Part A is behaviour-preserving; Part B is not.** Every isolation step
   changes structure, never output: the engraved `.note` corpus stays
   **byte-identical** at each step. The byte-identity guard is the gate — run it
   on the branch before each phase ff. Part B deliberately changes the music and
   is **ear-gated by the operator** (no automated oracle), not the guard.
2. **Cuts fall on the A005/A008 line only.** A port goes where the core is
   already pure/seeded (planner) vs shell (IO/render). An interface drawn across
   that line silently breaks the byte-reproducible engraving boundary.
3. **One testable component per step.** A step ships: the port (`typing.Protocol`),
   the function-parameter injection wiring, the `common/testing` builders it
   needs, and an isolation test that runs the component with fakes. Not done
   until the component is constructible + testable without the imitative path.
4. **Function-parameter injection**, real defaults (operator decision). A function
   that reaches a module global grows a keyword-only parameter defaulting to the
   real thing; the test passes a fake.
5. **Fix at source, no fallback** (laws). Each cut removes a coupling; it never
   adds a compatibility shim.
6. **Work tracking.** Each phase = one finding (`workflow/findings/NNNN`), built on
   its own external worktree off `master`, byte-identity guard run on the branch
   before the atomic ff. Phases marked independent can run in parallel sessions.

### Micro-decisions resolved
- **`CounterpointSolver` input** = reuse the real solver-input DTOs
  (`EpisodeKnot` / `PairVoiceInput` / `SolverConfig`); they already exclude the
  pair. No bespoke `SolverSkeleton` — premature abstraction; revisit only if a
  non-episode caller needs a narrower shape.
- **`melody_head` vocab** = a lightweight `GestureVocab` provider parameter on
  `choose_head` (same shape as `FigureSource`), not a first-class catalogue port.
  Elevate only if a second consumer appears.

---

## Part A — Isolation (behaviour-preserving; test- and guard-gated)

### Phase 0 — `common/testing` builders  *(prerequisite)*
- **Goal:** DTO fixture builders so isolation tests are writable at all.
- **Build:** `a_note`, `a_brief`, `a_scoring`(+`a_instrument`), `a_grid`(+`a_slot`),
  `a_plan`(+specs/arc), `a_pair`, `a_skeleton`, `a_solver_config`,
  `a_cadence_policy`/`a_cadence_template`, `a_profile`/`a_target`, `a_figure`,
  `a_variant`, `a_reach`/`a_geometry`. Obvious defaults + overrides; the DTO
  `__post_init__` asserts remain the falsifier (a builder cannot smuggle an
  invalid object past them).
- **Test:** each builder constructs a valid DTO; a deliberately-invalid override
  is rejected by the DTO assert.
- **Exit:** every catalogue DTO has a builder. No production code touched →
  byte-identity trivially holds.
- **Risk:** low (pure test infra).

### Phase 1 — Hoist theory-utils to a neutral package  *(biggest decoupling, low risk)*
- **Goal:** sever the ~90% packaging-accident coupling (component_map §1).
- **Cut:** move `harmony.py`, `metre.py`, `sg_constants.py`, `subject_writer.py`,
  `subject_yaml.py` out of `subject_generator/` into a neutral `theory/` package;
  rewrite imports tree-wide. Defer the import-time YAML read in `sg_constants`
  (`:34`/`:40`) — make the tunables dict injectable/lazy (blocker B).
- **Frees:** classes C, D, E, F all stop importing `subject_generator`.
- **Test:** existing suite + targeted unit tests on the moved pure fns (now
  trivially callable with fixtures).
- **Exit:** nothing under `subject_generator` is imported except by
  `imitative.py` / `exordium_writer`; **byte-identity guard passes** (pure move).
- **Risk:** low but wide import churn — land as one atomic commit; the guard is
  the safety net.

### Phase 2 — Shell ports  *(Tracer, RngSource, NoteWriter, MidiWriter, Humaniser)*
- **Goal:** pull process-edge effects behind injected Protocols so the core is
  golden-testable.
- **Cut:**
  - `Tracer` (highest fan-in; do first): replace `get_tracer()` reads with a
    `tracer: Tracer = _NULL` parameter threaded from the driver edge; `NullTracer`
    fake. Reclassifies `figuration-generator` etc. as the renderers they are.
  - `RngSource`: promote the existing `random.Random` params to the Protocol
    type; assert the executor never receives one (A005).
  - `NoteWriter` / `MidiWriter`: extract the `.note`/`.mid` write fns behind
    Protocols; driver injects the real writers; `BufferWriter` fakes for tests.
    **The byte-identity guard becomes a contract test on the real `NoteWriter`.**
  - `Humaniser`: inject the `humanise` impl; `IdentityHumaniser` fake.
- **Test:** each port has a fake; a representative renderer runs with `NullTracer`
  + `ScriptedRng` and is golden-tested.
- **Exit:** no planner/renderer reads a module-global tracer; `.note`
  byte-identical; ~20 components now golden-testable.
- **Risk:** medium (Tracer threading is wide). Independent of Phase 1.

### Phase 3 — Cache-fronting service ports  *(FigureSource, SubjectSource)*
- **Cut:**
  - `FigureSource`: `figure_targets_for_voice` grows `figures: FigureSource =
    _default`; the `_melodic_cache`/`_bass_cache` globals move behind it. Same for
    the `GestureVocab` provider on `choose_head` (micro-decision 2).
  - `SubjectSource`: replace the lazy `from subject_generator.generate import
    generate` in `imitative.py:167` / `exordium` with an injected
    `subject_source: SubjectSource = _default`. Tests inject `a_pair(...)`.
- **Test:** a renderer runs with `FakeFigureSource`; `imitative.build_sections`
  runs with a `FakeSubjectSource` returning `a_pair()`.
- **Exit:** no module-global figure cache reached in the pure entry; subject
  generation is an injected boundary; `.note` byte-identical.
- **Risk:** low–medium.

### Phase 4 — `CounterpointSolver` port + de-pair `render_episode`  *(the unlock)*
The load-bearing, most invasive cut — **two sites**.
- **4a Discovery:** audit what `render_episode` (`episode_renderer.py:161`)
  actually USES the pair for (likely subject zones for skeleton extraction).
  Confirm it can be reconstructed from `EpisodeSpec` + skeleton + `HarmonicGrid`.
  *If the pair contributes something the skeleton can't, the unlock is larger
  than scoped — surface it before proceeding.*
- **4b Port:** wrap `solve_episode_voice`/`solve_episode_pair` behind the
  `CounterpointSolver` Protocol (config required + injected; tuning knobs folded
  into `SolverConfig` per the interfaces doc); `episode_solver` = default impl.
- **4c De-pair the renderer:** change `render_episode` to take skeleton + grid
  instead of the pair; thread from the model.
- **4d CP-SAT as alternate impl:** wrap `subject_generator.solver` behind the same
  `CounterpointSolver` Protocol (`CpsatCounterpointSolver`). **Retained, not
  deleted** — the operator reaches imitation by the soft-cost route but keeps
  CP-SAT swappable for strict rigor.
- **Test:** episode render runs with `FakeCounterpointSolver` + `a_skeleton()`, no
  pair; the soft-cost solver runs standalone on a skeleton fixture.
- **Exit:** the episode engine is callable without a `GeneratedSubjectPair`;
  `.note` byte-identical (the imitative path still threads the same default impl +
  a pair-derived skeleton, so output is unchanged); the soft-cost solver is now
  reusable by any caller.
- **Risk:** high. Do last; lean on the guard.

**End of Part A:** every in-scope component (periodic / variation / figuration +
their planners/renderers + the episode engine) is isolation-testable and
imitative-free. The corpus is byte-identical to today. **No music has changed.**

---

## Part B — Integration (capability gains; ear-gated, not guard-gated)

Assemble the freed components to climb toward imitation by the musical route.
Each milestone is the smallest auditionable increment; the operator ear-gates.
Order is provisional — auditions reshape it.

- **I1 — Development as a surface relation in periodic/figuration.** Wire the
  now-free soft-cost `CounterpointSolver` + episode machinery into
  periodic/figuration as a Fortspinnung *treatment* (genre_pluralism §6: spun-out
  is a surface relation, not a model). Smallest gain: the in-scope models can
  develop material. **Ear-gate.**
  *Status (2026-07-01): BUILT for the **periodic** host on branch
  `s/i1-fortspinnung` (finding 0119), gated `PERIODIC_USE_FORTSPINNUNG` (OFF ⇒
  corpus byte-identical). **Realised in the dance's own tongue, not via the
  invention episode renderer** — the first cut wired `render_episode` and the
  operator ear-gated it out (its diminution/transform rhythm sounded like a jig,
  "fell apart"). Ruling: Fortspinnung differs by model (dance ≠ invention ≠
  toccata) — same abstract verb, different realisation; reuse the model-neutral
  **solver**, realise the **rhythm** per model. So the second-half body span is
  now developed by `figuration.render_gait_development` — the gait melody spun
  down in sequence, in the GAIT rhythm, with the accompanying voice voiced by the
  soft-cost `CounterpointSolver.solve_voice` (a `render_body` mode, no
  `plan.episodes`). Awaiting the operator ear-gate (A/B .mid in D:/Downloads);
  NOT merged. Follow-ons: quote the piece's own head as the spun motif; the
  figuration/toccata hosts (each in its own tongue); I2 on the same solver.*
- **I2 — Two-voice imitation via soft-cost counterpoint.** A subject answered, the
  counterpoint solved by the soft-cost `CounterpointSolver` (NOT CP-SAT). This is
  "imitation by the musical route." **Ear-gate against the CP-SAT inventions** —
  the bar is "less airless than the CP-SAT baseline."
- **I3 — Fuller imitation; CP-SAT swappable.** Build toward invention/fugue on the
  soft-cost solver; CP-SAT remains selectable behind the same port. Operator
  decides per piece. **Ear-gate.**

---

## Ordering rationale

- **0 before all** — tests need builders.
- **1 early** — biggest decoupling, low risk, unblocks clean imports for 2–4.
- **2 and 3 are independent** of each other and of 1 (parallelisable across
  sessions); both land **before 4** (4's tests use the shell + service ports).
- **4 last in A** — most invasive, highest risk.
- **B strictly after A** — integration reuses the freed components; you cannot add
  capability through a port that does not exist yet.

---

## What this plan does NOT address *(stated per the design rule)*

- **It delivers testable components, not better music.** Part A is
  behaviour-preserving by design — at its end the corpus is byte-identical and
  sounds exactly as today. The musical payoff is entirely in Part B, which is
  unproven and ear-gated. **The plan de-risks the engineering, not the musical
  hypothesis** — if the soft-cost route to imitation does not sound better than
  CP-SAT (the original complaint), I2/I3 may fail the ear.
- **The byte-identity guard covers engraving, not performance.** The
  humanisation/render shell (`MidiWriter`/`Humaniser`) sits past the guard; its
  ports are tested by contract, not byte-identity. Regressions there won't trip
  the guard.
- **4c rests on an unverified assumption** — that the pair contributes nothing
  `render_episode` can't get from skeleton + grid. Phase 4a must confirm; if
  false, the unlock is larger than scoped.
- **"CP-SAT retained" assumes it still has a use.** If the soft-cost route fully
  supersedes it, a later decision may retire it (out of scope here).
- **No genre/affect or audition-selection analysis.** The plan sequences the
  refactor, not which pieces to compose; audition selection follows the existing
  acceptance discipline (≈3 representative pieces).
