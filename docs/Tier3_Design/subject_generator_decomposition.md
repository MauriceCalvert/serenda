# subject_generator decomposition -- coupling map and a future split

Status: INVESTIGATION (v1.7 architectural-hygiene cycle, Wave 2). Authored
2026-06-24. Deliverable of the "investigate, do NOT implement" half of the
Wave-2 subject_generator brief. The SAFE half of that brief (per-module
`__all__` public surfaces; purity assessment) shipped separately; this note
records what a navigable split must respect and is NOT itself a refactor.

## 1. Verdict

The package is **not bloated by file size** -- its largest modules
(`solver.py` 965, `generate.py` 903, `subject_writer.py` 833) are big but
coherent. The churn tax the operator measured comes from **two tight
semantic couplings that force lockstep edits across module boundaries**:

- **solver <-> countersubject** -- the "generic" CP-SAT pitch solver carries
  countersubject-specific semantics inline, so a CS feature change edits both
  files.
- **kopfmotiv <-> objective** -- the search that *produces* candidates and the
  module that *defines and scores* them share one data shape and one scoring
  contract, so a new scoring viewpoint edits both.

A blind file-split would not touch either coupling and would therefore not
reduce the churn; it would only move code. The right move is to make the two
contracts explicit and one-directional, which this note specifies for a
future wave. **No split is performed now**: every clean extraction candidate
either crosses one of these two seams or crosses the external-importer
boundary (see section 5), and the brief mandates deferral in both cases.

## 2. The solver <-> countersubject coupling

### What flows between them

`countersubject.generate_countersubject` is the solver's principal caller. It
builds a `SolverContext` and an `ObjectiveWeights`, calls
`solve_pitch_sequence(ctx)`, and gets back `(degrees, pitch_levels)`. On the
face of it that is a clean port: CS depends on solver, solver depends on
nothing in CS (no import the other way). The coupling is not in the import
graph -- it is in the **contract objects and the solver body**:

- **`ObjectiveWeights` carries CS-only terms.** `suspension_chain_bonus`,
  `suspension_individual_bonus`, and `strong_beat_dissonance_penalty`
  (solver.py:102-116) exist solely for the countersubject solve. Each is
  documented "CS only" / "byte-identical to v8 when 0". The subject path
  passes them as 0; only CS sets them non-zero (`_load_cs_weights`).
- **`FixedVoice.consonance_only`** and the strong-beat consonance gate
  (`consonant_cs_degrees`, Step 2) encode the CS-against-fixed-voices
  relationship.
- **A whole solver block fires only for CS.** The suspension-reification block
  (solver.py:208-280, `susp_active`) is gated on `len(fixed_voices) == 1 and
  (suspension_*_bonus > 0)` -- a condition only the CS path satisfies. It reads
  the fixed voice's degree at the prep/suspension/resolution onsets and reifies
  a held-and-resolved-down dissonance. This is countersubject counterpoint
  theory living inside the "generic" solver.

So the solver is generic in its *signature* but CS-aware in its *body* and its
*weights object*. That is the high co-change: a change to how a countersubject
treats suspensions or strong-beat dissonance touches `solver.py` (the
reification / the gate) **and** `countersubject.py` (the weight wiring) **and**
`ObjectiveWeights` (the field). Three edit sites, one feature.

### Why it co-changes (the root, not the symptom)

The solver was generalised from a single-purpose subject solver by *adding
optional terms* rather than by *factoring the CS concern out*. Each new CS
requirement was threaded as another defaulted-to-inert `ObjectiveWeights`
field plus another guarded block in the model build. The pattern is sound for
byte-identity (inert default = no behaviour change) but it accretes CS
knowledge into the solver with every iteration.

### Proposed decomposition (future wave)

Make the solver a **pure constraint/objective engine** that knows nothing of
countersubjects, and lift the CS-specific model contributions into a
countersubject-owned strategy the solver consumes through one seam:

1. **A `ModelContribution` protocol.** `solve_pitch_sequence` takes, in
   `SolverContext`, an ordered list of contributors, each a pure callable
   `(model, vars, ctx) -> None` that may add constraints and an objective term.
   The base subject contributors (span, contour, junction, strong-beat
   consonance) live in `solver`. The **suspension reification and the
   strong-beat-dissonance penalty move to `countersubject` as contributors** it
   supplies. The solver stops importing CS theory; CS stops needing the solver
   edited to add a term.
2. **Split `ObjectiveWeights`.** Keep the subject-melodic weights on the
   solver's own weights object; move `suspension_*` and
   `strong_beat_dissonance_penalty` onto a CS-owned weights object that the CS
   contributors close over. The solver's object loses its CS fields.
3. **Keep `FixedVoice` in the solver** -- it is genuinely shared (the subject
   solve uses it too), but document `consonance_only` as the contributor hook
   it is.

This respects the coupling by **inverting it**: today the solver depends on CS
semantics implicitly (inline blocks); afterwards CS depends on a solver-owned
contributor seam explicitly, and the solver is CS-agnostic. The byte-identity
guard is the proof obligation: the refactor must keep the contributor list for
the subject path empty-of-CS and for the CS path equal to today's inline
blocks, so the emitted `.note` is unchanged.

## 3. The kopfmotiv <-> objective coupling

### What flows between them

- `objective` **defines** `KopfmotivCandidate` (the data shape) and constructs
  it in exactly one place: `score_kopfmotiv` (objective.py:494).
- `kopfmotiv` **consumes** `KopfmotivCandidate`, calls `score_kopfmotiv` per
  candidate and `rank_candidates` to order them, and threads the scored
  candidates through the continuation into the pair.
- Both modules **import the same four-symbol cluster from `subject_checker`**
  (`build_voice_events`, `compute_interval_sequence`, `detect_parallel_faults`,
  `find_common_offsets`) plus the two register constants -- they share the
  vertical-relationship vocabulary.

### Why it co-changes

The candidate is a **scored record**: every field but
`degrees`/`durations`/`pitch_levels` is a score component
(`n_clean_stretto_offsets`, `n_clean_inversion_keys`, `n_transposable_levels`,
`fragmentation_score`, `melodic_score`, `score`). Adding or reweighting a
transform-utility viewpoint changes (a) the `KopfmotivCandidate` field set
[objective], (b) `score_kopfmotiv`'s construction of it [objective], (c)
`rank_candidates`'s tie-break key tuple [objective], and (d) `kopfmotiv`'s
search, which filters and pools on those same fields [kopfmotiv]. The scoring
viewpoint is the unit of change and it is spread across the produce/score
boundary.

### Proposed decomposition (future wave)

The clean line is **search vs. evaluation**, and it is almost already there:

1. **`KopfmotivCandidate` is a value type, not a scorer's private record.**
   Promote it (and `PairQualityScore`) into a small shared types module that
   both `kopfmotiv` and `objective` import -- neither owns it, so neither's
   churn drags the other through a *shape* change.
2. **Make scoring a viewpoint registry.** Replace the hard-coded component list
   in `score_kopfmotiv` and the parallel tie-break tuples in `rank_candidates`
   with a single ordered list of named scoring viewpoints (`stretto`,
   `inversion`, `fragmentation`, `sequence`, `melodic`), each a pure
   `(degrees, durations, brief, ...) -> float`. The per-genre weight maps
   (`FUGUE_KM_WEIGHTS` / `INVENTION_KM_WEIGHTS`) already enumerate exactly these
   names -- they become the registry's weighting. Adding a viewpoint is then one
   registry entry, not four edit sites, and `rank_candidates` derives its
   tie-break order from the same registry instead of restating it.
3. **Hoist the shared `subject_checker` cluster.** Both modules importing the
   same four symbols is the A007 smell behind their lockstep edits on
   vertical-relationship changes; a thin facade (or simply documenting the
   cluster as `subject_checker`'s stable public group, now declared in its
   `__all__`) localises that.

This respects the coupling because the **data shape** and the **scoring
contract** become the two explicit seams, and each has exactly one owner: the
value type is shared infrastructure, the viewpoint registry is `objective`'s,
the search is `kopfmotiv`'s. The byte-identity guard proves the registry
reproduces today's weighted total and tie-break order bit-for-bit.

## 4. Purity assessment (no change made)

Per the cycle's "pure core / I/O at edges" ruling, I audited the package for
module-level mutable state and compute-layer argument mutation:

- **No module-level mutable compute state exists.** The only module-level
  caches -- `_CS_WEIGHTS_CACHE` (countersubject), `_gestures_cache` (gestures),
  `_km_templates_cache` (rhythm_enum) -- are **lazy memoizations of read-only
  YAML data**, the sanctioned I/O-at-edge load-once pattern, not mutable state
  threaded through the compute layer. `SG_PENALTY_TIERS` is an empty constant
  (never mutated). `_TUNABLES`, `_VALID_PAIRS_BY_INTERVAL`, `_CONSONANCE_TABLE`,
  `_ROOT_PITCH_CLASS`, `_WEAK_COST_TUPLES`, `_EXPECTED_TIER_IDS` are read-only
  lookup tables built once at import.
- **No compute-layer argument mutation found.** The only in-place `.sort()`
  (relaxation.py:170) is on a function-local list. The package already follows
  L014 (clone-before-modify) and L022 (frozen dataclasses).

Verdict: the package **already satisfies the purity ruling**; there is no
module-level mutable state to remove and no argument mutation to fix. No purity
change was made because manufacturing one would be no-op churn. The caches are
left as-is (sanctioned).

## 5. Leaked private surface (flagged, not fixable in this wave)

`subject_writer.py` exposes five leading-underscore names -- `_Event`,
`_add_voice`, `_bar_length`, `_midi_name`, `_to_ticks` -- that are imported
across the package boundary by `exordium/exordium_writer.py`. They are *named*
private but *de-facto* public. The honest fix is to rename them to a public
spelling (or extract the pure MIDI/tick helpers into a shared module) **and
edit the importer in the same commit**. Because `exordium_writer.py` is outside
this wave's file ownership, that rename is deferred. Consequently these five
names are **excluded from `subject_writer.__all__`** (they are not intended
surface) but remain importable by name (no star-imports exist, so nothing
breaks). A future wave that owns both files should clean this in lockstep.

This is also why no safe internal extraction was performed this wave: the
cleanest candidate -- lifting `subject_writer`'s pure tick/MIDI helpers out of
its file-writing functions -- would move exactly these externally-imported
names and so requires editing `exordium_writer.py`. Per the brief ("if it would
entangle two coupled modules, DON'T"), it is deferred here.

## 6. What the goal requires that this proposal does not yet address

Per CLAUDE.md "Designing":

- **The contributor/registry seams are unproven against the byte-identity
  guard.** Sections 2 and 3 assert the refactor "reproduces today's output
  bit-for-bit", but the inert-default discipline that makes that true today is
  exactly what the refactor dismantles (it moves the inert blocks out of the
  solver). The future wave must re-establish byte-identity *after* the seam
  exists, not assume it -- likely by golden-testing that the contributor list
  and the viewpoint registry produce identical model constraints / scores
  before any field moves.
- **`SolverContext` is a 28-field god-object** (M004 threshold is 15). The
  contributor split in section 2 reduces what the solver *reads* but does not
  by itself decompose the context into named sub-objects (subject-melodic /
  CS-suspension / register-bounds groups). That decomposition is a prerequisite
  for the contributor protocol to have clean inputs and is not specified here.
- **`generate.py` orchestration is untouched by this analysis.** It is the
  third large file and the top-level driver of both couplings; whether it needs
  its own split (vs. merely benefiting from the two seams above) is not assessed
  and needs its own pass.
- **The shared `subject_checker` cluster (section 3.3) has no measured churn
  evidence here.** It is an A007 smell by inspection; before promoting a facade,
  confirm it actually co-changes rather than being a stable shared import.

## 7. Propositions addressing section 6

Each subsection closes one section-6 gap with a concrete, byte-identity-gated
plan. Grounded in a structural pass over `solver.py` / `generate.py` /
`objective.py` (2026-06-24); the new facts are cited inline.

> **Build status (2026-06-24).** The §7.1 proof foundation is BUILT and the
> §7.5 model-snapshot unknown is RESOLVED — see the inline updates below. The
> §7.2 dead-field quick win is DONE (`ascending_bias`/`oblique_motion_bonus`
> removed, byte-identical). A new constraint emerged: the model-snapshot proved
> the countersubject **suspension reification** and **strong-beat-dissonance**
> blocks are unreachable through `compose()` (#0092) — Bob ruled them a
> regression to RESTORE, not dead code. So the contributor refactor (§2) must
> KEEP those blocks as live countersubject contributors; their restoration is a
> separate, output-changing, operator-auditioned build, not part of the
> byte-identical decomposition.

### 7.1 Prove the seams; do not assume them (addresses §6 bullet 1)

The hazard is real: the inert-default discipline that guarantees byte-identity
today (a CS term defaulted to 0 = no behaviour change) is exactly what the
contributor refactor dismantles, and CP-SAT is **order-sensitive** — two model
builds that add the *same* constraint set in a *different order* can break a
solver tie and change the emitted `.note`. So the `.note` guard alone is
necessary but not sufficient locality: it cannot tell a transparent move from a
lucky one on five inputs.

Two-part proposition:

1. **A model/score characterization snapshot, landed BEFORE any seam.** For the
   solver: a test that captures, for a fixed input set, the **ordered** list of
   constraints and objective `(var, coeff)` terms the model build emits (the
   CpModel, not its solution). For the scorer: a snapshot of each candidate's
   five normalised components + weighted total + tie-break key. These pin the
   *intermediate* the refactor must reproduce, localising a regression to the
   model/score layer instead of only the final bytes. This is the falsifiable
   fixture the validator rule demands for the refactor itself.
2. **Strangler-fig in two phases, guard + snapshot after each.**
   - *Phase A — wrap in place.* Introduce the `ModelContribution` protocol (and
     the scoring registry) but register the **existing inline blocks verbatim,
     in the same module, in the same emission order**. Nothing moves package;
     the model build merely iterates contributors that are the current blocks
     lifted unchanged. Prove `.note` byte-identical AND the model snapshot
     unchanged. This proves the *seam mechanism* is transparent before any code
     relocates.
   - *Phase B — relocate.* Move the CS contributors to `countersubject.py` and
     the viewpoint functions to the registry, preserving order and content.
     Because Phase A already proved the iteration transparent, Phase B is a pure
     file-move of already-seamed callables. Guard + snapshot again.

### 7.2 Decompose `SolverContext` first — it is the prerequisite (addresses §6 bullet 2)

`SolverContext` is 28 fields (`solver.py:123-152`); the contributor protocol
needs clean typed inputs, so this lands first. The structural pass shows 22/28
group cleanly:

- **Dead-field quick win (do first, byte-identical by construction):**
  `SolverContext.ascending_bias` is declared and **never read** in the solver;
  `ObjectiveWeights.oblique_motion_bonus` is declared and **gated nowhere**.
  Delete both — 28→27, 15→14 — guard-proven (unread ⇒ no behaviour change).
- **Named frozen sub-objects:** `MelodicSpec` (the ~15 subject-melodic core:
  mode, metre, harmonic_slots, durations, zone_onset, strong/weak_indices,
  kopfmotiv_intervals, zone_tag, closing_degrees, contour, prefix/preceding,
  the leap/recurrence caps), `RegisterBounds` (the 5 span/descent/pl-bounds),
  `CounterpointSpec` (fixed_voices, suspension_types, variable_intervals,
  stretto_offsets), with `objective_weights` + `time_limit_ms` at top level.
- **Reclassify the seam fields the facts exposed.** `strong_indices`, `metre`,
  `durations` are fundamentally melodic-rhythmic context that the CS terms also
  read — they belong in `MelodicSpec`, and CS contributors read it
  one-directionally (CS depends on core, never the reverse — the same inversion
  §2 prescribes). `inversion_distances` is *not* CS-only: `consonant_cs_degrees`
  reads it on every strong beat even with zero fixed voices (`solver.py:301`),
  so it is part of the strong-beat-consonance **core** contributor, not
  `CounterpointSpec`. Sequence the `ObjectiveWeights` split (§2 point 2) with
  this so a CS contributor closes over `CounterpointSpec` + CS weights and a
  core contributor over `MelodicSpec` + core weights.

### 7.3 `generate.py` needs its own split, independent of the seams (addresses §6 bullet 3)

Verdict from the pass: **yes, on its own.** `_generate_single_seed`
(`generate.py:123-535`, ≈413 lines) is a god-function interleaving five
pipeline phases (harmonic skeleton → km-rhythm → gesture seeds → kopfmotiv
search → weights setup) with a multi-stage per-candidate accept/reject loop
(answer → #0056 dud filter → CS1 → cell catalogue → pair-quality gate → CS2 →
codetta → genre/episode gates). The rest of the file (`_attempt_pair`, the
statement-walk authority) is already clean and small.

Proposition — the same god-function decomposition the renderer just had, with
pure-core accumulators:

1. Extract the per-candidate loop body (`:221-532`) into
   `_try_candidate(cand, seed_ctx) -> GeneratedSubjectPair | None` (the
   accept/reject cascade; `None` = reject, the natural early-return shape).
2. Extract the per-seed setup (`:139-220`) into `_prepare_seed(...) ->
   _SeedContext` (a frozen bundle of the skeleton/rhythm/search/weights).
3. `_generate_single_seed` becomes: `prepare → for cand in search: r =
   _try_candidate(cand, ctx); if r: return r`.

This is parallel to the two contract seams, NOT downstream of them — lowest
coupling risk, so it can go first or independently. Guard-gated.

### 7.4 Drop the `subject_checker` facade — it is premature (addresses §6 bullet 4)

**Retracted.** Churn data settles it: `subject_checker.py` has been touched in
**5 commits ever** (created 2026-03-25), and **zero** are a behavioural change
to the four shared symbols — the co-changes with `kopfmotiv`/`objective` are all
repo-wide mechanical sweeps (the SG reorg, the episode-integration bulk, the
`__all__` sweep, dead-code removal). For contrast `kopfmotiv.py` has 18 commits
and `objective.py` 14, each churning far more on its own. `subject_checker` is a
**stable shared import**, not a coupling smell; the four symbols are already
declared in its `__all__` (the safe wave did that), and that documentation is
the correct, sufficient amount of formalisation. Building a facade would be
abstraction with no recurring multi-file edit to absorb — premature by the
project's own "search/measure before writing" discipline. This design point is
withdrawn from the future wave.

### 7.5 What these propositions still do not address

Per CLAUDE.md "Designing", applied recursively:

- **~~The model-snapshot's own reproducibility is unproven.~~ RESOLVED
  (2026-06-24).** Built as `tests/cs_solver_model_snapshot_test.py`: ortools
  9.15 emits the CpModel deterministically run-to-run (`str(CpModel.Proto())`
  built twice is byte-identical), and the representation embeds no
  addresses/run-varying ids (variables are deterministic strings `d_0`,
  `susp_rep_3`, `sbd_…` referenced by integer creation-index; constraints/terms
  in emission order) — so it is committable as a golden and a constraint
  re-order fails it even when the `.note` is unchanged (falsifiability
  self-test included). The input-coverage gap is also closed: the byte-identity
  guard is broadened to **12** inputs (5 + 7 countersubject-exercising). One new
  finding (#0092): the suspension-reification and strong-beat-dissonance blocks
  are unreachable through `compose()` — the model-snapshot's crafted
  single-fixed-voice contexts are the ONLY thing that exercises them, which is
  exactly the order-fragile surface the refactor most needs proven.
- **The registry's type model for the two scorer asymmetries is unspecified.**
  The facts show (a) the weight-map key `sequence` and the candidate field
  `n_transposable_levels` are the same axis under different names, and (b)
  `melodic` is weighted but **excluded** from both tie-break tuples
  (`objective.py:401-423`) — the tie-break is the four integer-count axes,
  genre-permuted, not all five components. A registry must model "a viewpoint
  that weights but does not tie-break" and "a viewpoint whose weight-name ≠ its
  field-name" as first-class; §3 names these but does not design the type.
- **The `_try_candidate` accept/reject cascade may have tighter inter-stage
  coupling than `render_episode` did.** CS2 consumes CS1's output, the
  pair-quality gate consumes the answer, etc.; whether the stage state bundles
  into one frozen `_SeedContext` cleanly or carries genuine ordering
  dependencies that resist a per-stage split is unverified. The renderer
  precedent suggests it is doable, but the SG cascade is not the same shape.
- **No success metric for the couplings is defined.** The whole premise is
  fewer lockstep edits; that is a *prediction*. The proposition should commit to
  a falsifiable target — after the seams, a CS-suspension change touches only
  `countersubject.py` + the CS weights object, never `solver.py`; a new scoring
  viewpoint is one registry entry, not four sites — and treat the coupling as
  unclosed until a real feature change exercises it. Until then the churn
  reduction is asserted, not measured.
- **Sequencing across the three decompositions is only partially ordered.**
  §7.2 (context split) must precede the `ObjectiveWeights` split which must
  precede the contributor protocol (§7.1); §7.3 (`generate.py`) is independent.
  But the contributor protocol's effect on CP-SAT emission order is the live
  hazard, and the safe interleaving of "split the weights object" with "move the
  CS block to a contributor" — without a transient state that changes order — is
  not worked out here.
