# Component Interfaces — Isolation & Mocking Design

**Status:** analysis / design snapshot, 2026-06-30. The per-component *interface*
design that lets every component be tested in isolation and faked at its
behavioural boundaries.

**Provenance:** derived from the per-component surface scan `wal2e60tk` (34
components: `provided` symbols + signatures, `required` collaborators + `via`,
`boundary_dtos`, `side_effects`, `purity`, and an end `ports` reconcile object
ranking shared collaborators by fan-in). Builds on
[`component_map.md`](component_map.md) (classes A–K, the central
`subject_generator`-packaging finding). The injection mechanism throughout is
**function-parameter injection** (collaborators are parameters with real
defaults; ports are `typing.Protocol`).

---

## Part 1 — The scheme

Driver: **test in isolation + mock**. Mock ONLY at service/shell boundaries;
NEVER mock a pure function or a DTO. Four interface kinds:

### Kind 1 — Value contracts (DTOs)
The frozen dataclasses in `common/domain.py` (`Note`, `FormalPlan`,
`HarmonicGrid`/`HarmonicSlot`, the `*Spec`s, `GeneratedSubjectPair`,
`GaitVariant`, `ResolvedBrief`, `Scoring`, `DramaturgicArc`, `PairedSkeleton`…),
plus the solver/cadence/humanisation value objects (`SolverConfig`,
`CadencePolicy`, `HumanisationProfile`, `RenderTarget`, `EnsembleMix`…).
**Constructed in tests; never mocked.** A test fakes behaviour, not data — a
mocked DTO is a category error.
**Requirement:** a new `common/testing` builder layer so tests can build these
without re-deriving valid field combinations — `a_note(...)`, `a_brief(...)`,
`a_grid(...)`, `a_scoring(...)`, `a_solver_config(...)`, etc. The builders
supply obvious defaults and accept overrides (defensive-default doctrine; the
DTO `__post_init__` asserts stay the falsifier).

### Kind 2 — Pure libraries
Pure `(DTOs) -> (DTOs / values)`: theory-utils (`harmony`, `metre`),
the pure planner stages (`progression_planner`, `thematic_transform`,
`plan_invariants`, `key_journey_resolver`, the pure surface of
`key_planner`/`arc_planner`/`harmonic_planner`), the solver cost functions
(`episode_solver`'s `step_cost` … `transition_cost`), `figure_select`'s pure
entry, `forces/playability`'s reach/veto logic, the `scorer`, and the
`checker` predicates. **Tested DIRECTLY with fixtures + golden values. NOT
mocked.** A high-fan-in PURE collaborator (theory-utils at fan_in 9, metre at
fan_in 9, `harmonic_planner`'s spelling helpers at fan_in 6) does **not** become
a port — high fan-in alone does not make a port; behavioural variability does.

### Kind 3 — Service ports (injectable `typing.Protocol`)
The few **behavioural** boundaries worth faking — places where two real
implementations could swap, or where the real implementation is expensive /
non-deterministic / stateful. The reconciled set (Part 2): `SubjectSource`,
`CounterpointSolver`, `FigureSource`, and the existing `CompositionModel`
strategy. Injected as a parameter with a real default; typed as a `Protocol`.

### Kind 4 — Shell adapters (edge `typing.Protocol`)
The process-edge effects: `RngSource`, `NoteWriter`, `MidiWriter`, the `Tracer`
sink, the `Humaniser`/`Renderer`. Injecting these lets the pure core be
golden-tested without touching disk or a global. The byte-identity guard
becomes a **contract test on `NoteWriter`** (same events in → same `.note`
bytes out), decoupled from the composition pipeline.

### Mock policy (one line)
Mock kinds 3 and 4. Construct kind 1. Call kind 2 directly. If you reach for a
mock of a pure function or a DTO, the seam is in the wrong place.

### A005 / A008 mapping
Kinds 1–3 are the **pure / seeded core** — deterministic given inputs + an
injected `RngSource` (A005: RNG lives in the planner, passed as a parameter;
the realisation layer is RNG-free). Kind 4 is the **imperative shell** (A008).
Every port is drawn so the cut falls *on* the pure-core / shell line, never
across it — an interface drawn across that line silently breaks the
byte-reproducible engraving boundary.

### Injection mechanism (operator decision)
**Function-parameter injection.** Collaborators are passed as arguments with
real defaults; ports are typed `typing.Protocol`. NOT constructor/DI classes,
NOT a registry object, NOT import-time monkeypatching. A function that today
reaches a module global (a cache, a tracer singleton, a hardcoded path) grows a
keyword-only parameter defaulting to the real thing; the test passes a fake.

---

## Part 2 — Port catalogue (the heart)

The port set is the `ports.shared_collaborators` fan-in data **reconciled
against** the anticipated set. The discipline: a collaborator becomes a port
only if it is a *behavioural* boundary (kind 3) or a *process edge* (kind 4).
Pure high-fan-in collaborators are explicitly excluded at the end.

### Ports NOT created (high fan-in, but pure — kind 2)

| Collaborator | fan_in | Why no port |
|---|---|---|
| `common.domain` | 17 | DTOs (kind 1). Constructed via the `common/testing` builders, never faked. |
| `common.constants` | 18 | Pure value table. Not behavioural; the *derived* Paths/flags it seeds (`_ROOT`, `INSTRUMENTS_DIR`, env-flags) are injected as values, not behind a port. |
| `subject_generator.harmony` | 9 | Pure key/scale arithmetic (`parse_key`, `compute_pitch_levels`, `tie_suspensions`…). Test directly. Hoist to a neutral `theory` package (component_map §B) but keep it a library, not a port. |
| `subject_generator.metre` | 9 | Pure metre arithmetic. Same — library, not port. |
| `planner.harmonic_planner` (spelling/query) | 6 | `spell_lines`/`slot_at`/`chord_context_at_onsets` are pure given a `HarmonicGrid`. Test directly. (Its *grid construction* is a service concern — see `CompositionModel`/plan, not a standalone port.) |
| `subject_generator.sg_constants` | 5 | Pure constants — except the import-time YAML read (a blocker, Part 4), not a port. |
| `planner.plan_invariants` | 3 | Pure predicates raising `ValueError`. Trivially testable; no port. |
| `planner.progression_planner`, `thematic_transform`, `key_journey_resolver`, `scorer` | 2–3 | Pure. Direct fixtures. |

> **Anti-port rule:** `theory-utils` and `metre` are the two highest pure
> fan-ins in the tree. Turning them into ports would force every pure stage to
> accept a faked `KeyTheory`/`Metre`, defeating golden testing and inviting a
> mock where a real call is correct. They are imported as a normal library.

### The four service ports (kind 3)

#### `SubjectSource`
The imitative subject/answer/CS generator (the CP-SAT pipeline). High cost,
RNG-driven, lazy-imported by consumers to break cycles (fan_in via
`subject_generator.generate`: `exordium`, `output-writers`,
`ImitativeModel(lazy)`, `composition_model(lazy)`). The product is a DTO, so
tests inject the *pair*, not the generator.

```python
class SubjectSource(typing.Protocol):
    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None
    ) -> GeneratedSubjectPair: ...
```

- **Default real impl:** `subject_generator.generate.generate`
  (surface `subject-generator-engine`, `generate(brief, max_attempts=None) -> GeneratedSubjectPair`).
- **Providers:** `subject-generator-engine` (the only one in scope; CP-SAT
  engine `cpsat-solver` sits behind it).
- **Consumers:** `ImitativeModel.generate_pair` (`imitative.py:167`, lazy),
  `composition_model` (lazy), `exordium`, `output-writers`.
- **Fake:** a `FakeSubjectSource` whose `generate` returns a pre-built
  `a_pair(...)` fixture (or raises to exercise the `None`/infeasible path).
  This replaces the lazy `from subject_generator.generate import generate`
  with an injected parameter `subject_source: SubjectSource = _default`.

#### `CounterpointSolver`
The seam where the **soft-cost** episode solver and the **CP-SAT** solver swap
(component_map §E/§G; the prize asset). Derived from `episode.episode_solver`
(fan_in 3: `figure_select`, `episode-render`, `episode_planner via render`,
periodic/variation via the model). **Crucial requirement (the dropped
coupling):** the port MUST take a **minimal skeleton input**, NOT a
`GeneratedSubjectPair`. The episode engine is locked only by call-path — it is
invoked solely through the imitative episode flow because the *caller* threads a
pair. Typing the port on a skeleton (`PairedSkeleton` + rhythm grid + harmonic
context) is what unlocks the soft-cost solver for periodic/variation without
dependency surgery.

```python
class CounterpointSolver(typing.Protocol):
    def solve_voice(
        self,
        *,
        rhythm_grid: list[tuple[Fraction, Fraction]],
        knots: list[EpisodeKnot],
        existing_voice: ExistingVoiceGrid | None,
        pl_low: int,
        pl_high: int,
        opening_degree: int,
        metre: tuple[int, int],
        mode: str,
        config: SolverConfig,
        chord_tones_per_beat: list[frozenset[int]] | None = None,
        leading_tone_per_beat: list[int | None] | None = None,
        figure_targets: list[int | None] | None = None,
    ) -> SolverResult | None: ...

    def solve_pair(
        self,
        *,
        leader: PairVoiceInput,
        follower: PairVoiceInput,
        metre: tuple[int, int],
        mode: str,
        config: SolverConfig,
        boundary: PairBoundary | None = None,
    ) -> tuple[SolverResult, SolverResult] | None: ...
```

- **Default real impl:** `episode.episode_solver` (`solve_episode_voice`,
  `solve_episode_pair`); the alternative impl is a `CpsatCounterpointSolver`
  wrapping `subject_generator.solver.solve_pitch_sequence`.
- **Providers:** `episode-solver` (soft-cost), `cpsat-solver` (CP-SAT).
- **Consumers:** `episode-render` (`render_episode`), `episode_planner`,
  periodic/variation via `composition_model`.
- **Inputs are DTOs** (`EpisodeKnot`, `ExistingVoiceGrid`, `PairVoiceInput`,
  `PairBoundary`, `SolverConfig`) — built via `common/testing`. `SolverConfig`
  is **injected**, never loaded from `solver_config.yaml` inside the solver (the
  `load_solver_config` fs read and `PAIR_SPIKE_SINK` global are blockers, Part 4).
- **Fake:** a `FakeCounterpointSolver` returning a canned `SolverResult` with a
  known `total_cost` and `cost_breakdown`, so a renderer can be tested for
  *seating / spelling / seam* behaviour without running the DP. The cost
  functions themselves (`step_cost` … `transition_cost`) stay kind 2 — tested
  directly with golden values, never via the port.

> **Reconciliation with current code (verified against source).** The real entry
> points are `solve_episode_voice` (`episode/solver_path.py:767`) and
> `solve_episode_pair` (`episode/solver_pair.py:193`). Today they are positional
> (no `*`), `config: SolverConfig | None = None` is OPTIONAL, and `solve_voice`
> carries ~14 extra per-call knobs (`phrase_position_start/end`, `final_pl`,
> `contour_apex(_pos)`, `hard_constraints`, `frozen_neighbours`,
> `soft_last_window/pull`, `oriented_intervals`, `cadence_strong_consonance`,
> `anti_planing_targets`, `comp_pl_low/high`, `allowed_pls`). The Protocol above
> is the TARGET (a deliberate tightening): make `config` required and injected
> (drop the internal `load_solver_config`); fold the TUNING knobs (phrase-position,
> contour, soft-last, hard_constraints, oriented_intervals,
> cadence_strong_consonance) into `SolverConfig`; keep the STRUCTURAL per-call
> inputs (`existing_voice`, `frozen_neighbours`, `anti_planing_targets`,
> `allowed_pls`, `final_pl`, `comp_pl_low/high`) as optional kwargs. It is
> illustrative of the narrowed surface, not a transcription of today's signature.
>
> **The unlock is a TWO-site change.** The solver is already pair-free, but the
> renderer `render_episode` (`episode/episode_renderer.py:161`) still
> hard-requires `pair: GeneratedSubjectPair`. Freeing the episode engine for
> periodic/variation means de-pairing BOTH: the solver port (skeleton-typed here)
> AND `render_episode` (take `EpisodeSpec` + skeleton + `HarmonicGrid`). Current
> code still threads the pair; this is target state.

#### `FigureSource`
The diminution-figure table lookup behind `figure_select` (the gap-fill /
tiling / anti-planing engine). The *figure-selection logic*
(`figure_targets_for_voice`) is pure; what makes it a service boundary is the
**table provider** — two module-global caches (`_melodic_cache`, `_bass_cache`)
read YAML on first call and persist (the isolation blocker). The port is the
table source, injected so a renderer can run on a small known figure set.

```python
class FigureSource(typing.Protocol):
    def melodic_figures(self) -> dict[int, tuple[Figure, ...]]: ...
    def bass_figures(self) -> dict[int, tuple[Figure, ...]]: ...
```

- **Default real impl:** `episode.figure_select.load_melodic_figures` /
  `load_bass_figures` (reading `data/figuration/diminutions/*.yaml`).
- **Providers:** `figure_select`.
- **Consumers:** `episode-render`, periodic/variation renderers (via
  `figure_targets_for_voice`).
- **Fake:** `FakeFigureSource` returning a hand-built `{delta: (a_figure(...),)}`
  dict. `figure_targets_for_voice` grows a `figures: FigureSource = _default`
  parameter so the pure entry no longer reaches the module-global cache.

#### `CompositionModel` (existing strategy)
The Form-axis strategy already in the tree (`composition_model/base.py`,
abstract; four singleton subclasses). It is the one *already-correct* service
port: the model registry is the de-facto component boundary. Keep it; formalise
the duck-typed `tracer: object` to the `Tracer` shell port (below) and make the
registry injectable.

```python
class CompositionModel(typing.Protocol):
    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs: ...
    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str,
        dominant_label: str, answer_interval: int, seed: int, scope: str,
    ) -> list[str]: ...
    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer
    ) -> GeneratedSubjectPair | None: ...
    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int,
        jitter_rng: RngSource | None, arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: RngSource,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]: ...
    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: RngSource,
    ) -> PlanSections: ...
    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]: ...
    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None: ...
    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None: ...
```

- **Default real impls:** `ImitativeModel`, `FigurationModel`, `PeriodicModel`,
  `VariationModel` (registry `MODELS` in `composition_model/__init__.py`).
- **Providers:** the four model subclasses.
- **Consumers:** `formal_planner.plan` (via `get_model`), `driver.compose`,
  `brief-resolver` (`resolve_knobs`/`journey_labels`/`prepare_exordium`).
- **Fake:** a `StubModel` implementing the eight methods with canned
  `ModelKnobs`/`PlanSections`/`list[Note]`, injected by passing a registry dict
  to `get_model` callers (`get_model(name, *, registry=MODELS)`), so
  `formal_planner` and `driver` can be tested without the real models.

### The five shell adapters (kind 4)

#### `RngSource`
A005 says RNG lives in the planner, passed by parameter. Most planner functions
already take `random.Random` (e.g. `allocate_key_bars(jitter_rng=...)`,
`build_cadence_spec(cadence_rng=...)`, `build_sections(content_rng=...)`).
Promote the parameter type to a `Protocol` so a deterministic fake (or a true
RNG) can be injected, and so the realisation layer can assert it is never
handed one.

```python
class RngSource(typing.Protocol):
    def random(self) -> float: ...
    def randint(self, a: int, b: int) -> int: ...
    def choice(self, seq: typing.Sequence[T]) -> T: ...
    def shuffle(self, x: list[T]) -> None: ...
```

- **Default real impl:** `random.Random(seed + salt)`.
- **Providers:** stdlib `random.Random` satisfies it structurally.
- **Consumers:** `key_planner`, `cadence_planner`, `formal_planner`,
  `composition_model` (`journey_labels`/`plan_spine`/`build_sections`),
  `subject-generator-engine`, `choose_head` (periodic), `brief-resolver`.
- **Fake:** a `ScriptedRng` returning a fixed sequence, for deterministic
  planner tests without seed arithmetic.

#### `Tracer`
The single highest-value true port in the fan-in data (`tracer` at fan_in 10):
a module-global singleton (`get_tracer()` + `TRACE_ENABLED`) accessed inline by
every planner/renderer. Wrapping it as an injected interface (with a no-op fake)
makes the planner/renderer core deterministically golden-testable without
touching the global or writing a `.trace` file.

```python
class Tracer(typing.Protocol):
    def trace_decision(self, line: str) -> None: ...
    def trace_render_section(
        self, spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec,
        notes: list[Note], plan: FormalPlan,
    ) -> None: ...
    def trace_plan(self, plan: FormalPlan, affect: str, tempo: int) -> None: ...
    def trace_faults(self, faults: list[Fault]) -> None: ...
    def trace_scores(self, scores: dict[str, float]) -> None: ...
```

- **Default real impl:** `tracer.PipelineTracer` (via `get_tracer()`).
- **Providers:** `tracer`.
- **Consumers:** `formal_planner`, `cadence_planner`, `harmonic-planner`,
  `episode-render`, `periodic-generators`, `ground-generator`,
  `figuration-generator`, `ImitativeModel`/`composition_model` (today
  duck-typed `tracer: object` — formalise to this), `driver`,
  `subject-generator-engine` (`statement_pair_faults`).
- **Fake:** `NullTracer` (every method a no-op). Inject `tracer: Tracer =
  _NULL` so no function reads the module global; production wires the real
  `PipelineTracer` at the `driver` edge.

#### `NoteWriter`
The `.note` engraving sink. The byte-identity guard becomes a **contract test
on this port**: given a fixed `list[_Event]` (or `list[Note]`) + metre, the
real writer must produce byte-identical `.note` output across runs.

```python
class NoteWriter(typing.Protocol):
    def write_note(
        self, events: list[_Event], metre: tuple[int, int], path: Path
    ) -> None: ...
```

- **Default real impl:** `exordium_writer._write_note` /
  `subject_writer.write_note` (`output-writers`).
- **Providers:** `output-writers`, `exordium`.
- **Consumers:** `driver.compose`.
- **Fake:** an in-memory `BufferNoteWriter` capturing the serialised text, so
  pipeline tests assert on note content without disk I/O; the byte-guard test
  uses the real writer against a golden file.

#### `MidiWriter`
The `.mid` sink (past the engraving boundary — A005's sanctioned non-determinism
in the humanisation pass lives downstream of here).

```python
class MidiWriter(typing.Protocol):
    def write_mid(
        self, events: list[_Event], metre: tuple[int, int], home_key: str,
        path: Path, tempo_bpm: int,
        programs: dict[int, int] | None = None,
        target: RenderTarget | None = None,
        curves: dict[int, VoiceCurves] | None = None,
        mix: MixPlan | None = None,
    ) -> None: ...
```

Signature mirrors the real `exordium_writer._write_mid` argument-for-argument:
the performance-channel args are plain keyword defaults, **no `*` separator**
(the code has none, and the byte-identity keystone depends on the call staying
shape-identical).

- **Default real impl:** `exordium_writer._write_mid` (built by the byte-neutral
  `_build_mid` + `mid.save`, so a `BufferMidiWriter` captures the same
  `mido.MidiFile` without disk I/O). `subject_writer.write_mid` is a separate
  CLI-only demo writer with a different signature -- NOT this port.
- **Providers:** `output-writers`, `exordium`.
- **Consumers:** `driver.compose`.
- **Fake:** `BufferMidiWriter` capturing the `mido.MidiFile` in memory.

#### `Humaniser` / `Renderer`
The performance pass (`humanise`/`humanise_with_labels`). Pure-compute today but
its `load_profile`/`load_target`/`analyze_metric` read YAML. The render-side
adapter is the place A005's render-time RNG is permitted (operator ruling
2026-06-22), so it is a shell port, not pure core.

```python
class Humaniser(typing.Protocol):
    def humanise(
        self, notes: typing.Sequence[SourceNote], base_velocity: typing.Mapping[int, int],
        profile: HumanisationProfile, metre: tuple[int, int], tempo_bpm: int,
        bar_length: Fraction, phrases: typing.Sequence[PhraseSpan],
        thematic_spans: typing.Sequence[tuple[float, float]] = (),
        intensity: float = HUMANISATION_DEFAULT_INTENSITY,
    ) -> list[HumanisedNote]: ...
```

- **Default real impl:** `humanisation.engine.humanise`.
- **Providers:** `humanisation`.
- **Consumers:** `driver.compose`.
- **Fake:** an `IdentityHumaniser` returning notes at base velocity, so the
  render path is testable without performance modelling. The `HumanisationProfile`
  / `RenderTarget` it takes are DTOs (kind 1) — built, not mocked.

---

## Part 3 — Per-component interface table

One row per component (all 34 from the surfaces). **Kind:** the dominant
classification (a component may *provide* DTOs and *be* a service — the kind is
its role at the seam). **Required ports:** which Part-2 ports it consumes
(pure-lib collaborators are not listed; they are direct calls). **Isolation
strategy:** what to inject vs. construct. **Blockers:** Part-4 items, by file:line.

| # | Component | Kind | Provided interface (real symbols) | Required ports | Isolation-test strategy | Purity | Blockers to fix |
|---|---|---|---|---|---|---|---|
| 0 | `common-domain` (`common/domain.py`, `constants.py`, `tempi.py`, `treatment_table.py`, `range_guard.py`) | DTO | All frozen dataclasses (`Note`, `FormalPlan`, `HarmonicGrid`, `*Spec`, `GeneratedSubjectPair`, `GaitVariant`, `ResolvedBrief`, `Scoring`…); `load_treatment`, `assert_in_range`, `tempo_words` | none | Construct via `common/testing` builders; no mocking | pure_core | `treatment_table._load` cache (`treatment_table.py`); `constants` reads `os.environ` at init; `Instrument.playable_pitches` lazy-imports forces (`domain.py:178`) |
| 1 | `theory-utils` (`harmony`, `metre`, `sg_constants`, `subject_writer`, `subject_yaml`) | pure-lib | `parse_key`, `compute_pitch_levels`, `tie_suspensions`, `diatonic_pos_to_midi`, `bar_length`, `is_strong_beat_onset`, `split_to_valid`, scale tables | none (it IS the lib) | Call directly with DTO fixtures + golden values | mixed | `sg_constants.py:34` `_TUNABLES=_load_tunables()` (import YAML); `:40` `assert_r014_ordering` at import; `harmony.py:307` lazy `degrees_to_midi_with_octave` import |
| 2 | `formal_planner` | service (orchestrator) | `plan(brief, pair, scoring, tension_curve, total_bars) -> FormalPlan`; re-exported invariant validators | `CompositionModel`, `Tracer`, `RngSource` | Inject stub model registry, `NullTracer`, `ScriptedRng`; construct brief/scoring | planner_rng | `get_tracer()` global (`tracer.py:189`); `arc_planner.load_tension_curve` fs read (`arc_planner.py:30`); `get_model` registry (`composition_model/__init__.py:27`) |
| 3 | `key-planner` (`key_planner.py` + `key_journey_resolver.py`) | pure-lib | `allocate_key_bars(keys, total_bars, jitter_rng)`, `key_at_bar`, `dominant`, `subdominant`, `relative`, `resolve_journey`, `truncate_journey` | `RngSource` (for `allocate_key_bars` only) | Call directly; pass `ScriptedRng` for jitter | mixed | import-time `assert` couples `_PC_TO_NAME` to `KEY_PC` (`key_planner.py:164`) |
| 4 | `arc_planner` | pure-lib | `plan_arc(total_bars, curve_name, scoring)`, `tension_at`, `register_target`, `load_tension_curve(name, curves_path=…)` | none | Pass `curves_path` fixture (param already exists) or a built `DramaturgicArc` | mixed | default `TENSION_CURVES_PATH` fs read (`arc_planner.py:20`/`:31`) |
| 5 | `cadence_planner` | pure-lib (RNG) | `build_cadence_spec(..., policy, templates_path, cadence_rng)`, `plan_cadences`, `cadence_budget`, `suspension_for` | `RngSource` | Pass loaded `CadencePolicy` + `templates_path` + `ScriptedRng`; construct arc/scoring | mixed | `_POLICY_CACHE`/`_METRES_CACHE` (`cadence_policy.py:77-78`); `get_tracer()` (`cadence_planner.py:288,312`); reaches `entry_planner._degree_octave_midi` (private) |
| 6 | `harmonic-planner` | pure-lib + service (grid build) | `spell_lines`, `slot_at`, `chord_context_at_onsets`, `natural_scale_pcs`, `plan_harmonic_grid(...)` | `Tracer` (for `plan_harmonic_grid`) | Spelling/query: call directly with a built `HarmonicGrid`. Grid build: inject `NullTracer`, seed/reset `_FUNCTION_TABLE_CACHE` | mixed | `_FUNCTION_TABLE_CACHE` (`harmonic_planner.py:73`); `plan_harmonic_grid` needs a real pair when entries present (`:869`); `get_tracer()` (`:68`) |
| 7 | `progression_planner` | pure-lib | `plan_figuration_progression(span_bars, cycle=…) -> tuple[int,...]` | none | Call directly; zero fixtures needed | pure_core | none |
| 8 | `thematic_transform` | pure-lib | `IntervalPattern`, `augment`, `diminish`, `invert`, `retrograde`, `transpose`, `realise_pattern` | none | Call directly | pure_core | none (currently unreferenced) |
| 9 | `plan-invariants` | pure-lib | `validate_plan_invariants`, `validate_figuration_invariants`, `validate_periodic_invariants`, `validate_variation_invariants`, `validate_cadence_invariants` | none | Pass DTO fixtures; assert raised `ValueError` | pure_core | none |
| 10 | `cadence-engine` (`cadence/`) | pure-lib + service (loaders) | `load_policy`, `load_cadence_template`, `assign_slot`, `cadence_for_slot`, `cadence_tells`, `realise`, `render_cadence` | (loaders sit behind `CompositionModel.plan_spine`'s `policy`/`templates_path` params) | Inject loaded `CadencePolicy`/`CadenceTemplate`; decision fns called directly | mixed | `_POLICY_CACHE`/`_METRES_CACHE` (`cadence_policy.py:77-78`); `render_cadence` calls `spell_lines` (stateful grid) |
| 11 | `humanisation` | shell (`Humaniser`) | `humanise`, `humanise_with_labels`, `load_profile`, `load_target`, `build_dynamic_curves`, `phrases_by_bar` | `Humaniser` (it is the impl) | Inject built `HumanisationProfile`/`RenderTarget` DTOs so `humanise()` is pure | pure_core | `analyze_metric` re-reads `metric_weights.yaml` per call (`analysis.py:40`); `load_profile`/`load_target` fs reads |
| 12 | `forces/playability` | pure-lib | `multistop_reachable`, `leap_veto`, `harmonic_veto`, `natural_harmonics`, `can_hold`, `vertical_veto`, `voice_compasses` | none | Pass built `InstrumentReach`/`StringGeometry` fixtures to the reach/veto fns | mixed | `load_instrument_reach`/`reach_for_bodies`/`voice_compasses` fs reads (no cache) |
| 13 | `scorer.evaluation_scorer` | pure-lib | `score_piece(notes, metre, home_key, hard_fault_count) -> PieceScores`, `PieceScores.as_dict` | none | Call directly with `Note` fixtures; golden the metrics | pure_core | none (ISOLATION CLEAN) |
| 14 | `checker/piece_checker` | pure-lib | `check_piece(...)`, `find_pair_parallels`, `is_parallel_perfect_pair`, `for_simultaneous_pairs` | none | Call directly; pass optional `harmonic_grid`/`sections`=None to partition checks | pure_core | INFO logging spam (`:168-171`); `find_pair_parallels` is single-authority — shared with generators, must NOT be mocked |
| 15 | `tracer` | shell (`Tracer`) | `PipelineTracer`, `get_tracer`, `set_trace_enabled`, `reset_tracer`, `Fault` | `Tracer` (it is the impl) | Use `NullTracer` fake everywhere; production wires `PipelineTracer` at driver edge | executor_shell | `TRACE_ENABLED` global (`tracer.py:22`); `_tracer` singleton (`:189`); `write()` mkdir/write_text |
| 16 | `mix` | pure-lib + service (loaders) | `build_ensemble`, `build_instrument_mix`, `static_mix_plan`, `resolve_mix_plan`, `MixPlan`, `EnsembleMix` | none (loaders edge-only) | Inject built `EnsembleMix`/`EntrySpec`; resolve/build surface is then pure | pure_core | `_ENSEMBLES_DIR`/`_PROFILES_DIR`/`_MIX_DIR` module-global Paths (`ensemble.py:51-53`) |
| 17 | `episode-solver` | service (`CounterpointSolver`) + pure-lib (costs) | `solve_episode_voice`, `solve_episode_pair`, `SolverConfig`, `EpisodeKnot`, `step_cost`…`transition_cost`, `load_solver_config`, `classify_beat` | `CounterpointSolver` (it is the impl) | Inject `SolverConfig`; cost fns tested directly (kind 2). **Solver takes a skeleton, not a pair.** | pure_core | `PAIR_SPIKE_SINK` runtime global (`solver_pair.py:190`); `load_solver_config` fs read (`solver_types.py:205`); `_FacadeModule` mutates `sys.modules` at import (`episode_solver.py:159`) |
| 18 | `figure_select` | service (`FigureSource`) + pure-lib (selection) | `figure_targets_for_voice(...)`, `load_melodic_figures`, `load_bass_figures`, `Figure` | `FigureSource` | Inject `FakeFigureSource` (pre-built tables); `figure_targets_for_voice` then pure | pure_core | `_melodic_cache`/`_bass_cache` globals (`figure_select.py:113-114`); `_FIGURATION_DIR` via `__file__` (`:47-49`) |
| 19 | `rhythm-transform` | pure-lib | `apply_transform`, `select_transform`, `load_transforms(path=…)`, `TransformSpec`, `TransformedGrid` | none | Call directly with `TransformSpec` fixtures; pass `transforms=` to `select_transform` | pure_core | `load_transforms` default `__file__`-relative fs read (mitigated: path param) |
| 20 | `episode-render` (facade + 9 siblings) | service-user (renderer) | `render_episode(spec, pair, scoring, …) -> list[Note]`; re-exported `_decouple_locked_knots`, `seat_voice`, `build_episode_specs`, `best_octave_shift_into_compass` | `CounterpointSolver`, `FigureSource`, `Tracer` | Inject `SolverConfig`+`transforms` as params, `FakeCounterpointSolver`/`FakeFigureSource`, `NullTracer`; build `EpisodeSpec`+pair-skeleton | mixed | `render_episode` calls `load_solver_config()`/`load_transforms()` at entry; `get_tracer()` inline; `figure_history` dict mutated in place |
| 21 | `episode.episode_planner` | pure-lib + service-user | `plan_episodes(...)`, `extract_paired_skeleton`, `extract_all_skeletons`, `voice_exchange_viable`, `transposition_for` | (`load_transforms` injected) | Pure fns called directly; for `plan_episodes` inject `transforms`; build `GeneratedSubjectPair` | mixed | `plan_episodes` calls `load_transforms()` fs read (`:892`) |
| 22 | `periodic-generators` (`gait_renderer` + `melody_core/`) | strategy renderer | `render_gait`, `render_melody_core`, `choose_head(brief, span_bars, bl, rng)`, `fill_line`, `derive_bass`, `goal_skeleton`, `MelodyFrame` | `RngSource` (`choose_head`, planner-side), `Tracer` | Planner: inject `ScriptedRng` into `choose_head`. Executor: construct a fully-resolved `GaitVariant`; render is RNG-free (A005). Inject `FakeFigureSource` for head vocab. | mixed | `melody_head._pool_cache` reads vocab YAML on first call; `fill_line`/`derive_bass` reuse `gait_renderer` privates; `choose_head` RNG must run in planner |
| 23 | `ground-generator` (`ground_renderer.py`) | strategy renderer | `render_variation(spec, cycle_index, n_cycles, …) -> list[Note]`, `density_for_cycle` | `Tracer` | Inject `NullTracer`; construct spec + `prev_seam`; build `HarmonicGrid` | executor_shell | `get_tracer().trace_decision` inline; reuses `gait_renderer` privates; `prev_seam` couples cycles statefully |
| 24 | `figuration-generator` (`figuration_renderer` + helpers) | strategy renderer | `render_figuration(spec, scoring, …, figure_family) -> list[Note]`, `voice_base_pos`, `key_pos_midi`, `soprano_note_count`, `bass_note_band` | `Tracer` | Inject `NullTracer`; construct spec + `HarmonicGrid`; all fns deterministic (no RNG) | mixed | `get_tracer()` global in `_render_arpeggio_span`/`_render_chromatic_span` (`figuration_renderer.py:753,:844`) -- move behind the `Tracer` port |
| 25 | `subject-generator-engine` | service (`SubjectSource`) | `generate(brief, max_attempts) -> GeneratedSubjectPair`; plus `search_kopfmotiv`, `generate_answer`, `build_cell_tables`, … | `SubjectSource` (it is the impl), `RngSource`, `CounterpointSolver` (CP-SAT), `Tracer` | Behind `SubjectSource` — tests inject a pre-built pair, do not run it. Warm caches serially before any pool. | mixed | `_gestures_cache`/`_km_templates_cache` first-call globals; lazy imports of forces/checker (not patchable at module top); gesture YAML env/path |
| 26 | `cpsat-solver` (`solver`, `countersubject`, `cs_contributions`, `solver_seam`) | service (`CounterpointSolver` CP-SAT impl) | `solve_pitch_sequence(ctx) -> tuple[list[int],list[int]]|None`, `generate_countersubject`, `SolverContext`, `FixedVoice`, `MelodicSpec` | `CounterpointSolver` (it is an impl) | Inject a deterministic `SolverContext` (DTO); `num_workers=1` + det-time make it reproducible | mixed | `_CS_WEIGHTS_CACHE` (`countersubject.py`); import-time lookup tables via `harmony.degree_distance` (`solver.py`); `solve_batch` subprocess pool; lazy checker/generate imports |
| 27 | `exordium` | service-user + shell (writers) | `load_recipe`, `resolve_recipe`, `render_exordium`, `_write_mid`, `_write_note`, `load_notes`, `check` | `SubjectSource`, `NoteWriter`, `MidiWriter` | Inject pre-built pair + `Buffer*Writer`; render is pure given pair+grid | mixed | `SUBJECT_MIDI_CEILING` import-time fs read (`exordium_writer.py:91`); recipe YAML path (`exordium_recipe.py:19`); `main()` lazy `brief_resolver` import (`:1057`) |
| 28 | `entry_renderer` | strategy renderer | `render_entry(spec, pair, bar_length, harmonic_grid?, anacrusis, scoring?) -> list[Note]` | none (consumes pure libs + treatment data) | Construct `EntrySpec`+pair; pass grid/scoring optionally; seed `treatment_table` cache | mixed | import-time `fragment_head_size()`/`fragment_follower_delay()` read `treatments.yaml` (`entry_renderer.py:43-44`); lazy `tie_suspensions` import (`:279`) |
| 29 | `ImitativeModel` (`composition_model/imitative.py`) | strategy (`CompositionModel`) | `resolve_knobs`, `journey_labels`, `generate_pair`, `build_sections`, `render_body`, `prepare_exordium`, `emit_warnings` | `SubjectSource`, `Tracer`, `RngSource`, `CompositionModel` (it is one) | Inject `FakeSubjectSource`, `NullTracer`, `ScriptedRng`; build the input pair for `build_sections`/`render_body` | mixed | `generate_pair` lazy-imports `subject_generator.generate` (`imitative.py:167`); `tracer: object` duck-typed (`:193`); `prepare_exordium` reads recipe YAML (`:117`) |
| 30 | `composition_model` (Form-axis registry) | service (`CompositionModel` + registry) | `CompositionModel` ABC, `get_model(name)`, `MODELS`, `VALID_COMPOSITION_MODELS`, the four model subclasses, `ModelKnobs`, `PlanSections` | `SubjectSource`, `Tracer`, `RngSource`, `CounterpointSolver` (via renderers) | Pass a mock registry dict to `get_model`; inject the shell ports; `plan_spine`/`build_sections` already take RNG params | mixed | `MODELS`/`VALID_COMPOSITION_MODELS` import-time globals; lazy melody_core (gated `PERIODIC_USE_MELODY_CORE`) + `subject_generator.generate` imports |
| 31 | `driver` | shell (assembler) | `compose(brief_dict, …) -> ComposeResult`, `harpsichord_scoring`, `scoring_from_forces`, sidecar helpers | `CompositionModel` (registry), `Tracer`, `NoteWriter`, `MidiWriter`, `Humaniser`, `RngSource` | Inject every shell port + the model registry; assert on `ComposeResult`; `Buffer*Writer` for no-disk runs | executor_shell | global tracer state (`reset_tracer`/`set_trace_enabled`); `get_model()` registry not injected; hardcoded YAML reads via `_ROOT` |
| 32 | `brief-resolver` (`brief/brief_resolver.py`) | shell (resolver) | `resolve(genres_dir, affects_dir, brief) -> ResolvedBrief` | `CompositionModel` (`resolve_knobs`/`journey_labels`/`prepare_exordium`), `RngSource` | Inject `genres_dir`/`affects_dir` (already params) + mock registry + `ScriptedRng`; assert on `ResolvedBrief` | executor_shell | `EXORDIA_DIR`/`INSTRUMENTS_DIR`/`ENSEMBLES_DIR` import-time global Paths (`:40`,`:19-20`); lazy `mix.ensemble` import (`:236`) |
| 33 | `output-writers` (`exordium_writer.py`, `subject_writer.py`) | shell (`NoteWriter`/`MidiWriter`) | `write_mid`, `write_note`, `write_yaml`, `write_stats`, `_write_mid`, `_write_note`, `_Event`, `degrees_to_midi_with_octave` | `NoteWriter`/`MidiWriter` (they are the impls) | Use `Buffer*Writer` fakes for pipeline tests; **byte-identity guard = contract test on the real `NoteWriter`** | mixed | `SUBJECT_MIDI_CEILING` import-time fs read (`exordium_writer.py:91`); `main()` lazy `brief_resolver` import (`:1057`); hardcoded I/O, no in-memory buffer |

---

## Part 4 — Fixture/builder layer + isolation blockers

### 4.1 The `common/testing` builder layer (kind-1 fixtures)

A new module so tests construct DTOs without re-deriving valid field
combinations. Each builder supplies obvious defaults and accepts overrides; the
DTO `__post_init__` asserts remain the falsifier (a builder cannot smuggle an
invalid object past them).

| Builder | DTO | Why it is needed first |
|---|---|---|
| `a_note(...)` | `Note` | Universal boundary type; every renderer/checker/scorer test uses it. |
| `a_brief(...)` | `ResolvedBrief` | 40-field input to almost every planner/model seam; hand-building is error-prone. |
| `a_scoring(...)` | `Scoring` (+ `Instrument`) | Required by arc/cadence/episode/render; carries voice compasses. |
| `a_grid(...)` | `HarmonicGrid` (+ `HarmonicSlot`) | Required by spelling, checker, figure_select, all renderers. |
| `a_plan(...)` | `FormalPlan` (+ `EntrySpec`/`EpisodeSpec`/`FigurationSpec`/`CadenceSpec`/`DramaturgicArc`) | Input to `render_body`, tracer, checker. |
| `a_pair(...)` | `GeneratedSubjectPair` | The dropped coupling: lets episode/exordium/imitative tests run without `SubjectSource`. |
| `a_skeleton(...)` | `PairedSkeleton` | The `CounterpointSolver` input that unlocks the solver from the pair. |
| `a_solver_config(...)` | `SolverConfig` (44 fields) | Injected into `CounterpointSolver` so no `solver_config.yaml` read. |
| `a_cadence_policy(...)` / `a_cadence_template(...)` | `CadencePolicy` / `CadenceTemplate` | Injected so no policy/template YAML read. |
| `a_profile(...)` / `a_target(...)` | `HumanisationProfile` / `RenderTarget` | Injected into `Humaniser` so `humanise()` is pure. |
| `a_figure(...)` | `Figure` | Builds the `FakeFigureSource` tables. |
| `a_variant(...)` | `GaitVariant` | A fully-resolved variant lets periodic/ground renderers run RNG-free. |
| `a_reach(...)` / `a_geometry(...)` | `InstrumentReach` / `StringGeometry` | Test `forces` reach/veto without instrument YAML. |

### 4.2 Isolation blockers (the full list)

Grouped by fix-class. Each must move behind a port (kind 3/4) or gain an
explicit reset / injected value, else test state bleeds.

#### A. Module-global caches (move behind a port OR add explicit reset)

| Component | Blocker | file:line | Fix |
|---|---|---|---|
| `figure_select` | `_melodic_cache` / `_bass_cache` persist across calls | `episode/figure_select.py:113-114` | Inject `FigureSource`; `figure_targets_for_voice(figures=…)`. |
| `melody_head` (periodic) | `_pool_cache` reads vocab YAML on first call | `figuration/melody_core/melody_head.py` (`_load_pool`+`_pool_cache`) | Inject the gesture pool (a `FigureSource`-style provider) into `choose_head`. |
| `harmonic-planner` | `_FUNCTION_TABLE_CACHE` + `functions.yaml` first-call read | `planner/harmonic_planner.py:73`, `:341-364` | Pre-seed/inject the function table; reset fixture between tests. |
| `cadence-engine` | `_POLICY_CACHE` / `_METRES_CACHE` never cleared | `cadence/cadence_policy.py:77-78` | Inject loaded `CadencePolicy`/`CadenceTemplate`; the loaders become edge-only. |
| `cpsat-solver` | `_CS_WEIGHTS_CACHE` for process lifetime | `subject_generator/countersubject.py` (`_load_cs_weights`) | Behind `SubjectSource`/`CounterpointSolver`; inject weights into `SolverContext`. |
| `subject-generator-engine` | `_gestures_cache` / `_km_templates_cache` first-call | `subject_generator/gestures.py`, `rhythm_enum.py` | Behind `SubjectSource`; warm serially before any pool. |
| `episode-solver` | `PAIR_SPIKE_SINK` runtime-mutable global | `solver_pair.py:190`; facade `episode_solver.py:137-159` | Make it a parameter on the solve call (or a no-op default); never set in core. |

#### B. Import-time side effects (move read past the import boundary)

| Component | Blocker | file:line | Fix |
|---|---|---|---|
| `theory-utils` | `sg_constants` reads `sg_tunables.yaml` at import (`_TUNABLES`) | `subject_generator/sg_constants.py:34` | Make the tunables dict injectable; stop reading YAML at import. |
| `theory-utils` | `assert_r014_ordering(tunables=_TUNABLES)` at import | `subject_generator/sg_constants.py:40` | Defer to first use, not import. |
| `common-domain` | `constants` reads `os.environ` at module init (`PERIODIC_USE_MELODY_CORE`, `MELODY_HEAD_*`) | `common/constants.py` | Resolve env once at the `driver` edge; pass derived flags as values. |
| `common-domain` | `treatment_table._load()` reads `_TREATMENTS_PATH` on first `load_treatment` | `common/treatment_table.py` | Inject the treatment table (a value), or a reset fixture. |
| `entry_renderer` | `fragment_head_size()`/`fragment_follower_delay()` read `treatments.yaml` at import | `entry/entry_renderer.py:43-44` | Defer to call time; or seed the treatment cache in the fixture. |
| `exordium` / `output-writers` | `SUBJECT_MIDI_CEILING = _load_tessitura_ceiling()` reads `harpsichord.yaml` at module load | `exordium/exordium_writer.py:91`, `:69` | Precompute the ceiling and inject as a value (module constant set at the edge). |
| `episode-solver` | `_FacadeModule` mutates `sys.modules[__name__].__class__` at import | `episode_solver.py:159` | Benign for isolation but documented; keep behind the facade, do not rely on it in tests. |
| `cpsat-solver` | import-time lookup tables via `harmony.degree_distance` | `subject_generator/solver.py` (module level) | Deterministic; acceptable, but document non-resettability. |
| `tracer` | `TRACE_ENABLED` global + lazy `_tracer` singleton | `tracer.py:22`, `:189` | Replace with the `Tracer` port; `NullTracer` default in tests. |
| `mix`, `brief-resolver` | module-global Paths (`_ENSEMBLES_DIR`…, `EXORDIA_DIR`/`INSTRUMENTS_DIR`/`ENSEMBLES_DIR`) fixed at import | `ensemble.py:51-53`; `brief_resolver.py:40`,`:19-20` | Inject the directories as parameters (resolver already takes `genres_dir`/`affects_dir` — extend the pattern). |

#### C. Mandatory-subject-pair couplings (the call-path lock)

The episode engine and several planners require a `GeneratedSubjectPair` only
because the *caller* threads one; the requirement is type-level, not logic-level
(component_map §3.5). Cutting it is what unlocks the soft-cost solver for
periodic/variation.

| Component | Blocker | file:line | Fix |
|---|---|---|---|
| `episode-solver` (via `CounterpointSolver`) | solver call path reachable only through the imitative pair | (call-path, not a line) | **Port takes a minimal skeleton (`PairedSkeleton` + grid context), NOT a `GeneratedSubjectPair`.** This is the load-bearing decision of Part 2. |
| `harmonic-planner` | `plan_harmonic_grid` requires a real pair when entries present | `planner/harmonic_planner.py:869` | Accept entry harmony from a skeleton/`EntrySpec` slice, not the full pair. |
| `episode-render` | `render_episode` hard-requires `pair: GeneratedSubjectPair` (the renderer, not just the solver) | `episode/episode_renderer.py:161` | De-pair the renderer: take `EpisodeSpec` + skeleton + `HarmonicGrid` instead of the pair. The unlock is TWO-site (the solver port is already pair-free). |
| `episode.episode_planner` | all public fns require a caller-supplied pair | (surface notes) | Extraction fns (`extract_paired_skeleton`) take the pair; downstream takes the skeleton — keep the split. |
| `ImitativeModel` | `build_sections`/`render_body` assert `pair is not None` | `composition_model/imitative.py:193,262` | Correct for the imitative model; tests inject `a_pair(...)`. Other models pass `None`. |

#### D. Lazy / dynamic imports that cannot be patched at module top

These break cycles today but defeat import-time mocking; each becomes an
injected port parameter.

| Component | Blocker | file:line | Fix |
|---|---|---|---|
| `ImitativeModel` / `composition_model` | lazy `from subject_generator.generate import generate` | `imitative.py:167`; periodic gated by `PERIODIC_USE_MELODY_CORE` | Inject `SubjectSource`. |
| `subject-generator-engine` / `cpsat-solver` | lazy `forces.playability`, `checker.piece_checker` inside fns | `generate.py:96,146,854,892`; `countersubject.py:434` | Inject the predicate (`is_parallel_perfect_pair`) / compasses as params. |
| `exordium` / `output-writers` | `main()` lazy-imports `brief_resolver` | `exordium_writer.py:1057` | Pass the resolver in; library fns never import it. |
| `brief-resolver` | lazy `mix.ensemble.load_ensemble_binding` | `brief_resolver.py:236` | Inject the ensemble loader (only triggered when an ensemble is present). |
| `entry_renderer` | lazy `tie_suspensions` (pulls `metre.is_strong_beat_onset`) | `entry_renderer.py:279` | Pure lib — acceptable; document the suspension-only path. |

#### E. Single-authority predicates that must NOT be mocked

| Component | Symbol | file:line | Note |
|---|---|---|---|
| `checker/piece_checker` | `find_pair_parallels` / `is_parallel_perfect_pair` (D010) | `piece_checker.py:773-796` | Shared by the checker AND the generators as the sole parallel-perfect authority. It is kind 2 (pure) — tested directly, never faked; mocking it would silently diverge generator validation from the gate. |

---

### Closing note

The cheap, high-leverage cuts are the shell ports (`Tracer`, `RngSource`,
`NoteWriter`/`MidiWriter`, `Humaniser`) and the two cache-fronting service ports
(`FigureSource`, `SubjectSource`): they turn ~20 of the 34 components into
golden-testable pure cores with no logic change. The one *design* decision that
unlocks the prize asset is typing `CounterpointSolver` on a **skeleton**, not a
`GeneratedSubjectPair` — that dropped requirement -- realised at BOTH episode sites (the solver port AND `render_episode`, `episode_renderer.py:161`) -- detaches the soft-cost
episode engine from the imitative call-path (component_map §3.3, §3.5).
```
