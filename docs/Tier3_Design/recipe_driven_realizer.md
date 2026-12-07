# Tier3_Design — The Mined-Grammar Figuration Realizer (`src/realizer/`)

Status: BUILT (corrected 2026-09-15). `src/realizer/` first landed at `398af4af` (2026-07-16) and is the one
figured-surface engine since the VM migration (`vm_migration.md`); T10 (`ea2e17f3`, 2026-08-14) deleted
`render_figuration` and the budget family, `rhythm_budget.py` included. Not built from the §8 module table:
`realize_residue.py`, `realize_neighbour.py` (deferred, `realize_table.py:20-22`) and `realize_suspend.py`
(parked); `realize_figure` is a function in `realize_table.py`, and `oscillate` dispatches to
`realize_osc_axis`. `figuration/...` paths in the body are pre-migration homes; §4.9 and Appendix A carry
the live ones. `music_math`, cited for L005 in the body, was never built: L005 now names `theory.metre` and
`common.constants_duration`. §10's round-trip modules (`roundtrip_vm`, `prescribe`, `detect_eval`) were retired
2026-09-15 (see §10). Originally: DESIGN (E001 — full end-to-end design before code). No code in this document.
Supersedes: the note-making role of `figuration/rhythm_budget.py` + the emergent-contour
figure families, and the `figure_isa` delegation seam, for genres routed through the
device-schedule VM. Owner engine stays: `device_schedule` VM (planner), `cadence` engine,
subject generator, `HarmonicGrid`, `spell_and_emit`, `find_pair_parallels`. (Corrected 2026-12-07: the
subject generator's cell draw, `generate_subject_cell`, was deleted 2026-08-19 with the kopfmotiv engine,
`128812bf7`; the spun cell is drawn from the mined vocabulary by
`composition_model.device_schedule_cells.draw_cell`, §7.5.)

Design lineage: synthesis of three proposals. CORE = the pure-function-per-primitive engine
(Angle B). Grafted on: carry-alongside recipe plumbing, per-field determinism salts, the
single-knob dark rollout, and the inverse-of-`figure_shapes` construction invariant (Angle A); the
falsifiable pre-emit construction contract, the runner/holder role model, and the honest per-bar
figure trace (Angle C). Rejected: Angle A's float golden-ratio (Weyl) selector (byte-identity
hazard + asymptotic starvation on short spans); Angle A's `FigureProgram` intermediate; Angle C's
deferred whole-piece single spell (a D008 cross-seam-parallel trap) — both deferred, not adopted,
in v1.

This revision folds every adversarial-review finding verified against source this session (all
line/predicate claims below were read, not assumed). The four load-bearing corrections are: (a)
the four inverse-contract constants are **hoisted to `common/constants.py`** so the realizer never
imports `analysis/` (A009) and never duplicates a constant (L002/L017); (b) an **arch arpeggio
that turns around re-DETECTs as `F.osc_axis`** — confirmed against `figure_shapes_osc.osc_mask`
(fires on `toks[i].midi == toks[i+2].midi`) — so `broken_chord` stays osc-clean by SKIPPING a rung
at each arch turn (§5.1, the held-pedal arch); (c) the **bar-budget run-packing loop is pinned** (§5.0);
(d) the round-trip gate gains a **harmony-agreement pre-gate, precision floors, an explicit
prescription-emitter + ingestion path, and a pipeline-calibrated LAYER-1 predicate fork** (§10).

---

## 1. Problem and root cause — the delegation seam

The pipeline mines a **grammar** (device schedule + per-figure recipes + subject cell) and throws
most of it away at generation time. The note surface is **not** a function of the mined grammar;
it is a function of a hand-tuned budget computer. The failure is one seam, failing in three places:

1. **It dies at LOAD.** `grammar_recipes._figure` constructs `FigureRecipe(name, realize)` reading
   **only** `raw["realize"]` (validated against `figure_isa.PRIMITIVES`). Every mined key —
   `currency`, `contour`, `direction`, `axis_interval`, `notes_per_run`, `evidence` — is silently
   discarded before the executor runs. `recipe_types.FigureRecipe` is frozen with exactly two fields.

2. **It dies at DISPATCH.** `device_schedule_model.render_body` (lines 230-235) calls
   `render_figuration(spec=fg, ..., figure_family=family, tracer=tracer)`, where `family` comes
   from `FigurationSpec.figure_family` (set by `device_isa._spin`/`_pedal` to the hardcoded strings
   `"spun_dialogue"` / `"pedal"`). No `FigureRecipe`, no mined distribution, **no RNG** cross this
   boundary. `figure_isa.bind_figure` is dead code (grep-confirmed never called).

3. **It dies at NOTE-MAKING.** The family renderer computes rhythm from `rhythm_budget.py` (linear
   density arc `FIGURATION_SOPRANO_DENSITY_CALM=2.0 -> _PEAK=2.75` + bass-complement band) and an
   **emergent** contour (peak = the chord tone *nearest* the previous bar's peak — a
   proximity/`place_near` mechanism, exactly the class L025 forbids). Run length and figure shape
   are **hardcoded** per family (`_SCALAR_PATTERN=(0,1,2,3,4,3,2,1)`, chromatic offset tables,
   bariolage's six fixed figures).

**Root cause (one sentence):** the executor selects a note-maker by a **family string** and the
note-maker **computes** its surface from an internal budget, so the mined per-figure distributions
have no consumer — dropped at load, absent at dispatch, re-invented at note-making. The fix is not
to patch any one family; it is to replace the family-string delegation with a **recipe-driven
realizer** whose only note-shape input is the mined distribution, resolved deterministically by
position. This is a design defect against **A003** (rules-are-data), **A002** (one engine),
**A001** (declarative dispatch), and **L025** (explicit octave, no proximity contour).

---

## 2. Goal and non-goals

### 2.1 Goal

A from-scratch, deterministic **figuration realizer** that makes the note surface a function of the
mined grammar. A `FigurationSpec` span + the `MinedFigureRecipe` for its figure(s) + the
`HarmonicGrid` + the span's **position** deterministically produce the `list[Note]` for that span —
every note value drawn from the mined **`currency`**, and contour / run length / oscillation reach
from the **authored** shape (`base_recipes.yaml`; #0293 reduced the overlay to currency alone,
because the shape fields are pinned by the classifier's constants and carry no slice signal — §4.3),
every pitch computed by explicit octave (L025). Same seed produces byte-identical output; the
aggregate statistics of the surface re-mine to the grammar it was told to emit (the round-trip).

### 2.2 Non-goals (explicit scope boundary)

- **Not** a rewrite of the correct, law-checked layers. `HarmonicGrid`, `spell_and_emit`,
  `find_pair_parallels`, the `_skeleton` register primitives, `figuration_span_frame` roles,
  `render_spun_span`/`figuration_spun_cell`, the subject generator, and the cadence engine stay
  **verbatim**. Only the budget-compute figure-MAKING layer is replaced.
- **Not** a continuous-engine replacement in v1. `figuration_spun_thread` *(deleted 2026-09-15 as
  `realizer/spun_thread`, operator ruling)* (the fortspinnung WHEEL —
  absolute-midi, off-bar, own descending-fifths bass, gated by `spec.continuous`) is a distinct
  track; the realizer is scoped to the **bar-tiled** families.
- **Not** a byte-identity migration. Per operator ruling (E008), acceptance is fresh re-derivation
  + the ear, never comparison with a prior render. "Byte-identical per seed" means only
  within-run reproducibility (A005).
- **v1 is two-voice** (operator: "2-voice until fugues"). Interior fill (>2 voices), N-way pairwise
  veto, and the 2-voice `render_cadence` template limit are §11 roadmap items (D014).

### 2.3 What the goal requires that this approach does not fully deliver (analysis, not deferral — D014)

Each parked item carries an escalation reference.

- **The reference genre barely exercises the figure path.** On `prelude_fortspinnung` the 16 body
  bars are **`F.subject`** (recipe has no mined params, `n.runs=0`); the body's corpus character
  enters through the drawn `GestureCell` spun un-snapped, not through figure recipes. The mined
  **figure** recipes reach only the **pedal-gather** (`F.arpeggio`/`F.scale`) and, through the
  cadence engine, the **close**. So "the surface is a deterministic function of the mined figure
  grammar" is fully true for the gather, and true-by-dispatch-unification (not by figure params) for
  the body. The realizer must not fabricate params the body lacks. Escalation:
  `figure_recipe_mining.md` §7; a body-figure-driven genre is §11 Phase 3.

- **Arch contour: within the bar via a turn-SKIP (pedal), phrase-level elsewhere.** Confirmed
  against `figure_shapes_osc.osc_mask`: a run where `toks[i].midi == toks[i+2].midi` is claimed as
  the oscillate family, so a NAIVE within-run arch (which revisits a chord tone two positions later
  at its turn) re-DETECTs as `F.osc_axis` — the source of `F.arpeggio`'s 0.58 corpus recall. The
  held-pedal `broken_chord` reproduces the 62% arch WITHIN the bar anyway, by SKIPPING one rung at
  each turn (summit→summit-2, trough→trough+2), so no pitch recurs two positions back and the run
  stays osc-clean (`_arch_rung`, §5.1) — the same trick `cadence_arch` always used at its single
  turn. This is what lets a wide 9/8 pedal bar be one traveling gesture instead of a looped cell.
  (The earlier design laid strictly **monotonic** runs and reproduced the arch only as a phrase-level
  register envelope; the pedal-richness session, 2026-08-19, moved the arch into the bar.) Escalation:
  §5.1; the ear judges the result (E003).

- **`F.suspension` and cadence-`oscillate` mined params have no v1 consumer.** `suspend`/`oscillate`
  at `D.close` realise as cadence **tells** (a trill *sign* on the penultimate soprano note; a
  suspension prep/resolve split whose *type* is currently inert in `_insert_suspension`). The mined
  `F.suspension` currency and `F.trill/turn/neighbour` `axis_interval` drive nothing at the close in
  v1. The design **declares the close policy/template-driven**. Escalation: file finding
  `#NNNN cadence-tells-ignore-mined-params` (severity low); roadmap §11 P7.

- **Distribution fidelity is structural, not per-bar.** A 3-4-note arpeggio run cannot render a
  3-way currency split *within one run*; the selector reproduces the mined proportions **across the
  span's runs** (finite-exact under consecutive per-span indexing, §6.1). The acceptance gate checks
  **structural presence** (run length, band, leap/step, root motion, harmony agreement), not weight
  equality. The ear is the fidelity oracle. Escalation: §10; E003.

- **The subdivision-conditioning transform is under-specified by the mine.**
  `figure_recipe_mining.md` §2a states currency is subdivision-relative but does not prescribe the
  re-key. This design pins ONE named single-site transform (`condition_currency`, §6.4) with an
  explicit largest-remainder renormalisation, marked the one ear-gated knob. Escalation: §12 OQ-1;
  named review-gate (E007), validated by the seed-1000 audition.

- **Mode conditioning is inert in v1.** The artifact ships `n.maj`/`n.min` as evidence **counts**,
  not split distributions; the currency/contour/axis distributions are pooled. `Locus.is_minor`
  therefore does not alter any `pick` in v1 (single grammar). Per-mode mined distributions are a
  §11 roadmap item. The interface carries `is_minor` but the resolution path documents it as a
  no-op until the mine emits split distributions.

---

## 3. Architecture overview

```
                                 PLANNER  (imperative shell; the ONLY RNG — A005)
  ┌───────────────────────────────────────────────────────────────────────────────────────┐
  │ device_grammar.json ─ walk_schedule(grammar, rng) ─────────► device plan (ends D.close) │
  │                        _tile(...) ─────────────────────────► blocks (start_bar,bars,dev) │
  │ subject block ──────── generate_subject_cell(brief, rng) ──► GestureCell   (MANDATORY)   │
  │ base_recipes.yaml + figure_recipes.yaml ─ realize_recipe_load.load_recipes ─► dict[str,   │
  │        MinedFigureRecipe]  (devices/rules from base; figures OVERLAID by mine; merge asserts) │
  │ device_isa.realise_device(...) ───────────────────────────► list[FigurationSpec]        │
  │ realize_plan.build_resolved_plan(blocks, recipes, brief) ─► ResolvedPlan                │
  │       (SpanRecipe per span: figure_bars[Euclid spread of expands] + phrase_index/         │
  │        base_subdivision[from brief])                                                      │
  │ plan_cadences(...) ───────────────────────────────────────► list[CadenceSpec] (final PAC)│
  │ plan_harmonic_grid(...) ──────────────────────────────────► HarmonicGrid                │
  └───────────────────────────────────────────────────────────────────────────────────────┘
        │  frozen plan (no seed, no RNG downstream)
        ▼
                            REALIZER  (functional core; pure; deterministic — A008/A005)
  ┌───────────────────────────────────────────────────────────────────────────────────────┐
  │ render_body:  carry = SpanCarry.empty()                                                  │
  │   for each FigurationSpec fg (sorted by start_bar):                                       │
  │     if brief.realizer=="vm" and (sr := plan.span_recipes.get(fg.start_bar)) is not None: │
  │        notes, carry = realize_span(spec=fg, resolved=..., grid=..., carry=carry, ...) ◄ NEW│
  │     else: notes = render_figuration(spec=fg, figure_family=...)                  ◄ legacy │
  │   merge with render_cadence(CadenceSpec, ...);  final seam-veto report (D012)             │
  │                                                                                          │
  │   realize_span(spec, resolved, grid, carry):                                             │
  │     figures = sr.figure_bars                                                                  │
  │     if all(v=="F.subject"):  return render_spun_span(spec,...second_voice=_moving_peer)  │
  │           ── UNIFORM subject span DELEGATES WHOLE to the ear-tuned spinner (returns Notes)│
  │     # else UNIFORM figuration span (v1) — MIXED-figure span deferred to Phase 3            │
  │     roles = RealizeRoles from figuration_span_frame._line_roles(spec) + _skeleton         │
  │     raw: RawVoices = {runner:[], holder:[]}                                               │
  │     for bar i in [0, fg.bars):                                                            │
  │        recipe = recipes[figures[i]]      (V.x residue -> nearest primitive TABLE + TODO)    │
  │        slot   = slot_at(grid, bar_onset)                                                  │
  │        ctx    = RealizeCtx(recipe, slot, cell, bar_start/end, metre, frame_key, locus_i, │
  │                            roles, prev_run_pos, seam_prev_pitch)                          │
  │        runner_bar = pack_runs(ctx, realize_figure)   ── §5.0 bar-budget loop ──┐           │
  │                       realize_figure = _REALIZERS[recipe.realize](ctx)  (A001 table)        │
  │                          resolve mined dist by consecutive per-span ordinal (Euclid)      │
  │                          lay EXPLICIT-octave pitches via pos_midi  (L025)                 │
  │        assert_run_realizes(figure, bar_notes=runner_bar, slot)  ── inverse of figure_shapes   │
  │                          (D010/E007: run-min, band, leap/step, NO osc two-back, strong-   │
  │                           beat chord tone, first-note chord-tone/step-approach R015)      │
  │        holder_bar, hpos = build_companion(runner=runner_bar, ctx, kind)                   │
  │                          every candidate vetoed by find_pair_parallels vs runner (D013)   │
  │        raw[runner]+=runner_bar ; raw[holder]+=holder_bar ; thread prev positions          │
  │     notes = spell_and_emit(raw, grid)     ── ONE spell per SPAN (both voices coordinated) │
  │     assert_in_range(notes, scoring) ; figuration_bass_rhythm_faults(notes, spec)          │
  │     seam-veto notes' opening vs carry (find_pair_parallels); return notes, updated carry  │
  └───────────────────────────────────────────────────────────────────────────────────────┘
        │  body/gather Notes  +  render_cadence Notes  ─────►  final list[Note]  (onset,voice)
        ▼
                            ACCEPTANCE  (§10: ear-free layers + operator ear)
```

*As built since `prelude_voices.md` §10 S1.5b R0 (the seam carry):* the role-keyed `SpanCarry` drawn here is
retired. ONE voice-keyed carry, `realizer.seam_carry.SeamCarry`, holds every span's close, one tail per voice
index; the shared span-render loop (`realizer.span_render_loop`) builds it from the notes each span RENDERED
(`span_close`) and hands it to the next span. A pedal span's opening is checked against a pedal close only and a
parallel there is LOGGED (`seam_faults`), never vetoed -- the checker's `parallel_perfect` warning is the backstop.
*Since the parts core's M1 (`figure_memory.md` S6):* a spun span reads NO carry -- its notes are planned, and each
part's seam context is its own previous planned notes (`SpunWindow.prev_runner` / `prev_second`, S4.2) -- so
`spun_prior`, `window_close` and the companion state are deleted, and `realize_span` returns the span's
`SpunEmit(notes, lines)` (a pedal span's with no lines).

For register-planned forms, the VM spells each pedal span before the register solve. The walking holder chooses
within its physical compass and each drone holds the holder pitch carried into that bar. The register script checks
the actual sounded pitches against apex and seam rules. The executor emits the same planned notes.

The realizer makes **only** the middle: which notes, at which values, in which shape. Harmony,
spelling, register resolution, parallel vetoing, subject drawing, and the close are the existing
law-checked layers, called at fixed points.

---

## 4. Frozen interfaces (E002)

New package `src/realizer/`. All dataclasses `@dataclass(frozen=True)` (L022). All calls
keyword-only (L020). No module in the package imports the planner or the analysis package (A009):
the realizer consumes the mined grammar as a **data artifact** (YAML), never the miner. Every
duration/onset value is produced through `music_math` (L005) — the raw `1/denom` and the budget
accumulation are `music_math` calls, never bare `Fraction` arithmetic.

### 4.0 The four inverse-contract constants — hoisted to `common/constants.py` (resolves the A009↔L002 conflict)

`assert_run_realizes` must use the **exact same** thresholds `figure_shapes.classify` reads, or the
round-trip cannot close. Confirmed: `figure_run.py` declares `LEAP_SEMITONES=3`, `RUN_MIN=3`,
`FRAME_DENOM=4`, `FIG_DENOM_MIN=8` **locally** (only `STEP_SEMITONES` already imports from
`common.constants.PIECE_STEP_MAX_SEMITONES`). The realizer may neither import them from `analysis/`
(A009) nor re-declare them (L002/L017). Resolution: **hoist all four to `common/constants.py`**
(they carry cross-package normative force — they bind analyser AND realizer to one inverse
contract), have `analysis/device/figure_run.py` import them (the pattern it already uses for
`STEP_SEMITONES`), and have `realizer/realize_contract.py` import them from `common`. Both packages
point at `common`, not at each other — A009 preserved, one source of truth (L002/L017).

```python
# NEW in common/constants.py (names to confirm at wire-in, OQ-6):
PIECE_LEAP_MIN_SEMITONES: int = 3    # a melodic leap (minor third or wider)
FIGURE_RUN_MIN_NOTES:       int = 3    # a figuration run needs >= 3 notes to count
FRAME_DENOM_MAX:          int = 4    # rhy denom <= 4 = the sustained frame
FIGURATION_DENOM_MIN:     int = 8    # rhy denom >= 8 = the figuration band
# STEP: reuse the existing PIECE_STEP_MAX_SEMITONES (= 2). No fourth duplicate (L017).
```

### 4.1 The distribution kernel (`realize_dist.py`)

```python
Key = int | str                        # int: denom / semitone; str: contour/direction token
SPREAD_PERIOD: int = 100               # weights sum to 100 (grammar_yaml_schema.md §2)

@dataclass(frozen=True)
class Dist:
    """A mined weighted distribution: (key, weight) pairs, keys ascending, weights sum to 100."""
    pairs: tuple[tuple[Key, int], ...] # canonicalised sorted-by-key at load (never YAML order)
    # __post_init__ asserts: non-empty; keys strictly ascending & unique; each weight in 1..100;
    #                        sum(weights) == SPREAD_PERIOD.
    def spread(self) -> tuple[Key, ...]:   # deterministic maximally-even placement, len==100
        ...
    def pick(self, *, index: int) -> Key:  # spread()[index % SPREAD_PERIOD] — pure, finite
        ...
```

**`spread()` — pinned multi-key algorithm (largest-deficit sequential apportionment).**
Bjorklund is only canonical for two symbols; for k>2 keys the placement must be pinned with a
total tie-break. Algorithm (deterministic, no float ambiguity — compare cross-multiplied
integers, never floats):

```
emitted[k] = 0 for each key k (in ascending key order)
for slot i in 0..99:
    # ideal cumulative count of key k after slot i is  w_k*(i+1)/100
    # choose the key with the largest deficit  ideal_k - emitted_k , i.e. maximise
    #   w_k*(i+1) - emitted_k*100   (integer; no float), ties broken by ASCENDING key order
    pick k* = argmax_k ( w_k*(i+1) - emitted_k*100 )   [tie -> smallest key]
    out[i] = k* ; emitted[k*] += 1
# invariant: emitted[k] == w_k for every k after slot 99 (since ideal_k(100)=w_k)
```

Worked head for `{16:59, 8:23, 32:18}` (keys ascending 8,16,32): slots resolve to
`[16, 8, 16, 32, 16, 8, 16, 16, 32, 8, ...]` — the plurality key 16 dominates, 8 and 32 interleave
maximally-evenly. A golden fixture asserts the exact 100-slot array (E004). `pick` is a pure
function of `index`; **no float, no RNG** (rejects Angle A's `frac(irrational*n)` Weyl — both an
asymptotic-starvation and a cross-platform byte hazard).

### 4.2 The enriched recipe (`realize_recipe.py`) — carried ALONGSIDE, never mutating `FigureRecipe`

```python
@dataclass(frozen=True)
class RecipeEvidence:
    cells: int; pieces: int; runs: int; notes: int; maj: int; min: int
    chordtone_pct: int                              # evidence only (not a free mined param)

@dataclass(frozen=True)
class MinedFigureRecipe:
    name: str
    realize: str                                    # a figure-ISA primitive (figure_isa.PRIMITIVES)
    notes_per_run: tuple[int, int]                  # [lo, hi]; (0, 0) for F.subject / F.suspension
    currency: Dist | None                           # FREE mined; None when censored-only
    currency_censored: Dist | None                  # predicate-restated durations; None otherwise
    contour: Dist | None                            # broken_chord only ('arch'/'up'/'down')
    direction: Dist | None                          # scale only ('up'/'down')
    axis_interval: Dist | None                      # oscillate family only (keys = SEMITONES)
    evidence: RecipeEvidence
    # __post_init__: realize in PRIMITIVES; notes_per_run lo<=hi; a shape figure has at least one of
    #                currency/currency_censored; sum-100 already enforced by each Dist.
    def note_denoms(self) -> Dist:                  # currency if not None else currency_censored
        ...                                         # asserts one present for shape figures
```

`device_schedule/device_schedule_recipe_types.FigureRecipe(name, realize)` is **untouched**. `MinedFigureRecipe` is a
**new, parallel** carrier — one source of truth per path (P4).

### 4.3 Recipe load + merge (`realize_recipe_load.py`) — reconciled with `base_recipes.yaml`

```python
def load_recipes(*, base_path: Path, mined_path: Path) -> dict[str, MinedFigureRecipe]: ...
```

Merge policy (defensive; assume faulty YAML; #0293): **devices and rules stay from
`base_recipes.yaml`** (the mine ships only a `figures:` section), and so does the AUTHORED SHAPE —
`notes_per_run`, `contour`, `direction`, `axis_interval` come from the base figure, the mined
**`currency`** (+ `currency_censored`, `evidence`) from the overlay. For each figure: `realize`
**must agree** between base and mine (assert, with a fix message). A figure the base declares but the
mine omits keeps its authored shape with **no currency** (`currency=None`, `note_denoms` falls to
`currency_censored`) — never a silent drop; a figure neither shapes gets `(0,0)`/`None`, which
`resolve_run_len`/`resolve_axis` reject loud if a note-maker ever reaches them. Keys are
canonicalised sorted at load so YAML/dict insertion order never reaches the selector.

**`mined_path` is per SLICE (2026-08-05).** The loader is unchanged — it still reads a `figures:`
span from whatever file it is handed — but WHICH file that is now follows the composing slice:
`device_schedule_vm_route._overlay_path` returns the slice's own grammar when it carries a
`figures:` span, else the shared `figure_recipes.yaml`. The shared file is one slice's measurement
(the WTC-prelude workset), not an authored default, so serving it to a different slice would be
the deleted five-way classifier's collision in a third column; a slice's own overlay therefore
replaces it entire rather than per figure. Recipes are cached per resolved path, so two slices
that both fall back share one entry. `inventions` states its own; the prelude slices do not and
are byte-identical.

### 4.4 The carry-alongside plan (`realize_plan.py`) — no `FigurationSpec` widening

```python
@dataclass(frozen=True)
class SpanRecipe:
    start_bar: int                                  # == FigurationSpec.start_bar (the join key)
    figure_bars: tuple[str, ...]                      # one figure name per bar; len == spec.bars
    phrase_index: int
    base_subdivision: int                           # from brief (§6.4); NOT a corpus read
# As built (S1.0 C6, prelude_voices.md): `segment` and `span_start_bar` were removed -- always 0 and the
# span's own start bar, they are stated once by `realize_plan.span_locus`, the Locus the render and the
# texture planner's `holder_by_bar` both draw at.

@dataclass(frozen=True)
class ResolvedPlan:
    span_recipes: dict[int, SpanRecipe]             # start_bar -> SpanRecipe
    recipes: dict[str, MinedFigureRecipe]             # figure name -> mined recipe

def build_resolved_plan(*, blocks: list[tuple[int, int, str]],
                        recipes: dict[str, MinedFigureRecipe],
                        brief: "ResolvedBrief") -> ResolvedPlan: ...
```

`FigurationSpec` gains **no new field**; the join is by `start_bar` (rejects dual-source-of-truth,
P4). **`figure_bars` resolution:** a device's `DeviceRecipe.expands` is a weighted figure mix. In the
planner, `build_resolved_plan` fills `figure_bars` by a **deterministic Euclidean `spread`** of
`expands` over the device's bars (the same `Dist.spread` kernel; the planner may equivalently draw
with rng, but the position-stable spread is preferred so the trace is honest). For v1
`prelude_fortspinnung` every device is single-figure, so `figure_bars` is `("F.subject",)*bars` /
`("F.arpeggio",)*bars` trivially. Multi-figure spread is specced now, first exercised Phase 2/3.

### 4.5 The resolution context (`realize_context.py`) — M001 bundle, pinned mixing formula

```python
PosMidi  = Callable[[int], int]                     # figuration._skeleton.PosMidi (pos -> midi)
RawNote  = tuple[Fraction, Fraction, int, int]      # (onset, duration, natural_midi, degree_1based)
Realizer = Callable[["RealizeCtx"], list[RawNote]]  # each PURE, per-run

# Per-field independent phase salts (Angle A graft) — local named constants (L002):
_KIND_CURRENCY, _KIND_CONTOUR, _KIND_DIRECTION, _KIND_RUNLEN, _KIND_AXIS = range(5)
_KIND_SALT: tuple[int, ...] = (0, 17, 29, 43, 57)   # distinct per-field phase offsets
_MIX_PHRASE, _MIX_SEGMENT, _MIX_SPANBAR = 131, 89, 71   # coprime span-base multipliers

@dataclass(frozen=True)
class Locus:
    phrase_index: int; segment: int; span_start_bar: int   # V001 span-stable position axes
    base_subdivision: int; is_minor: bool                  # is_minor INERT in v1 (§2.3)
    def stream_index(self, *, kind: int, ordinal: int) -> int:
        """Pure, no hidden state (V001). ordinal is the CONSECUTIVE per-(span,field) run counter
        (0,1,2,...), so within a span pick() walks spread() at consecutive offsets (finite-exact,
        §6.1). The span base gives cross-span variation; the per-KIND salt decorrelates fields."""
        span_base = _MIX_PHRASE*self.phrase_index + _MIX_SEGMENT*self.segment \
                  + _MIX_SPANBAR*self.span_start_bar
        return span_base + _KIND_SALT[kind] + ordinal

@dataclass(frozen=True)
class RealizeRoles:
    base_pos: int                                   # from _skeleton.voice_base_pos
    pos_midi: PosMidi                               # from _skeleton.key_pos_midi
    inst_low: int; inst_high: int                   # runner voice compass
    runner_voice: int; holder_voice: int            # ROLE, not register name (D011)
    lead_is_upper: bool                             # from figuration_span_frame._line_roles (L004)

@dataclass(frozen=True)
class RealizeCtx:
    recipe: MinedFigureRecipe
    slot: HarmonicSlot                              # from theory.grid_harmony.slot_at
    cell: GestureCell | None                        # drawn subject cell (F.subject only)
    bar_start: Fraction; bar_end: Fraction
    metre: tuple[int, int]
    frame_key: str
    locus: Locus
    roles: RealizeRoles
    run_ordinal0: int                               # consecutive run counter carried across bars
    prev_run_pos: int                               # runner register continuity across bars
```

### 4.6 Engine entry points (`realize_table.py`, `realize_span.py`, `realize_pack.py`, `realize_companion.py`)

```python
def realize_figure(ctx: RealizeCtx) -> list[RawNote]:
    """A001 dispatch: _REALIZERS[ctx.recipe.realize](ctx). Asserts the primitive is bound
    (a 'suspend' primitive is NOT in the table — the close is the cadence engine's job)."""

_REALIZERS: dict[str, Realizer] = {          # declarative table (A001/A002); no if-chain
    "broken_chord":  realize_broken_chord,
    "scale":         realize_scale,
    "oscillate":     realize_oscillate,      # dispatches osc_axis (diatonic) vs narrow (Phase 2+)
    "hold":          realize_hold,
    "state_subject": realize_subject,        # UNIFORM span -> delegates to render_spun_span
    # "suspend": NOT here — routes to the cadence engine (§7.5).
}

# Companion dispatch is ALSO a data table (A001), not a kind if-chain:
_COMPANIONS: dict[str, Callable] = {"support": _support, "peer": _peer, "drone": _drone}

def build_companion(*, runner: list[RawNote], ctx: RealizeCtx, kind: str
                    ) -> tuple[list[RawNote], int]:
    """kind in _COMPANIONS. Returns (holder_notes, last_position) — the last_position threads
    holder register continuity across bars (the legacy SecondVoice contract). Every candidate
    holder pitch is enumerated in a FIXED order (chord-tone offsets x octaves, no nearest tiebreak,
    L025) and vetoed against `runner` via find_pair_parallels at common offsets; the FIRST clean
    candidate is kept; if none clears, the holder RESTS (the figuration_inner_fill pattern)."""

def realize_span(*, spec: FigurationSpec, resolved: ResolvedPlan, scoring: Scoring,
                 bar_length: Fraction, metre: tuple[int, int], harmonic_grid: HarmonicGrid,
                 carry: "SpanCarry", tracer: Tracer = NULL_TRACER
                 ) -> tuple[list[Note], "SpanCarry"]:
    """The render_body seam replacement for one FigurationSpec. UNIFORM F.subject span delegates
    whole to render_spun_span (returns Notes). Otherwise per bar: pack_runs -> realize_figure +
    assert_run_realizes + build_companion, accumulate RawVoices, spell_and_emit ONCE per span,
    assert_in_range, post-render stall guard, seam-veto the opening against `carry`. Returns Notes
    (onset,voice) + the updated SpanCarry (this span's closing runner/holder pitches, by ROLE)."""
```

*(As built since S1.5b R0: `carry: SeamCarry` is required and voice-keyed, the return is `(notes,
CompanionState)`, and the pedal path LOGS its seam rather than vetoing it -- §3's as-built note. Since the parts
core's M1 the return is `SpunEmit(notes, lines)` -- a spun span's planned notes and its line plan's trace lines, a
pedal span's notes with no lines -- and the CompanionState is deleted, `figure_memory.md` S6.)*

### 4.7 The bar-budget run-packing contract (`realize_pack.py`) — §5.0, the actual rhythm

```python
def pack_runs(*, ctx: RealizeCtx, make_run: Realizer) -> list[RawNote]:
    """Tile successive runs from bar_start until the remaining budget < one grain. Each run
    re-resolves currency/contour/direction/run-len at ordinal = running run count (independent
    phases, §6.2). The last run is TRUNCATED at bar_end (drop any onset >= bar_end, R016). Residue
    smaller than one grain is left as a trailing REST (never a stretched note — D008: construct
    correct, do not repair). Deterministic; no RNG."""
```

### 4.8 The construction contract (`realize_contract.py`) — falsifiable, ships with reject fixtures (E007/E004)

```python
def assert_run_realizes(*, figure: str, bar_notes: list[RawNote], slot: HarmonicSlot,
                        metre: tuple[int, int]) -> None:
    """Pre-emit post-condition over ONE voice-bar: the exact INVERSE of figure_shapes.classify's
    precedence, so DETECT re-claims it (round-trip closes by construction, MODULO harmony
    agreement — §10.4). Uses the common inverse-contract constants (§4.0):
      broken_chord: every maximal run >= RUN_MIN chord-tone notes at denom >= FIG_DENOM_MIN, each
                    adjacent |delta| >= LEAP_SEMITONES between chord tones, AND osc_mask(bar_notes)
                    is ALL-FALSE (no toks[i]==toks[i+2] anywhere — else the run re-labels F.osc_axis,
                    the confirmed 0.58-recall leak); the run's FIRST note is a chord tone (no
                    leapt-into dissonance, R015);
      scale:        every run >= RUN_MIN one-direction notes, each |delta| <= STEP_SEMITONES, denom
                    >= FIG_DENOM_MIN; the FIRST note is a chord tone OR step-approached from the
                    prior note (R015);
      oscillate:    the run recurs on a FIXED axis pitch on alternate positions (osc_mask true) with
                    axis-partner interval in the recipe's axis_interval band;
      hold:         every note rhy_denom <= FRAME_DENOM (the sustained frame);
      ALL figures:    notes on strong metric positions {0,4,8,12 of a 16-slot bar} are chord tones
                    (R.metricConsonance PREVENTED at construction, not merely detected — D010).
    Ships with fixtures each branch MUST reject: an all-step 'arpeggio' (re-DETECTs F.scale); an
    arch/Alberti arpeggio with a two-back repeat (re-DETECTs F.osc_axis); a leaping 'scale'; a
    directionless (reversing) 'scale'; a drone 'hold' at denom 8; a strong-beat non-chord-tone run;
    a run whose first note is a leapt-into passing tone."""
```

### 4.9 Binding to the existing domain contracts

| Realizer produces / reads | Existing contract | Where (confirmed) |
|---|---|---|
| `RawNote = (onset, dur, natural_midi, degree)` | figuration-family pre-spelling tuple | `emission.emit.RawVoices` element (was `figuration._emit`) |
| `RawVoices = dict[int, list[RawNote]]` -> `list[Note]` | `spell_and_emit(raw, harmonic_grid)` (spells both voices together; **no per-note bypass flag**) | `emission/emit.py:57` (was `figuration/_emit.py`) |
| chord content per onset | `HarmonicSlot.chord_pcs / root_pc / raised_natural_pcs` | `common/domain_harmony.py` |
| span placement / carrier part | `FigurationSpec.{start_bar,bars,from_key,lead_part,progression,pedal_degree,spun_cell}` (`lead_part`: the owner part, a part index; `lead_role` until the parts core's K3) | `common/domain_plan_figuration.py:19` (was `domain_plan.py:134`; still re-exported there) (read-only) |
| pitch | `Note(pitch, onset, duration, voice, degree)` frozen | emitted only by `spell_and_emit` |
| parallel veto | `find_pair_parallels(a_notes, b_notes, va, vb)` | `checker/piece_checker_parallels.py:94` |
| ladder / register | `key_pos_midi`, `voice_base_pos`, `pedal_midi` | `register/skeleton.py` (was `figuration/_skeleton.py`) |
| whole subject span | `render_spun_span(*, spec, scoring, harmonic_grid, label, tracer)` (since the parts core's M1 it EMITS the span's planned windows from the line plan's door and returns a **`SpunEmit`**: the spelled Notes and the plan's trace lines, `figure_memory.md` S6) | `realizer/spun_gesture.py` (was `figuration/figuration_spun_gesture.py`) |
| subject cell | `GestureCell(intervals, durations)` frozen | `common/domain_subject.py:10` |

---

## 5. Per-primitive realizer specs

Each shape primitive is one pure `realize_*(ctx) -> list[RawNote]` for **one run** (M008: module
<=80 SLOC, function <=30 SLOC). `pack_runs` (§4.7) tiles runs into a bar. Every pitch is computed
from an explicit `(degree, octave, key)` position through `ctx.roles.pos_midi` (L025) — no
proximity, no `place_near`. Durations/onsets go through `music_math` (L005). The mined values below
are the confirmed `figure_recipes.yaml` (WTC-prelude workset).

### 5.0 The bar-budget loop (worked)

`pack_runs` fills a 4/4 bar (whole note = `Fraction(1)`; sixteenth = `Fraction(1,16)`; 16 grains):
run 0 (`ordinal 0`) resolves its grain + length + shape, emits from `bar_start`; run 1 (`ordinal 1`)
starts where run 0 ended; …; the last run truncates at `bar_end`; sub-grain residue is a trailing
rest. Consecutive ordinals mean the currency `spread()` is walked at slots `0,1,2,…` for this
span's runs of this figure — finite-exact (§6.1).

### 5.1 `broken_chord`  (F.arpeggio) — the held-pedal figure

`broken_chord` is reached ONLY for `pedal`-family spans (`realize_plan.vm_figure_bars`): every
other span is `state_subject` (spun delegation) or the close. So this primitive is the FIGURE OVER
A HELD PEDAL, and it is shaped for that case (`realize_broken_chord.py`, pedal-arpeggio-richness
session 2026-08-19).

- **Params:** `currency {16:47, 8:41, 32:12}` MINED (overlay); `contour {arch:62, up:22, down:16}`
  and `notes_per_run [3,4]` AUTHORED (`base_recipes.yaml`, #0293); `chordtone_pct 100` (evidence).
- **Root INCLUDED over the pedal (the D4 exception).** The ladder is built `include_root=True`
  (`chord_ladder_pos`). D4 excludes the root because a WALKING bass states it (83.3%); a HELD pedal
  sounds the root once and sustains, so the figure states it too — measured: the corpus upper voice
  over a pedal sounds the root in 99% of regions, interval 0 the single most-played tone at 21%
  (authored from the pedal-richness session's corpus scan of the WTC/organ preludes; source
  dossier retired in the canonical.db rebuild, #0269). A triad
  thus sweeps root/3rd/5th; a seventh keeps root-EXCLUDED 3rd/5th/7th (`include_root` only prepends
  the root where it stays a chord-tone leap run — a seventh's root wraps to a second, `_gaps_ok`).
- **Emission rule — the compass-bounded ARCH (not a monotonic sawtooth).** Per run resolve `N`
  (run len) and `denom` (grain); lay `N` rungs of a turn-SKIPPING triangle over `[0, span_rungs-1]`
  indexed by the bar-global note counter (`_arch_rung`, `2*span_rungs` octaves of the chord ladder).
  The triangle climbs to the summit, then repeats `[top-2 … 0, 2 … top]`, SKIPPING one rung at each
  turn so no pitch recurs two positions back (`toks[i] != toks[i+2]`, osc-clean, re-DETECTs
  `F.arpeggio`). This realises the mined `contour`'s 62% ARCH within the bar; the leading direction
  alternates by bar parity so two held bars of one chord differ. **Why an arch, not the old
  monotonic-reset sawtooth:** a period-`span_rungs` sawtooth (4 on a root-excluded triad) LOOPS in a
  wide bar — a 9/8 bar cycled the 4-note 3rd/5th/octave cell ~4x (`literal_repeat`, the reason 9/8
  was retired). The arch's period is `2*span_rungs - 2` (8 on a root-inclusive triad), which no
  engraveable bar (<= 18 notes) reaches 3 copies of. Adjacent chord tones are a third/fifth/octave
  apart (`|delta| >= LEAP_SEMITONES`). `assert_run_realizes` enforces `osc_mask(bar_notes)` all-False.
- **`cadence_arch` (the span's final, drive bar):** climbs (root-inclusive, so its climb does not
  loop in a wide bar either) to the summit, then funnels DOWN to the LOW 3rd (rung 1) — NOT the root.
  It sits at the span SEAM where the held pedal moves to the next span's root; landing on the root
  would double the bass root an octave up and the next arch's root-start would move with it in
  parallel octaves. Landing on the 3rd leaves the seam to resolve by contrary motion.
- **Worked bar (ctx: C major tonic pedal, base C4, N=12 at 1/16, lead-up):** root-inclusive triad
  ladder rungs `[C4,E4,G4,C5,E5,G5]` (span_rungs 6, top 5); arch rungs `0,1,2,3,4,5,3,2,1,0,2,3` →
  `[C4,E4,G4,C5,E5,G5,C5,G4,E4,C4,G4,C5]` — the root C sounds (three octaves of it), the bar climbs
  to G5 and arches back, `osc_mask` all-False, no period <= 6 repeats 3x. One traveling F.arpeggio,
  not a looped cell.

### 5.2 `scale`  (F.scale)

- **Params:** `currency {16:66, 8:23, 32:11}` MINED (overlay); `direction {down:56, up:44}` and
  `notes_per_run [3,5]` AUTHORED (`base_recipes.yaml`, #0293); `chordtone_pct 49` (evidence).
- **Emission rule:** per run resolve `N`, `denom`, `sign = direction.pick`. Lay `N` consecutive
  diatonic positions stepping by `sign` (`|delta| <= STEP_SEMITONES`), pitches via `pos_midi`
  (L025). The run's **first note is a chord tone** (or step-approached from the prior run's last
  note) so no dissonance is leapt into (R015). Strong-beat notes constrained to chord tones
  (metric consonance). Emit at `1/denom`.

### 5.3 `oscillate`  (F.osc_axis, V.neighbour, V.turn, F.trill) — split into two modules

- **Params:** `axis_interval` AUTHORED (`base_recipes.yaml`, #0293; keys = **SEMITONES**):
  `osc_axis {3:43,4:23,5:21,7:13}`, `trill {2:52,1:48}` (the 0-semitone repeated-note bin excluded),
  `neighbour {2:55,1:45}`, `turn {2:100}`. `currency` MINED for `osc_axis`; **censored** for the
  narrow subfamily (trill/turn/neighbour).
- **`realize_osc_axis.py` (reach 3..9 st = broken third / bariolage — diatonic, v1-eligible):** a
  fixed axis chord tone alternates with an **off-axis chord tone** a third/fifth away (`axis_interval`
  resolves the reach); the axis recurs on alternate onsets (so `osc_mask` claims it -> DETECT
  re-labels `F.osc_axis`). Natural-midi throughout; clean through `spell_and_emit`.
- **`realize_neighbour.py` (reach 1..2 st = neighbour/turn/trill — CHROMATIC, Phase 2+):** the
  off-axis note is a semitone/whole-tone chromatic neighbour. See §7.3 for the spelling seam (this
  module emits final-MIDI Notes **outside** the `RawVoices` stream — `spell_and_emit` has no bypass
  flag).
- **v1 scope:** `oscillate` is **dark** on `prelude_fortspinnung` (body is `F.subject`;
  cadence-`oscillate` is a tell). First exercised by a bariolage/murmur genre (§11 Phase 2), where
  `osc_axis` (diatonic) runs first; the narrow chromatic subfamily follows only after the spelling
  discipline is ear-checked (OQ-4).

### 5.4 `hold`  (F.hold) — the holder/frame line

- **Params:** `notes_per_run [1,2]` AUTHORED (`base_recipes.yaml`, #0293); `currency_censored
  {4:78, 2:19, 1:3}` MINED (denom <= `FRAME_DENOM`); `chordtone_pct 87` (evidence).
- **Emission rule:** 1-2 chord tones per bar at value `1/denom` (`denom in {4,2,1}`), sustained —
  the **frame** `R.roleBraid` reads (runner runs, this holds). Voice-agnostic (D011): register is
  set by `RealizeRoles`, not by the primitive. This is the default `build_companion(kind='support')`.

### 5.5 `suspend`  (F.suspension) — PARKED, policy-driven in v1

- **Mined params (design-time):** `currency_censored {8:70, 4:21, 2:7, 1:2}`; `chordtone_pct 31`.
  `F.suspension` ships **evidence-only** (no free param; honestly semi-circular; single-voice pieces
  carry zero `s`-flags).
- **v1 rule:** `suspend` is **not** in `_REALIZERS`. `D.close` is a `CadenceSpec` from
  `plan_cadences`; the suspension is realized by the existing `_insert_suspension` (prep held +
  resolve **down by step**, R015 — deterministic, splits into `VALID_DURATIONS` halves). The mined
  suspend currency is not consumed in v1 (§2.3 escalation P7). The primitive shape is documented so
  a `durezze e ligature` genre can later realize it as figuration.

### 5.6 `state_subject`  (F.subject) — the body: DELEGATE whole to the ear-tuned spinner

- **Mined params:** none (`n.runs = n.notes = 0`). Shape and rhythm **are** the drawn `GestureCell`.
- **Emission rule (corrected — reuse critique):** `realize_subject` does **not** re-tile the cell
  per bar (that would strand the module-private ear tuning in `figuration_spun_gesture`:
  `_bar_bases`/`_cell_reach` born-in-compass seating, the bar-parity rotation arch,
  `_BASS_LED_SUPPORT_LIFT` (since the N-voice parts core's K4 the seat-target file's `principal_lift`,
  `data/seat_targets/`, `nvoice_parts.md` §3.3) — plus, since #0229, the planner-stamped
  per-bar register the seat reads, which now carries the develop opening lift that used to be
  `_DEVELOP_SEAT_LIFT` in the seat; the rosalia agogic lean was in this list until it was deleted
  2026-08-15, see `prelude_subject_spine.md`). Because a v1 span is
  **uniform-figure**, `realize_span` detects an all-`F.subject` span and **delegates the whole span**
  to `render_spun_span(spec, ..., second_voice=_moving_peer, label="body")`, which returns spelled
  Notes merged directly in `render_body` — byte-unchanged from today (*since the parts core's M1 the
  spun notes are planned and the render only emits them: `figure_memory.md` S6*). The realizer unifies the
  dispatch and the emit tail; it does **not** re-realize the subject. (`render_spun_span` returns
  Notes, not RawNotes, so it cannot compose into the RawVoices accumulator — hence whole-span
  delegation, not bar-level adaptation.) If bar-level subject realization is ever needed (a
  figure-mixed body genre, Phase 3), `_cell_reach`/`_bar_bases`/the parity arch must first be
  promoted to a **public** seating helper and reused — never re-derived.

---

## 6. Determinism and variation strategy

The realizer is the **executor**: **no RNG** (A005). All RNG lives in the planner (schedule walk,
subject-cell draw, cadence variant; the `figure_bars` Euclidean spread is position-stable). Every
mined **distribution** resolves to ONE value by a pure, position-parameterised function (V001); runs
are laid to fill the bar budget (D005). Same `(grammar, seed)` produces byte-identical `RawVoices`
and `Note`s.

### 6.1 The selector: finite Euclidean spread over a consecutive per-span ordinal

`Dist.pick(index)` returns `Dist.spread()[index % 100]` (§4.1). The index for a span's runs of one
figure-field is `stream_index(kind, ordinal)` where `ordinal` is the **consecutive** per-(span, field)
run counter `0,1,2,…`. Because the span base and salt are constant within a span, successive runs
index `spread()` at **consecutive** offsets — so over a span the mined proportions are reproduced
**finite-exact** (each key appears at its weight over any 100 consecutive runs, and tracks the
proportion maximally-evenly on shorter spans). This is the decisive property for this realizer: the
only place figure recipes drive figuration on the reference genre is the **short** pedal-gather span
— exactly where an asymptotic (golden-ratio Weyl) selector starves. (This resolves the review note
that "finite-exact fails under scattered indexing": the indexing is **consecutive per span**, not
scattered, so the claim holds; cross-span variation comes from the span base, not from scattering
within a span.)

### 6.2 Independent phases per field

`stream_index` folds a per-field salt (`_KIND_SALT`) so `currency`, `contour`, `direction`, run
length, and `axis_interval` each start from an **independent** offset into their own `spread()` —
they do not co-vary lock-step to the same token pattern (each drives a distinct distribution). The
span base uses coprime multipliers over `(phrase_index, segment, span_start_bar)` so parallel spans
do not share a phase. A determinism/decorrelation test (§10.5) asserts, over a body span, that the
currency and contour pick-sequences differ and each field visits >1 value.

### 6.3 Per-parameter resolution

- **`notes_per_run [lo, hi]`:** `resolve_run_len = lo + (stream_index(RUNLEN, run) % (hi-lo+1))` —
  a deterministic sweep across the inclusive range.
- **`currency`:** `condition_currency(currency, base_subdivision)` (§6.4), then `pick` per run. For
  `hold/trill/turn/neighbour/suspension` the map is `currency_censored` (predicate-restated but still
  needed for durations), read identically via `note_denoms()`.
- **`contour {arch,up,down}` / `direction {up,down}`:** `pick` once per run -> the register envelope
  / step sign (replaces the emergent nearest-chord-tone peak, the L025 violation being deleted).
  For `broken_chord`, `arch` peak bar index `= floor(span_bars/2)` (pinned, §5.1).
- **`axis_interval {semitone:weight}`:** `pick` once per run -> the off-axis reach in **semitones**
  (never conflated with `GestureCell.intervals`, which are **diatonic** steps).
- **mode:** `Locus.is_minor` is **inert in v1** (no per-mode distributions shipped; §2.3). A future
  per-mode currency selects a conditioned `Dist` where the mine emits one — never a separate file.

### 6.4 `condition_currency` — the one named subdivision transform (`realize_resolve.py`)

The mine is subdivision-relative (`figure_recipe_mining.md` §2a); the pooled currency averages a
bimodal population (`subdivision_pieces {16:31, 8:12, 32:4, 64:1}`) and describes no real prelude.
`base_subdivision` is an explicit **brief/genre knob** (D016), defaulted per genre
(`prelude_fortspinnung -> 16`), read from `brief` — **never a corpus read** (a generated piece has
no histogram). `condition_currency(currency, base_subdivision)` re-centres the mined currency onto
the piece's grain:

```
MINE_BASE_SUBDIVISION = 16                                   # corpus dominant subdivision
denom' = clamp_to_valid( denom * base_subdivision // MINE_BASE_SUBDIVISION )   # via music_math
# colliding denominators merge their weights; then renormalise to EXACTLY 100 by
# LARGEST-REMAINDER (Hamilton) apportionment: floor each scaled weight, distribute the leftover
# (100 - sum floors) units to the largest fractional remainders, ties broken by ASCENDING key.
```

The largest-remainder step is mandatory: a naive integer rescale of `{59,23,18}` sums to 99/101 and
would crash `Dist.__post_init__`'s `sum==100` assert. This is the **one design decision the mine
does not give** and the round-trip cannot validate (it verifies run length + presence, not weight
fidelity). It is therefore an **ear-gated single-site knob** (D016), validated at the seed-1000
audition (E007; OQ-1). The re-mine-per-subdivision-cohort alternative is the documented fallback.

---

## 7. Reuse map — exact call points

The realizer drives the correct, law-checked layers verbatim. No hand-rolled copy of any of them.

### 7.1 HarmonicGrid (harmony source)

`theory.grid_harmony.slot_at(grid, onset) -> HarmonicSlot` per bar (per onset for chord-grained
continuous spans). Chord tones from `slot.chord_pcs / root_pc / raised_natural_pcs` (chromatic pcs).
For a `continuous` span the harmony lives **entirely** in the grid (`FigurationSpec.progression` is
empty by construction) — the realizer reads the grid, never a per-bar progression. No reharmonisation
in the realizer (D004: melodic approach resolved separately from the harmonic formula).

### 7.2 Register skeleton (explicit octave, L025)

`figuration._skeleton.key_pos_midi(key) -> PosMidi`; `voice_base_pos(...) -> int`; `pedal_midi(...)
-> int` for the drone. Roles from `figuration_span_frame._line_roles(spec) -> _LineRoles`
(carrier-swap, L004), bundled into `RealizeRoles`. `lead_role='bass'` (since the parts core's K3, a
`lead_part` on the layout's bass seat; since its K5, a planned texture whose runner does not sit above its
principal, `SpanTexture.runner_above` False, read through `register.span_frame.texture_of`) **inverts** the register
window (runner = low, holder = high) via `_line_roles` — the primitives are unchanged (interval-class
guards hold whichever voice leads, D011). Compass from `Scoring.voice_capability(voice)` /
`VoiceCapability.allows(pitch)` applied before selection (D010 prevent), with
`common.range_guard.assert_in_range(notes, scoring, where)` as the net.

### 7.3 spell_and_emit (the mandatory spelling tail, A007)

`figuration._emit.spell_and_emit(raw, harmonic_grid) -> list[Note]`, ONCE **per span** (both voices
together — coordinated chromatic decisions). The realizer emits `RawNote` tuples with **natural**
MIDI and never spells itself.

- **The chromatic seam (#0008) — corrected.** `spell_and_emit` runs `spell_lines` over **every**
  note unconditionally; the `RawNote` tuple has **no flag slot** (confirmed `_emit.py`), so the
  draft's "mark the note so `spell_lines` does not re-spell it" is a phantom API. For the narrow
  chromatic oscillate subfamily (`neighbour/turn/trill`, reach 1-2 st), follow the **legacy
  chromatic precedent**: keep that run **out of** the `RawVoices` stream and emit its final-MIDI
  Notes directly (a separate per-run emit via `figuration_chromatic._spell_chord_tone`), choosing
  the accidental by context (L026: raised degree -> `#`, lowered -> `b`; the grid's
  `raised_natural_pcs` warrants the raise) with no courtesy accidentals (L027). Mixing explicit-final
  and natural-midi in one stream is unsupported, so the oscillate realizer chooses ONE discipline per
  genre. On `prelude_fortspinnung` this seam is **dark**; `osc_axis` (diatonic, no accidental) runs
  first; the narrow subfamily follows only after the discipline is ear-checked (OQ-4).
- **Whole-piece single spell:** Angle C's coordinated whole-surface spell is **NOT** adopted — a
  deferred whole-piece spell after a per-bar natural-midi veto can surface a spelled cross-seam
  parallel with no legal repair point (a direct D008 trap). v1 spells **per span**. A future
  coordinated spell is §11 roadmap, gated on proving no spelled cross-seam parallels arise.

### 7.4 find_pair_parallels (the D013/L017 parallel authority) — within-span AND at every seam

`checker.piece_checker.find_pair_parallels(a_notes, b_notes, va, vb) -> list[PieceFault]` (interval-
class, sustain-aware at common offsets). Three application points (the draft only had the first):

1. **Within-bar:** `build_companion` routes every candidate holder pitch through it against the
   already-realized `runner` (catches runner-attacks-while-holder-sustains — the realizer's whole
   reason-for-being), keeping the first clean candidate in a **fixed enumeration order** (chord-tone
   offsets x octaves, no nearest tiebreak — L025), else the holder rests.
2. **Within-span seam (prevent):** after a span's `RawVoices` are built, run `find_pair_parallels`
   over the **whole** accumulated runner-vs-holder line (not per-bar candidates) — catches a parallel
   spanning a bar boundary. A residual here is a construction defect, asserted.
3. **Cross-span seam (prevent):** `realize_span` receives the prior span's closing runner/holder
   pitches via `SpanCarry` (keyed by ROLE, so a `_trade` carrier-swap maps correctly) and vetoes each
   span's **opening** notes against them at construction *(as built since S1.5b R0: one VOICE-keyed
   `SeamCarry` -- keyed by voice index because the checker reports `parallel_perfect` between voice indices,
   so a carrier swap compares exactly the lines the checker will; a spun span's second voice is vetoed
   against a spun close, a pedal span's opening only LOGGED against a pedal close -- §3's as-built note)* — the opening seat is chosen clean, not
   repaired (no D008 violation). `render_body` also runs a final whole-body `find_pair_parallels`
   pass across the body/gather/close merges; any residual there falls to the **D012 report-and-
   continue** path (the correct-by-construction claim is scoped to within-span + prevented seams;
   the whole-body pass is the honest backstop, not a claim of zero residual everywhere).

No hand-rolled parallel check anywhere.

### 7.5 Subject generator (mandatory) and the cadence engine

- **Subject:** `subject_generator.spun_cell.generate_subject_cell(brief, rng) -> GestureCell` runs
  in the **planner** (the MANDATORY route — never `choose_head`); the cell rides on
  `FigurationSpec.spun_cell`. `realize_subject` delegates the whole span to `render_spun_span` (§5.6).
  *(Corrected 2026-12-07: `generate_subject_cell` was deleted 2026-08-19, `128812bf7`; the planner now
  draws the cell from the mined vocabulary, `composition_model.device_schedule_cells.draw_cell`, seated by
  `device_schedule_seat.seat_spun_cell`.)*
- **Cadence:** `D.close` never reaches the realizer (`device_isa.realise_device` asserts against a
  `cadence` policy). The close is a `CadenceSpec` from `planner.cadence_planner.plan_cadences`,
  rendered by `cadence.cadence_render_pipeline.render_cadence(spec, metre, templates_path,
  harmonic_grid, scoring) -> list[Note]` (asserts exactly two voices — a >2-voice close layers
  interior voices against the frozen outer pair, §11), merged with the body/gather Notes.

### 7.6 Bass line / trade dialogue (`DeviceRecipe.bass_figure`, `_trade_specs`)

The holder voice is not only a `hold`/`support` frame: a device carrying `bass_figure` (a walking or
figureed bass) has its **holder voice dispatch its own `realize_figure`** in the low band (the same
`_REALIZERS` table, `RealizeRoles` inverted). The `_trade` device emits multiple spans that hand the
running cell between voices (`lead_role='bass'` runs the fast figure low -- since K3 a `lead_part` on
the bass seat); the `SpanCarry` role-keyed
seam veto (§7.4.3) covers the swap *(since S1.5b R0 the voice-keyed `SeamCarry`, §7.4.3's as-built note)*. **Scope:** the interface path is specced now; the full `_trade`
multi-span dialogue is exercised **Phase 3** (no `_trade`/`bass_figure` device is scheduled by the v1
`prelude_fortspinnung` genre, and the per-genre knob keeps such genres on legacy until the path is
built — so nothing "renders wrong" in v1; the genre simply stays legacy). Escalation: §11 Phase 3.

### 7.7 Post-render guard (D010 detect)

`figuration.figuration_checker.figuration_bass_rhythm_faults(notes, spec, bar_length) -> list[str]`
after each span (a falsifiable stall detector shipping with reject fixtures). As built:
`emission.bass_rhythm.bass_rhythm_faults(*, notes, bars, bar_length, holder_voice, pedal_pitch)`, the holder
voice the caller's (S1.0 C6); `emit_span` runs it over the bars whose planned holder walks, and a bar sounding
nothing but the pedal pitch is exempt. It complements the
pre-emit `assert_run_realizes` (§4.8): the contract prevents the class at construction, the guard
detects any that slipped.

---

## 8. Module decomposition (M008 — module <=80 SLOC, function <=30 SLOC; M006 unique names)

The from-scratch package is born compliant (the legacy engine is grandfathered; the new realizer is
not). All names unique across the project (M006). Estimates are budgeted **<=60** for
multi-responsibility modules so none designs against the hard 80 cap. `__init__.py` empty except it
may expose the `_REALIZERS`/`_COMPANIONS` dispatch tables (L018 registry exception).

| Module (`src/realizer/`) | Responsibility | est. SLOC |
|---|---|---|
| `realize_dist.py` | `Dist` frozen (sum-100 assert) + pinned multi-key `spread()` (largest-deficit) + `pick`. | 60 |
| `realize_recipe.py` | `RecipeEvidence` + `MinedFigureRecipe` (+`note_denoms`); all validation in `__post_init__`. | 58 |
| `realize_recipe_load.py` | Parse mined YAML + **merge with `base_recipes.yaml`** (§4.3); canonical sort; defensive. | 60 |
| `realize_residue.py` | Static `V.x` residue -> primitive **TABLE** (data, not if-chain) + `TODO(primitive)`; unknown throws (L021). | 34 |
| `realize_context.py` | `Locus` (+ salts + pinned `stream_index`), `RealizeRoles`, `RealizeCtx`, `RawNote`/`Realizer`. | 60 |
| `realize_resolve.py` | `resolve_run_len`, `resolve_currency`, `condition_currency` (largest-remainder), `resolve_contour/direction/axis`. | 62 |
| `realize_ladder.py` | Slot chord tones as EXPLICIT diatonic positions around `base_pos` (L025), >=2-octave ladder; leap-spacing helper. | 52 |
| `realize_pack.py` | `pack_runs` bar-budget loop (§4.7): run tiling, R016 truncation, trailing-rest residue. | 46 |
| `realize_broken_chord.py` | held-pedal figure: root-inclusive compass ARCH (turn-skipping, osc-clean) + cadence funnel to the low 3rd. | 56 |
| `realize_scale.py` | one-direction stepwise run; chord-tone/step-approach first note. | 46 |
| `realize_osc_axis.py` | diatonic bariolage/broken-third oscillation (natural-midi). | 44 |
| `realize_neighbour.py` | narrow chromatic neighbour/turn/trill (final-MIDI, out-of-stream; Phase 2+). | 48 |
| `realize_hold.py` | 1-2 frame chord tones at denom <= FRAME_DENOM. | 34 |
| `realize_suspend.py` | `suspend` shape doc (prep + resolve down-step, R015); PARKED (not in `_REALIZERS` v1). | 38 |
| `realize_subject.py` | `state_subject` -> whole-span delegate to `render_spun_span`. | 30 |
| `realize_table.py` | A001 dispatch `_REALIZERS` + `realize_figure` (asserts primitive bound). | 30 |
| `realize_companion.py` | `_COMPANIONS` table (support/peer/drone) + fixed-order veto; returns `(notes, last_pos)`. | 60 |
| `realize_emit.py` | RawVoices accumulate + per-span `spell_and_emit` + `assert_in_range` + stall guard (split from driver). | 46 |
| `realize_seam.py` | `SpanCarry` + role-keyed cross-span/bar seam veto (§7.4.2-3). *Deleted at S1.5b R0: `seam_carry.py`'s voice-keyed `SeamCarry` replaced it and `spun_carry.py`.* | 44 |
| `realize_plan.py` | `SpanRecipe` + `ResolvedPlan` + `build_resolved_plan` (+ `figure_bars` Euclid spread of `expands`). | 58 |
| `realize_contract.py` | `assert_run_realizes` — inverse-of-`figure_shapes` post-condition (imports the 4 hoisted consts); reject fixtures. | 62 |
| `realize_span.py` | driver: uniform-subject delegate vs per-bar figuration; orchestrates pack/figure/contract/companion/emit/seam. | 60 |

**Edited (not new modules):**

| File | Change |
|---|---|
| `common/constants.py` | Add the 4 inverse-contract constants (§4.0); `figure_run.py` imports them. |
| `analysis/device/figure_run.py` | Import the 4 constants from `common` (as it already does `STEP_SEMITONES`). |
| `composition_model/device_schedule_model.py` (`render_body`) | Route each span to `realize_span` when `brief.realizer=="vm"` and a `SpanRecipe` exists; thread `SpanCarry`; else legacy `render_figuration`. *(Since S1.0 C1 the loop is `realizer/span_render_loop.py`; since S1.5b R0 it threads the one `SeamCarry`.)* |
| `data/grammars/device_schedule/figure_recipes.yaml` (NEW data file) | The mined recipes committed to the live grammar tree (M007: <200 lines). |
| planner wiring (`build_spans`) | Build `ResolvedPlan` via `build_resolved_plan`; thread it to `render_body`. `recipe_types.FigureRecipe` and `FigurationSpec` **untouched**. |
| `figure_schedule.bar_figures` | Phase-1: emit the **real** per-bar gather figure (honest trace, §9); Phase-2: whole-body honest schedule. |

**Analysis-side additions (live in `analysis/`, may import analysis — A009 respected):**

| File | Responsibility |
|---|---|
| `analysis/proof/roundtrip_vm.py` | **Forked** LAYER-1 ledger calibrated to the real pipeline (§10.3). *(Built at T5a; retired 2026-09-15.)* |
| `analysis/device/prescribe.py` | Prescription emitter: `ResolvedPlan` -> discovery-schema `model_pieces` ground truth (§10.2). *(Built at T5a as this reader plus `realizer/realize_prescribe.py`, scored by `analysis/device/detect_eval.py`; all retired 2026-09-15.)* |
| `analysis/device/ingest.py` | Realized `list[Note]` -> `.note` + DB row -> `DecoratedPiece` for `detect_piece` (§10.1). *(Never built.)* |

---

## 9. VM integration and phased migration

**One big knob (D016):** `brief.realizer in {"legacy", "vm"}`, default `"legacy"`. The VM lands
**dark** and flips per-genre only after that genre's round-trip passes. **A002 migration invariant:**
the knob is per-genre; a genre's surface is produced **entirely by one engine** — no single genre is
realized by both at once. `realize_subject`'s use of `render_spun_span` is shared-primitive reuse
(A007) under the single VM dispatch, not a second engine. Phase 4 is the point A002 is fully restored.

- **Phase 0 — widen the carrier (inert).** Add `figure_recipes.yaml` + `realize_recipe*` + build
  `ResolvedPlan`. Executor still calls `render_figuration`; recipes loaded-but-unused. `FigureRecipe` /
  `FigurationSpec` unchanged. Sanity check (not a byte-identity acceptance gate — E008): legacy
  renders unaffected because recipes are ignored.
- **Phase 1 — VM dark on the pedal-gather only.** Route `broken_chord`/`scale` spans through
  `realize_span`; body stays `spun_dialogue`, close stays cadence. **Trace honesty from Phase 1:**
  `figure_schedule.bar_figures` + `plan_tree` render counts are made honest for the **gather** the moment
  the VM is on (the surface changes there); the body stays `F.subject`*bars (true). **First gate =
  the `prelude_fortspinnung` seed-1000 smoke render:** the §10 round-trip (harmony-agreement pre-gate
  + LAYER-1 forked ledger + LAYER-2 P/R at floors) + Bob clean in isolation + operator ear. **Also
  runs the `condition_currency` ear-check (§6.4 / OQ-1)** and the twice-render byte-equality test
  (§10.5).
- **Phase 2 — oscillate/hold + honest whole-body trace.** Extend to `oscillate` (osc_axis first) +
  the `hold` holder for a bariolage/murmur genre. Make the **whole-body** per-bar figure schedule
  honest (D003), flagged and proven against DETECT before relied upon.
- **Phase 3 — mixed-figure spans, bass/trade, flip default per genre.** Add the per-bar RawVoices
  accumulator for figure-VARYING spans; the `bass_figure`/`_trade` path (§7.6); promote the private
  subject-seating helpers if a mixed body genre needs bar-level subject. Default `brief.realizer="vm"`
  per genre whose round-trip holds. Retire legacy family renderers as their VM equivalent passes
  (arpeggio+pedal = one retirement unit; scalar/bariolage/chromatic/chordal/walk share
  chromatic helpers, retire together; `head_descent` was excised 2026-08-04 with the intro
  ruling's revocation and needs no VM equivalent).
- **Phase 4 — retire the budget engine.** Once no genre routes to them, delete `rhythm_budget.py` and
  the emergent-contour family note-makers. **Families with no primitive** (`chordal`,
  `walking_bass`) are **scoped out of the VM** and keep their legacy renderers past Phase 4 for the
  genres that use them (or gain `state_subject`/`chord`/`walk` primitives if a VM genre needs them) —
  do not retire a renderer the VM does not replace. The reuse tail (`_emit`, `_skeleton`, `span_frame`,
  `find_pair_parallels`, checker, cadence, subject generator, `render_spun_span`,
  `figuration_spun_thread` — deleted 2026-09-15) stays. Fix doc drift (`grammar_yaml_schema.md`, `figure_recipe_mining.md`)
  in the same commits (Documentation law).

No commit / master ff / prune without operator approval (ruling 2026-07-03); work in an external
worktree under `serenda-wt\` (CLAUDE.md).

---

## 10. Acceptance and tests (E003/E004)

> **Round-trip retired 2026-09-15 (operator ruling).** The round-trip designed below was built at
> `vm_implementation.md` T5a without its ingestion step (§10.1) and never ran on a render; the
> LAYER-1 ledger (`roundtrip_vm.py`), the prescription emitter/reader and the LAYER-2 scorer
> (`detect_eval.py`) were deleted. Read §10.1-§10.4 as the design record.

The realized surface is re-ingested through the analysis pipeline and judged against the grammar's
**prescribed** labels. Acceptance is a **fresh re-derivation** (E008 — no golden). There are **two
distinct oracles with different harmonic authorities** — the draft wrongly claimed both go through
`decorate`; they do not.

### 10.1 Ingestion (`analysis/device/ingest.py`)

The realized `list[Note]` is materialised two ways: (a) a raw `.note` CSV (`off,midi,dur,track,bar`)
for LAYER 1; (b) a DB row so `device_probe.decorate(conn, pid, tonic, mode)` +
`decorated_read.parse` produce a `DecoratedPiece` for LAYER 2's `detect_piece`. Both writes are
deterministic. The exact calls are named in `ingest.py`.

### 10.2 Prescription emitter (`analysis/device/prescribe.py`) — LAYER-2 ground truth

`device_grammar.json` gives a schedule + figures-per-device, **not** per-(voice,bar) labels. The
emitter projects the `ResolvedPlan` (`SpanRecipe.figure_bars` + the tiled device blocks + `D.close` +
the active rules) into a discovery-schema `model_pieces` entry with per-(voice,bar) `bars` strings
for each figure/device/rule the realizer was told to emit. This is the LAYER-2 ground truth.
**Exclusions:** `F.subject` (no detector class in `figure_shapes` — confirmed) and any residue name
absent from the detector's label set are **excluded from the figure P/R aggregation**; the body is
scored only on the rule/device layer (`R.roleBraid`, `R.motoPerpetuo`, `D.sequence`). A fixture
asserts a pure-`F.subject` body does not drag micro-recall to 0.

### 10.3 LAYER 1 — forked structural ledger (`analysis/proof/roundtrip_vm.py`)

The stock `analysis/proof/roundtrip.py` reads a raw `.note` with its own soprano-pc harmony
heuristic and is calibrated to the **proof** `grammar_executor`; three of its predicates
**false-fail** on the real device-schedule+cadence surface (confirmed by reading it). The fork:

- **Root motion:** accept a **diatonic** descending fifth (`delta in {6,7}` — the `_FIFTHS_CYCLE`
  contains a diminished fifth of 6 semitones) or check scale-degree root motion; the stock strict
  `==7` is wrong.
- **F.scale location:** the v1 close is a **template stamp** (§5.5/§7.5) that will not emit >=10
  stepwise sixteenths; **relocate** the scale check to a span where the realizer actually emits
  `F.scale` (a scale-gather span), or drop it on the templated close.
- **Voice selection:** select the root/chord voice by **`lead_role`** (`figuration_span_frame.
  _line_roles`), not the stock fixed `track1=bass / track0=soprano` — a carrier-swap span inverts them.
- **Metric consonance:** the stock check is soprano-self-referential (near-tautological); test
  strong-beat pcs against the **bass-rooted chord**, matching `detect_rules.R.metricConsonance`.

All predicates must PASS = "ROUND-TRIP HOLDS" (D.sequence root motion; D.close V->i; raised leading
tone at V; F.arpeggio leaps dominate in gather bars; F.scale where emitted; R.metricConsonance;
R.roleBraid runner>=8 / holder<=2). Each fork ships a fixture the OLD predicate fails and the new one
passes.

### 10.4 Harmony-agreement pre-gate (the primary failure mode) + LAYER 2 P/R

`decorate` **re-infers** harmony from the surface under a single **global** `guess_key` — a lossier
authority than the `plan_harmonic_grid` the realizer built against. If the re-inferred chord
disagrees (first-inversion bar, secondary dominant, modulated region), the realizer's intended chord
tones get flagged non-chord and an arpeggio re-labels `F.scale`/unclaimed **despite** passing
`assert_run_realizes`. So `assert_run_realizes` closes the round-trip **only conditional on harmony
agreement**. This is a **first-class pre-gate**, not a footnote:

- **HARMONY AGREEMENT (precondition):** re-inferred bass-root pc == prescribed root for **>= 90%** of
  bars **AND** strong-beat chordtone-flag agreement **>= 85%**. Figure P/R is only meaningful once this
  holds. To keep it holding on the first gate, the reference smoke render is constrained to a
  **single-key** gather/close (no modulation under test); `guess_key` is global, so LAYER-1's
  cadence/leading-tone checks are restricted to the final-tonic region. Escalation §2.3 (local-vs-
  global-key flattening is a documented limit).

**LAYER 2 — precision AND recall** (`detect_eval.evaluate` vs the prescribed labels, per-category,
per-name + micro, names canonicalised via `figure_mine.BIND`):

| Target | Recall floor | Precision floor |
|---|---|---|
| Structural devices/rules the realizer emits (`D.sequence.down/up`, `D.close`, `D.pedal`, `R.metricConsonance`, `R.roleBraid`, `R.motoPerpetuo`) | **1.00** (a miss is a realizer defect) | **>= 0.85** at bar granularity (FP bars reported, E007) |
| `F.arpeggio` (constructed osc-clean, above the 0.58 corpus ceiling) | **>= 0.85** | **>= 0.80** |
| `F.scale` | **>= 0.80** | **>= 0.80** |
| narrow-oscillation `{F.trill, V.turn, V.neighbour}` | **collapsed to one class** via `figure_mine.BIND` before scoring; **reported, not gated** (confusable at the model's coarse granularity — corpus recall turn~0.43/neighbour~0.48) | reported |
| `D.trade` | reported, **not gated** (ill-posed on single-voice/coarse DETECT) | reported |

Recall-only would let an over-triggering surface pass (a tonic-drone gather re-DETECTing `D.pedal`, a
`_FIFTHS_CYCLE` body re-DETECTing `D.sequence.down` in unprescribed bars); the precision floors + FP
reporting close that.

**The operator's ear is the final quality oracle (E003).** The round-trip is the objective floor; it
does not certify "nice."

### 10.5 Per-unit + whole-surface tests (E004)

Each `realize_*` and kernel unit ships positive+negative technical and musical tests. Representative:

- **`realize_dist` (technical):** POS — `{16:59,8:23,32:18}` over 100 consecutive `pick`s yields
  exactly 59/23/18 (a golden fixture asserts the exact 100-slot `spread()` array). NEG — weights
  summing to 97 are **rejected** at construction. Determinism — same `index` -> same value.
- **`condition_currency` (technical):** POS — an 8th-based piece re-centres `{16:...}` and the
  largest-remainder step lands the rescaled weights on **exactly 100** (NEG fixture: a rescale that
  would sum to 99 pre-fixup). NEG — an unknown `base_subdivision` throws with a fix message (L021).
- **`realize_broken_chord` (technical):** POS — a run re-satisfies `figure_run` predicates and
  `osc_mask(bar_notes)` is all-False. NEG — an all-step "arpeggio" and an arch-turnaround "arpeggio"
  (two-back repeat) are **rejected** by `assert_run_realizes` (would re-DETECT F.scale / F.osc_axis).
- **`realize_scale` (technical):** POS — one-direction, `|delta| <= STEP_SEMITONES`, first note a
  chord tone. NEG — a leaping "scale" and a reversing "scale" are **rejected**.
- **`build_companion` (technical):** POS — the holder is `find_pair_parallels`-clean vs the runner
  and is index-0 of the fixed enumeration among the clean candidates (determinism). NEG — a forced-
  parallel candidate set rests the holder.
- **`stream_index` (determinism/decorrelation):** over a body span the currency and contour
  pick-sequences differ and each field visits >1 value.
- **Whole-surface (A005):** render `prelude_fortspinnung` seed 1000 **twice**; assert the two
  `RawVoices` accumulators are **byte-identical** — the same-seed guarantee, demonstrated (not just
  claimed).
- **Round-trip reject fixtures:** all-step arpeggio re-DETECTs F.scale; grid=C-but-`guess_key`->Am
  surface **fails** the harmony-agreement gate; a bare cadence-template close fails the stock
  F.scale-in-close predicate (and passes the forked ledger); a diatonic-fifths cycle with one
  diminished fifth fails stock `==7` (and passes the forked `{6,7}` check); a drone-bass gather is
  not scored for D.sequence.down; a pure-F.subject body does not drag micro-recall to 0.

**Negative-musical fixtures (E004):** a drone holder (one pitch, denom 8) rejected by
`assert_run_realizes` + `figuration_bass_rhythm_faults`; a directionless walk rejected as not
one-direction; a literal-repeat run at 3+ identical bars caught by the existing `literal_repeat` gate
(the `_FIFTHS_CYCLE` progression scaffold prevents it at source); an Alberti/axis-recurring arpeggio
rejected by the anti-osc two-back check.

**Positive-musical proxies (E003):** no parallel perfects across the span (checker clean); the arch
register envelope present where `contour` resolves `arch`; the close cadence lands; intervals in-idiom
(chord-tone thirds for arpeggio, steps for scale). The final musical verdict is the ear.

Testing discipline: tests are **written as the code is built** but **run only at the audition/commit
gate** (E009 / operator ruling), targeted, never the full suite mid-flight.

---

## 11. WCGW / pre-mortem (E006)

- **P1 — short-run distribution starvation.** A 3-4-note gather run cannot render a 3-way currency
  *within* the run. *Mitigation:* consecutive per-span indexing makes the Euclidean selector
  reproduce proportions **finite-exact across the span's runs**; the gate checks presence, not weight
  equality (§10.4); the ear judges fidelity. *Residual:* a very short genre may re-mine a visibly
  different currency split — documented (D014 -> §2.3).
- **P2 — arch arpeggio re-labels as `F.osc_axis`.** An arch that turns around within a run hits
  `toks[i]==toks[i+2]` (confirmed `osc_mask`). *Mitigation:* `broken_chord` lays **monotonic** runs
  with octave reset; arch is a phrase-level register envelope; `assert_run_realizes` enforces
  `osc_mask` all-False (§5.1). *Residual:* literal per-run arch is not reproduced — an honest
  divergence, ear-judged (§2.3). *(Superseded 2026-08-19: the turn-skipping arch now reproduces the
  arch within the bar, osc-clean -- §2.3, §5.1.)*
- **P3 — `condition_currency` picks the wrong grain / crashes the sum assert.** *Mitigation:* one
  named single-site transform with **largest-remainder** renormalisation to exactly 100 (§6.4); ear-
  gated at the seed-1000 audition (E007); per-subdivision-cohort re-mine is the fallback (OQ-1).
- **P4 — lock-step co-variation.** *Mitigation:* per-field salts give independent phases (§6.2),
  proven by the decorrelation test.
- **P5 — dual source of truth.** *Mitigation:* carry-alongside `ResolvedPlan` keyed by `start_bar`;
  frozen `FigurationSpec`/`FigureRecipe` untouched (§4.4).
- **P6 — the chromatic oscillate seam (#0008).** A 1-2 st neighbour is chromatic; `spell_and_emit`
  has no bypass flag. *Mitigation:* narrow subfamily emits final-MIDI **out of** the stream (legacy
  chromatic precedent); `osc_axis` (diatonic) runs first; narrow subfamily dark on the reference
  genre (§7.3, OQ-4).
- **P7 — parked close params.** `F.suspension` currency + cadence-`oscillate` `axis_interval` drive
  nothing in v1. *Mitigation:* explicitly declared policy/template-driven (§2.3, §5.5); a filed
  finding + roadmap item (D014).
- **P8 — cross-span / bar-seam / trade-swap parallels.** Per-bar veto alone misses them.
  *Mitigation:* whole-span veto + role-keyed `SpanCarry` seam veto at construction (§7.4.2-3);
  whole-body backstop pass reports residual (D012). *(Since S1.5b R0 the voice-keyed `SeamCarry`, which vetoes
  a spun span's second voice and only logs a pedal span's seam -- §3's as-built note.)*
- **P9 — holder register discontinuity.** Dropping the legacy `SecondVoice` `last_position` jumps the
  holder octave. *Mitigation:* `build_companion` returns `(notes, last_pos)`; `realize_span` threads
  it across bars and (via `SpanCarry`) across spans, keeping voice0>voice1 (L004). *(As built, the seam carry
  never seats: the pedal holder's register comes from the planned pedal pitch (`low_seat`), and since S1.5b R0
  the carry is the voice-keyed `SeamCarry`.)*
- **P10 — trace dishonesty from Phase 1.** VM-on-gather changes gather note counts. *Mitigation:*
  gather `bar_figures` + render counts made honest in **Phase 1** (not deferred, §9); whole-body honest
  schedule Phase 2, proven vs DETECT (OQ-2).
- **P11 — harmony re-inference disagreement.** `decorate`'s global `guess_key` chord can disagree
  with the realizer's grid, re-labelling a clean arpeggio. *Mitigation:* the harmony-agreement
  pre-gate (root>=90% / chordtone-flag>=85%) precedes figure P/R; the first gate uses a single-key
  render (§10.4).
- **P12 — figure-mixed spans / bass / trade unbuilt.** *Mitigation:* deferred out of v1; the per-genre
  knob keeps such genres on legacy; the interface path is specced (§7.6). On `prelude_fortspinnung`
  the body is uniformly `F.subject` and the gather uniformly `F.arpeggio`, so `figure_bars` is trivial.
- **P13 — residue (5%, `V.x` tail).** *Mitigation:* `realize_residue` maps each via a static TABLE to
  the nearest primitive + `TODO(primitive)`; unknown throws; silent drop forbidden (schema §4).
- **P14 — companion veto cost.** `build_companion` re-runs `find_pair_parallels` per candidate per bar.
  *Mitigation:* fine for preludes; dense genres memoise later — performance, not correctness.

---

## 12. Law-compliance table

| Law | How the design satisfies it |
|---|---|
| **A001** | `realize_figure`/`build_companion`/`realize_residue` dispatch through data tables (`_REALIZERS`, `_COMPANIONS`, the residue map); `Dist.pick` resolves by table lookup. No if-chain on any name. |
| **A002** | ONE realization engine (`realize_span` + primitives sharing one pack/resolve/veto/emit tail) drives every figure — not a renderer per family. Migration invariant: one genre, one engine (§9). |
| **A003** | Every mined param is consumed from `figure_recipes.yaml`; nothing hardcoded. Fixes the exact live defect (loader drops mined keys). |
| **A005** | The realizer is the executor: no RNG. Every distribution resolves by position; RNG only in the planner. Twice-render byte-equality test (§10.5). |
| **A006/A008/A009** | Pure functional core; IO at the edges; the realizer imports neither the planner nor `analysis/` — the 4 shared constants are hoisted to `common` so both packages point at `common`, not each other (§4.0). |
| **A007** | Reuses `spell_and_emit`, `_skeleton`, `find_pair_parallels`, `render_spun_span`, `spin_bar_figure`, the cadence engine, the subject generator verbatim — no re-roll. |
| **D003** | Gather trace honest from Phase 1; whole-body honest per-bar figure schedule Phase 2 (flagged, proven vs DETECT). |
| **D004** | The figure recipe (contour/currency/run-length/axis) is resolved separately from the `HarmonicSlot`. |
| **D005** | Currency resolves a note value filling the bar budget (`pack_runs`); runs are budget-laid, not chosen from a variant catalogue. |
| **D008** | The surface is emitted as-is: no post-hoc pitch adjustment, no fix loop, no quantise; sub-grain residue is a rest, not a stretch. Correct-by-construction within-span + prevented seams; the whole-body pass is a D012 backstop, not a repair. Whole-piece deferred spell explicitly not adopted. |
| **D010** | `find_pair_parallels` prevents parallels at construction (within-bar, within-span, cross-span); `assert_run_realizes` + `figuration_bass_rhythm_faults` are falsifiable detectors shipping with reject fixtures; strong-beat metric consonance is **prevented at lay time**, not only detected. |
| **D011** | A line is driven by ROLE (runner/holder); parallel guards are interval-class, so they hold whichever voice leads; a `lead_part` on the bass seat (`lead_role='bass'` before the parts core's K3) only flips the register window. |
| **D012** | Residual cross-seam parallels after prevention fall to the whole-body report-and-continue pass, honestly scoped (§7.4). |
| **D013** | The veto is at COMMON offsets via `find_pair_parallels` (catches holder-sustains-while-runner-attacks), at every seam. |
| **D014** | Every parked limitation (§2.3, §5.5, §7.6, §11) carries an escalation reference (a law, a finding, or a roadmap phase). |
| **D016** | Few big knobs: `brief.realizer`, seed, `base_subdivision` (a brief knob, not a corpus read), form/genre + the one `condition_currency` transform — no per-figure weight tunables. |
| **E001/E002** | This document freezes interfaces, data flow, and contracts before code; §4 is the frozen set. |
| **E003/E004/E007** | §10 specs acceptance before code: exact P/R floors + a harmony-agreement pre-gate + musical proxies; four tests per unit; falsifiable checkers ship with reject fixtures. |
| **E008** | Acceptance is fresh re-derivation (round-trip + ear); no byte-identity gate, no golden. |
| **E009** | Tests written as-you-go, run only at the audition/commit gate. |
| **L002** | Band/salt/mixing thresholds are named constants at minimal scope; `STEP_SEMITONES` reuses `PIECE_STEP_MAX_SEMITONES`; the 4 inverse-contract constants are single-sourced in `common` (§4.0). |
| **L003** | Range is a soft planning hint (`RealizeRoles` band) and a hard bound (`VoiceCapability.allows` + `assert_in_range`); no proximity inference. |
| **L005** | Every duration/onset value goes through `music_math` (the `1/denom` grain, the budget accumulation, the `condition_currency` rescale). |
| **L017** | Single parallel-veto authority (`find_pair_parallels`); single step constant; the 4 hoisted constants are single-sourced. |
| **L020** | All calls keyword-only. |
| **L021** | Infeasible config (unknown `base_subdivision`, an unbound primitive, an unknown residue) throws at source with a fix message; the seam veto is prevention, not a fallback. |
| **L022** | Every realizer dataclass is frozen; mutable state only in local function variables. |
| **L025** | Every pitch is computed from an explicit `(degree, octave, key)` position via `pos_midi`; `place_near`/nearest-chord-tone is absent — precisely the emergent contour being deleted; the companion enumeration is a fixed order, not nearest. |
| **L026/L027** | The narrow chromatic oscillate neighbour spells by context (raised -> `#`, lowered -> `b`) via `_spell_chord_tone`, no courtesy accidentals; internal `#`, engraved glyph downstream. |
| **R014** | The companion voice **prevents** parallels through the shared authority and **rests** when no clean chord tone exists (the `figuration_inner_fill` pattern). The graded R014 relaxation hierarchy is owned by the subject generator / episode solver, **out of this engine's scope** — the design does not claim to implement it. |
| **R015** | Passing/neighbour/suspension dissonances are approached and left by step; each run's first note is a chord tone or step-approached (no leapt-into dissonance); suspensions (cadence engine) resolve down by step. |
| **R016** | Runs are truncated at `bar_end`; an onset at/after the boundary is dropped. |
| **M001** | Recipe + resolution context are frozen dataclasses; `RealizeCtx` bundles the travelling params (<=15 fields). |
| **M006/M008** | New modules have unique descriptive names; every module <=80 SLOC (budgeted <=62) and every function <=30 SLOC (§8). |
| **M007** | The new `figure_recipes.yaml` data file stays <200 lines. |
| **V001** | Variation is parameterised by `phrase_index`/`segment`/`span_start_bar` + per-field salts + a consecutive per-span ordinal; no hidden mutable state. |
| **S001** | The realizer produces score notation only; humanisation (the sole sanctioned render-time RNG) sits past the engraving boundary, untouched. |
| **L018** | Package `__init__.py` is empty except it may expose the dispatch tables (registry exception). |

### 12.1 Resolved review notes (where the design takes a specific stance among offered options, or preserves a claim a critique questioned)

- **"finite-exact fails under scattered indexing" (determinism, medium):** adopted option (a) — the
  per-span run **ordinal is consecutive**, so `pick` walks `spread()` at consecutive offsets and the
  finite-exact property is **real**; cross-span variation comes from the span base, not from
  scattering within a span. The claim stands, corrected in mechanism (§6.1), not dropped.
- **"bass_figure/trade renders wrong or asserts" (completeness, high):** partial rebuttal — nothing
  renders wrong in v1 because the per-genre knob keeps any `_trade`/`bass_figure` genre on **legacy**
  until the Phase-3 path is built; `prelude_fortspinnung` schedules neither. The interface path is
  specced now (§7.6); the full dialogue is Phase 3 (D014).
- **"guess_key global vs local keys" (round-trip, medium):** accepted as a documented limit; the
  first gate is constrained to a single-key render and LAYER-1 cadence/leading-tone checks to the
  final-tonic region (§10.4, §2.3) — rather than re-architecting `decorate`.
- **All other findings folded directly:** the 4-constant hoist (A009↔L002), the monotonic-arpeggio
  osc-clean rule, the pinned `spread()`/`stream_index`/`condition_currency` algorithms, the §5.0
  bar-budget loop, the seam vetoes, the holder `last_position`, the R014/D010/D013 table corrections,
  the harmony-agreement pre-gate, precision floors, the prescription emitter + ingestion + forked
  LAYER-1 ledger, `F.subject` exclusion, the phantom "mark-the-note" removal, the module splits, and
  the mode-inert declaration.

---

### Appendix A — confirmed source anchors (read this session)

(corrected 2026-09-15: paths that moved or died in the VM migration are repointed in place; other line
numbers are the design-session reads and may have drifted.)

- `emission/emit.py:57` (was `figuration/_emit.py`) — `spell_and_emit(raw: RawVoices, harmonic_grid) -> list[Note]`;
  `RawVoices = dict[int, list[tuple[Fraction, Fraction, int, int]]]`; spells all voices together,
  **no per-note bypass flag** (unconditional `spell_lines`).
- `analysis/device/figure_run.py:14-18` — `STEP_SEMITONES = PIECE_STEP_MAX_SEMITONES` (imported);
  `LEAP_SEMITONES=3`, `RUN_MIN=3`, `FRAME_DENOM=4`, `FIG_DENOM_MIN=8` declared **locally** (the four
  to hoist, §4.0).
- `analysis/device/figure_shapes.py` — precedence `suspension > hold > osc family > arpeggio > scale`;
  `_arp_ok` requires `a.chordtone and b.chordtone and is_leap`; **no `F.subject` class**.
- `analysis/device/figure_shapes_osc.py:19-27` — `osc_mask` sets true at `i,i+1,i+2` when
  `toks[i].midi == toks[i+2].midi`; `osc_subtype` names `F.osc_axis` when `axis_interval >=
  LEAP_SEMITONES`. (The confirmed reason an arch arpeggio re-labels — §5.1/P2.)
- `analysis/proof/roundtrip.py` — reads a raw `.note` CSV directly (**not** `decorate`); strict
  `(root[b]-root[b+1])%12 == 7` fifth; fixed `track1=bass/track0=soprano`; `F.scale` in the last bar;
  soprano-self-referential `R.metricConsonance`. (The three false-fails the fork fixes — §10.3.)
- `common/constants.py:40` — `PIECE_STEP_MAX_SEMITONES` (the step constant reused by `figure_run`).
- `common/domain_plan_figuration.py:19` (was `common/domain_plan.py:134`, which still re-exports it) —
  `FigurationSpec` (frozen; read-only for the realizer).
- `common/domain_subject.py:10` — `GestureCell(intervals, durations)` frozen;
  `len(durations)==len(intervals)+1`.
- `device_schedule/device_schedule_recipe_types.py:36` — `FigureRecipe(name, realize)` (untouched); `grammar_recipes.
  _figure` drops extra keys (the load-time death).
- `composition_model/device_schedule_model.py:230-235` — the `render_body` -> `render_figuration`
  seam (the reroute point). (corrected 2026-09-15: `render_figuration` was deleted at T10, `ea2e17f3`;
  the route lives in `composition_model/device_schedule_vm_route.py`.)
- `device_schedule/device_schedule_device_isa.py` — `realise_device`, `_spin`/`_pedal`, `next_progression`,
  `_FIFTHS_CYCLE` (asserts against a `cadence` policy; carries a `_trade` path).
- `register/skeleton.py` (was `figuration/_skeleton.py`) — `key_pos_midi` `:173` and its exact mirror `key_midi_pos`
  `:183` (deleted with the companion thread at the parts core's M1), `voice_base_pos` `:223`, `pedal_midi` `:193`,
  `PosMidi` `:69`.
- `realizer/spun_gesture.py` (was `figuration/figuration_spun_gesture.py`) — `render_spun_span` (returns a `SpunEmit`: the
  spelled Notes and the line plan's trace lines; since the parts core's M1 it emits the planned windows and the
  seating, the families and the develop lift run at plan time through `realizer.spun_window` and the line plan's
  fills, `figure_memory.md` S6 -- §5.6).
- `realizer/spun_cell.py` (was `figuration/figuration_spun_cell.py`) — `rotation_anchors` `:144`,
  `spin_bar_figure` `:280` (un-snapped
  `_cell_positions`), the `RawNote` tuple.
- `figure_recipes.yaml` (WTC-prelude workset) — the nine confirmed mined recipes quoted in §5.
- `checker/piece_checker_parallels.py:94` — `find_pair_parallels(a_notes, b_notes, va=0, vb=1)`.