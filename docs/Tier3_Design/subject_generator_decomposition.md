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
