# Spec: subject_generator (CP-SAT pipeline)

> **SUPERSEDED (Stage F, 2026-09-03): a historical record of the CP-SAT subject pipeline, whose
> code is deleted.** The pipeline's modules were removed from `src/subject_generator/` in the
> retirement phases (the engine at `128812bf7`, 2026-08-19; the remaining infrastructure at Stage F,
> `bfe5431fb`, 2026-09-03). That package now holds the subject checkers (`subject_checker_*`), the
> DCP library pipeline (`subject_dcp_*`), the corpus import (`subject_import_*`), `subject_contour`,
> `subject_faults` and `subject_tune_metadata` (see `src/subject_generator/_readme.md`). The live
> authority for subject generation is `docs/Tier3_Design/counterpoint_solver_legal_set.md` (the
> counterpoint solver = the subject-legal set), with the committed DCP library documented under
> `data/counterpoint/subjects/_readme.md`. Every module, data file and test named below describes the
> deleted pipeline, unless marked as current.

**Responsibility:** Generate a baroque subject, countersubjects, and answer
from a `ResolvedBrief` using OR-Tools CP-SAT constraint programming.
Every pitch sequence (subject, CS1, CS2, ..., CS_N) is produced by a
constraint solver, not by random sampling.

> **Layout note (re-synced 2026-07-18).** This began as a rewrite of the old
> layered generator; the tables that used to list `sg_*.py` new/deleted/moved
> files are gone — that migration is history. As of 2026-07-18 the generator lived in the
> package **`src/subject_generator/`** (no `sg_` prefix) with the rhythm, metre,
> harmony and constants primitives hoisted to a shared **`src/theory/`** layer.
> Each area below is a HOME module that fans out into `<area>_*.py` satellites
> kept under the M008 ≤80-SLOC ceiling (e.g. `solver.py` re-exports
> `solver_spine.py`, `solver_degree_constraints.py`, `solver_seam*.py`,
> `solver_objective_*.py`, `solver_pitch_level.py`, `solver_contour_span.py`,
> `solver_tables.py`). This spec is a DESIGN contract keyed to the home modules
> and the public function surface — not a file inventory of the satellites. The
> `sg_` prefix survives only on the shared constants module
> (`theory/sg_constants.py`) and on the **test** files
> (`tests/sg_*_test.py`), whose names the "Tests" section still uses.

**Module map (historical, 2026-07-18; every `subject_generator/` module below is deleted, and of the
shared `theory/` rows `rhythm_km_templates.py` is deleted too):**

| Area (this spec's section) | Home module | Responsibility |
|------|------|----------------|
| Pipeline | `subject_generator/generate.py` | Orchestration facade (`generate`); seed/candidate cascade in `generate_seed_*.py`, `generate_candidate_*.py`, `generate_statement_gate.py` |
| Kopfmotiv search | `subject_generator/kopfmotiv.py` | Exhaustive/CP-SAT Kopfmotiv search + `kopfmotiv_*.py` (filters, evaluate, viewpoints, search pool/select, archetype, sequence) |
| Continuation | `subject_generator/continuation.py` | Phase 3 fort/kad enumeration + diversity select (`continuation_*.py`) |
| Solver | `subject_generator/solver.py` | Generic CP-SAT pitch-sequence model (`solver_*.py`) |
| Objective | `subject_generator/objective.py` | Kopfmotiv scoring/ranking + pair quality + transform counts (`objective_*.py`) |
| Stretto | `subject_generator/subject_stretto.py` | Authoritative beat-strength-aware stretto-delay selection (andante port) |
| Transforms | `subject_generator/transform.py` | Transform catalogue + CS-kopfmotiv derivation (`transform_*.py`) |
| Cells | `subject_generator/cells.py` | Cell catalogue: extraction, chains, pitch adjustment, CS assembly (`cells_*.py`, `cell_tables_*.py`) |
| Countersubject | `subject_generator/countersubject.py` | Phase 4+ CS generation (`countersubject_*.py`, `cs_contributions_*.py`) |
| Answer | `subject_generator/answer_generator.py` | Tonal/real/octave answer (`generate_answer`); type detected in `generate_candidate_cascade._detect_answer_type` |
| Codetta | `subject_generator/codetta.py` | Codetta generation (`generate_codetta`) |
| Zones | `subject_generator/zones.py` | Zone boundaries (`compute_zone_boundaries`), `chord_at_onset` |
| Harmonic skeleton | `subject_generator/layer1_harmony.py` | Phase 0 harmonic slots (`build_harmonic_skeleton`) |
| Rhythm / metre (shared) | `theory/rhythm_enumerate.py`, `theory/rhythm_km_templates.py`, `theory/metre.py` | Zone rhythm enumeration + beat classification, KM rhythm templates, `bar_length`/strong-beat onsets |
| Harmony (shared) | `theory/harmony.py` | Consonance tables, `semitones`, `combined_safe_intervals` |
| Constants (shared) | `theory/sg_constants.py` | CHORD_TONES, spans, limits, semitone tables (musical tunables load from `data/rules/sg_tunables.yaml`) |

**External dependency:** `ortools` (pip install ortools). CPU-only.

---

## Constants

> Since 2026-06-11 the musical calibration values among these
> (objective weights, kopfmotiv selection/character thresholds, span
> limits, suspension weights, complementarity minimum) load from
> `data/rules/sg_tunables.yaml` (A001: rules are data). The names and
> consumers below are unchanged; `theory/sg_constants.py` reads the YAML at
> import. Structural invariants (chord tables, valid durations,
> solver time limits, enumeration caps) remain Python literals.

```python
# --- Existing (from theory/sg_constants.py) ---
# CHORD_TONES, MAJOR_SEMITONES, MINOR_SEMITONES, VALID_DURATIONS,
# KOPFMOTIV_SPAN_FUGUE, KOPFMOTIV_SPAN_INV, TONIC_MAX_RECURRENCE
#
# VALID_DURATIONS: {1/2, 3/8, 1/4, 1/8, 1/16}
#   3/8 (dotted quarter) added 2026-03-19. Dotted sixteenth (3/16)
#   rejected — forces notes onto 32nd-note grid positions, not
#   idiomatic for invention/fugue subjects.

# --- New (in theory/sg_constants.py) ---
# (KOPFMOTIV_TOP_K, SEED_COUNT and KOPFMOTIV_EXHAUST_LIMIT were removed by the
# knob diet 2026-07-21: TOP_K and EXHAUST_LIMIT were dead; SEED_COUNT was a
# degenerate 1-iteration loop, now inlined. Selection carries the rhythm-deduped
# pool backfilled to KOPFMOTIV_MIN_POOL, not a top-K cut.)
SOLVER_TIME_LIMIT_MS:   int = 2000     # per (kopfmotiv, rhythm) pair
KOPFMOTIV_MIN_POOL:     int = 20       # rhythm-pool backfill floor

# Objective weights (subject continuation, Phase 3)
FIGURE_WEIGHT:          int = 100      # bonus per figure placement
OSCILLATION_PENALTY:    int = 50       # penalty per A-B-A triple
ASCENDING_BONUS:        int = 10       # bonus per ascending move meeting bias

# Objective weights (countersubject, Phase 4+)
CONTRARY_MOTION_BONUS:  int = 30       # bonus per strong-beat contrary move

# CS rhythm pre-filtering
CS_RHYTHM_CANDIDATES_MAX: int = 50     # max rhythms passed to solver per CS voice

# Fortspinnung ordering caps
MAX_FORT_ORDERINGS: int = 3            # per multiset, subject fortspinnung
MAX_CS_FORT_ORDERINGS: int = 5         # per multiset, CS fortspinnung

# Solver span constraint
SOLVER_MAX_SPAN_DIATONIC: int = 7      # max cumulative diatonic span per zone (= octave)

# Pair quality thresholds (from pair_rules.md)
# COMPLEMENTARITY_MIN (0.3) was a dead tunable (no consumer) removed by the knob
# diet 2026-07-21; PR-026 is enforced structurally by the CS rhythm pre-filter,
# not a hard 0.3 gate. The live CELL-complementarity gate is a different
# constant, COMPLEMENTARITY_MIN_FRACTION (0.7, cells_types.py).
COMPLEMENTARITY_PREFERRED: float = 0.5 # PR-028: target for independent voices
STEP_PREFERENCE_MIN: float = 0.6       # PR-005: min fraction of stepwise motion
FRAGMENT_YIELD_MIN: int = 10           # PR-055: min validated two-voice fragments
SEQUENCEABLE_LEVELS_MIN: int = 3       # PR-047: min diatonic transposition levels
SEQUENCEABLE_LEVELS_PREFERRED: int = 4 # PR-048: preferred transposition levels
PITCH_ADJUSTMENT_MAX_FRACTION: float = 1/3  # PR-038: max fraction of notes nudged

# Suspension weights live in data/rules/cs_weights.yaml
# (suspension_individual_bonus=40, suspension_chain_bonus=60), threaded
# into CounterpointWeights — not sg_constants.

# Transformation safety ranking (index = rank, 0 = safest)
TRANSFORM_SAFETY_ORDER: list[str] = [
    "inverted_augmentation",
    "inverted_redistribution",
    "inverted_same_rhythm",
    "retrograde_augmentation",
    "augmentation_only",
    # "transposition_same_rhythm" is FORBIDDEN (PR-025)
]

# Maximum single-note duration in a subject (prevents degenerate partitions)
SUBJECT_MAX_DURATION: Fraction = Fraction(1, 2)
```

All weights are configurable constants, not embedded in solver code (A001).

---

## Entry point: `generate`

```python
def generate(
    brief: ResolvedBrief,
) -> GeneratedSubjectPair:
```

Orchestrates the full pipeline. Deterministic given `brief.seed`.

1. Phase 0: `build_harmonic_skeleton` (existing, unchanged).
2. Phase 1: `enumerate_km_rhythm_patterns` — Kopfmotiv rhythm patterns
   only, from curated templates keyed by `rhythmic_archetype`. Patterns
   have variable note counts and variable total durations; Fortspinnung
   and Kadenz rhythms are NOT enumerated here (their durations depend on
   the winning Kopfmotiv's duration).
3. Phase 2: `search_kopfmotiv` -- returns top-K candidates, each
   carrying `stretto_offset = sum(durations)`.
4. Phase 3: `search_continuations` — for each Kopfmotiv candidate,
   compute `remainder = total_dur - km_dur`, enumerate valid
   (fort_dur, kad_dur) splits of the remainder, enumerate
   `enumerate_rhythm_patterns` per split, and solve the continuation
   pitch model per (fort_rhythm, kad_rhythm) pair. Candidates are
   yielded lazily in score-ranked order; zone boundaries are computed
   per subject from the note counts via `compute_zone_boundaries`.
5. Phase 4: `generate_countersubject` for CS1, with subject degrees fixed.
6. Phase 5: `generate_countersubject` for CS2 (if voice_count >= 3), with
   subject + CS1 degrees fixed.
7. Phase N+3: repeat for CS3, CS4, etc.
8. `generate_candidate_cascade._detect_answer_type` on the winning subject;
   `generate_answer` builds the tonal/real/octave answer (existing).
9. `subject_stretto.select_stretto_offset` on the full subject + answer picks
   the pair's stretto delay (or `None` — stated plainly).
10. `generate_codetta` if needed (existing).
11. Assemble and return `GeneratedSubjectPair`.

Uses a single `random.Random` instance seeded from `brief.seed` for any
tie-breaking where the solver returns multiple optimal solutions.

Failure mode: raw generation draws a single derived seed off `brief.seed`; if it
yields no subject that passes every gate the pipeline asserts (`"No subject
survived (seed=...)"`). (The retry breadth lives at the pair level — `generate`
walks a derived-seed sequence of up to `MAX_PAIR_ATTEMPTS`; the former per-raw
`SEED_COUNT` multi-seed loop was a degenerate single iteration and was inlined by
the knob diet 2026-07-21.) There is no iterative relaxation — the solver proves a
single (kopfmotiv, rhythm) model infeasible and the search moves on.

---

## Rhythm enumeration (`theory/rhythm_enumerate.py`, `theory/rhythm_km_templates.py`)

> Hoisted to the shared `theory/` layer (was `sg_rhythm_enum.py`).
> `enumerate_km_rhythm_patterns` lives in `theory/rhythm_km_templates.py`;
> `enumerate_rhythm_patterns`, `classify_beats` and
> `score_rhythmic_complementarity` in `theory/rhythm_enumerate.py`.
> `bar_length` / strong-beat onsets are in `theory/metre.py`.

### `enumerate_km_rhythm_patterns`

```python
def enumerate_km_rhythm_patterns(
    total_dur: Fraction,
    length_bars: int,
    bl: Fraction,
    rhythmic_archetype: str = "running",
    min_duration: Fraction = Fraction(1, 16),
) -> list[list[Fraction]]:
```

Returns Kopfmotiv rhythm patterns from curated templates only.
Templates were loaded from `data/rhetoric/km_rhythm_templates.yaml`
(retired with its selector, #0419, 2026-09-16; `data/rhetoric/_readme.md`),
keyed by `rhythmic_archetype`. Enumeration is not used for the
Kopfmotiv: it produces anonymous patterns that drown out distinctive
ones in scoring.

A template is accepted when:
- its note count is in `[KM_MIN_NOTES, length_bars + KM_MAX_NOTES_OFFSET]`;
- its total duration is in `[bl/3, (total_dur - bl/3) / 2]` (zone
  duration constraints `dur(fort) >= dur(km) >= dur(kad)` with every
  zone at least one third of a bar);
- no duration is below `min_duration`.

Accepted patterns have variable note counts and variable total
durations. Asserts at least one template is accepted.

### `enumerate_rhythm_patterns`

```python
def enumerate_rhythm_patterns(
    zone_duration: Fraction,
    metre: tuple[int, int],
    zone_onset: Fraction,
    zone: str,
    bl: Fraction,
    notes_per_bar: tuple[int, int] | None = None,
    min_duration: Fraction = Fraction(1, 32),
    max_orderings: int | None = None,
    note_count_range: tuple[int, int] | None = None,
    filter_duration_runs: bool = True,
) -> list[list[Fraction]]:
```

Returns all valid duration sequences for a single zone via duration
partitioning. Used for Fortspinnung and Kadenz (the Kopfmotiv uses
curated templates, above). The `zone` parameter selects zone-specific
ordering rules.

**Algorithm:** Derive per-zone note counts from `notes_per_bar` and the
ratio of `zone_duration` to `bl`, unless `note_count_range` overrides
them directly. For each note count in the range, enumerate all
multisets of valid durations (from `VALID_DURATIONS`, capped at
`SUBJECT_MAX_DURATION`) that sum exactly to `zone_duration`. Apply
zone-specific orderings to each multiset. Deduplicate by pattern tuple.

**Zone `"kadenz"`:** For each multiset, emit one ordering: sorted
ascending (durations increase toward the end — cadential broadening).

**Zone `"fortspinnung"` (default):** For each multiset, emit up to
`max_orderings` orderings (default 3 for subject, 5 for CS) via direct
construction: place the longest note at evenly-spaced positions across
the multiset, fill the rest sorted ascending. This avoids the factorial
blowup of full permutation enumeration. When `max_orderings` is None,
all distinct permutations are generated using a next-permutation
algorithm (O(n) per permutation, no `seen` set needed).

**Constraints on all patterns:**

- Every duration in VALID_DURATIONS (L006).
- Sum equals zone_duration exactly.
- Grid alignment: each note starts on its own duration grid. Simple
  durations (1/n) use the duration itself as grid; dotted durations
  (3/n) use the undotted value (2/3 of duration) as grid.
- Bar-boundary check: no note may cross a bar boundary. A note starting
  at bar_pos within the bar with duration d is rejected if bar_pos + d
  exceeds the bar length. In practice this only affects dotted durations
  (simple durations on their own grid can never cross a barline).

### `classify_beats`

```python
def classify_beats(
    durations: list[Fraction],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> tuple[list[int], list[int]]:
```

Given a duration pattern and its starting onset within the piece, return
`(strong_indices, weak_indices)` -- the indices into `durations` that
fall on strong vs weak metrical positions. Used by the pitch solver to
know where to apply chord-membership and consonance constraints.

### `score_rhythmic_complementarity`

```python
def score_rhythmic_complementarity(
    fixed_durations: list[list[Fraction]],
    cs_durations: list[Fraction],
    zone_onset: Fraction,
) -> float:
```

Scores how well a candidate CS rhythm interleaves with the fixed voices.
Used by `_solve_best_cs_safe` to pre-filter CS rhythm candidates before
invoking the solver.

**Parameters:**
- `fixed_durations`: duration lists for all fixed voices (subject, CS1, ...).
- `cs_durations`: candidate CS rhythm pattern.
- `zone_onset`: onset of the CS zone (same as the fixed voices).

**Logic:**
1. Compute onset sets for each fixed voice (cumulative sums from `zone_onset`).
2. Union all fixed-voice onsets into `fixed_onsets`.
3. Compute CS onsets (cumulative sums from `zone_onset`).
4. Exclude the first CS onset (always equals `zone_onset` — both voices
   start together, so this onset carries no complementarity information).
5. Score = fraction of remaining CS onsets not in `fixed_onsets`.
6. If the CS has only one onset (the shared start), return 0.0.

Returns a float in [0.0, 1.0]. Higher means more rhythmic independence
between the CS and fixed voices (Principle 2).

---

## Kopfmotiv search (`subject_generator/kopfmotiv.py`)

> Search in `kopfmotiv.py`; the admission gates split into `kopfmotiv_filters.py`
> (degree/pitch-level gates) and `kopfmotiv_evaluate.py` (rhythm-dependent gates
> + scoring); ranking viewpoints in `kopfmotiv_viewpoints.py`.

### `search_kopfmotiv`

```python
def search_kopfmotiv(
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rhythm_patterns: list[list[Fraction]],
    rng: random.Random,
) -> list[KopfmotivCandidate]:
```

Returns the top-K Kopfmotiv candidates, ranked by transform utility.

**When N <= 5 notes (7^N <= 16807):** exhaustive enumeration.

1. Generate all 7^N degree sequences via `itertools.product(range(1,8), repeat=N)`.
2. For each sequence, apply the LEGALITY gates that every candidate must pass
   (hard reject):
   - d[0] == opening_degree (`kopfmotiv_filters`)
   - Max-leap ceiling: no realised interval exceeds
     `interval_vocabulary.max_leap_semitones` (`kopfmotiv_filters`)
   - Interest group, enumerated candidates only (`kopfmotiv_filters`): no
     consecutive repeated degree, tonic count <= `KM_TONIC_MAX_COUNT`, at least
     one characteristic realised leap. A curated head-gesture skips these (its
     affect allow-list decides admission).
   - (e) Strong-beat chord membership, per rhythm pattern (`kopfmotiv_evaluate`)
   - (f) Inversion consonance at all distances (section 11) (`kopfmotiv_evaluate`)
   Span, direction change and closing-chord-tone are NO LONGER hard gates —
   they are SCORED preferences (`_score_melodic_quality`). Stretto compatibility
   is likewise NOT gated here: the former gate (g) checked the head against its
   own copy at the head-length offset, where they never overlap, so it was a
   no-op and was removed. Head strettability survives only as the scored
   `stretto` viewpoint (below); FULL-subject strettability is decided at
   assembly (see `subject_stretto.py`).
3. Score surviving candidates (see the Objective section).
4. Sort descending by score. Return top K.

**When N > 5 notes:** build a CP-SAT model with the same constraints
and objective. Solve with enumeration mode (enumerate up to K solutions).

### `KopfmotivCandidate`

```python
@dataclasses.dataclass(frozen=True)
class KopfmotivCandidate:
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    pitch_levels: tuple[int, ...]
    stretto_offset: Fraction        # NOMINAL head length = sum(durations); the
                                    # pair's ACTUAL delay is chosen later by
                                    # subject_stretto.select_stretto_offset
    score: float
    n_clean_stretto_offsets: int    # scored `stretto` viewpoint (head-level, soft)
    n_clean_inversion_keys: int
    n_transposable_levels: int
    fragmentation_score: int
    melodic_score: float
    gesture: str | None = None      # head gesture this candidate came from
                                    # (None for brute enumeration); rides through
                                    # to the pair for the trace/subjects tab
```

---

## subject_stretto.py

The AUTHORITATIVE stretto criterion, ported from andante/motifs
(`stretto_constraints` + `stretto_analyser`; study dossier archived
2026-07-18). It replaces the binary parallels-only test the kopfmotiv gate used
to carry, and is BEAT-STRENGTH-AWARE in **semitone** space (mod-7 cannot tell a
struck tritone from a plain fourth). The vertical is realised to MIDI via the
checker's reference registers; interval class is register-invariant.

Constants (andante's `shared/constants.py`):

```python
INVERTIBLE_CONSONANCE_ST = frozenset({0, 3, 4, 8, 9})   # strong beat: uni/8ve,
                                                        # m3, M3, m6, M6 (NO P4/P5)
WEAK_CONSONANCE_ST       = frozenset({0, 3, 4, 5, 7, 8, 9})  # weak: incl. P4/P5
_TRITONE_ST              = 6            # fatal on a weak beat
_SEMITONE_ST             = frozenset({1, 11})  # m2 / M7 — costed on a weak beat
_SEMITONE_COST           = 4
STRETTO_MIN_QUALITY      = Fraction(3, 5)   # 0.6 quality floor
_MIN_OVERLAP_CHECKS      = 3
```

Strong beats: beat 1 always, plus beat 3 in 4/4 and the second dotted-crotchet
group in 6/8 (`_STRONG_BEATS`, in whole-note units, keyed by metre).

### `evaluate_stretto_offset`

Evaluate one delay (leader vs a follower entering at `offset`). Per check-point
verdict (`_check_verdict`, flat guard clauses — A001): a STRONG-beat interval not
in `INVERTIBLE_CONSONANCE_ST` rejects the offset; a WEAK-beat tritone rejects; a
weak semitone/7th costs `_SEMITONE_COST`; other weak consonances count toward
quality. The offset is VIABLE only when `quality = consonant/total >=
STRETTO_MIN_QUALITY`, the follower's first onset lands on a leader onset (later
onsets may not straddle one — `_follower_onsets_aligned`), the overlap has
>= `_MIN_OVERLAP_CHECKS` check-points, and `detect_parallel_faults` finds no
parallel perfect.

### `viable_stretto_offsets` / `select_stretto_offset`

`viable_stretto_offsets` slides the follower across every note-onset delay in the
FIRST HALF of the subject (`sum(durations)/2` — a real stretto is a tight
overlap) and keeps the delays viable against BOTH the delayed subject AND its
tonal answer. `select_stretto_offset` returns the TIGHTEST such delay (andante's
live tie-break), or **`None`** when the subject strettos viably at no delay — the
entry planner then states the subject plainly rather than force a dissonant
overlap. This is the value the pipeline puts on `GeneratedSubjectPair.stretto_offset`
(NOT the kopfmotiv's head-length `km_stretto_offset`, which can clang in the
tail).

---

## Solver (`subject_generator/solver.py`)

### `SolverContext`

`SolverContext` is a CONTAINER of three named frozen sub-objects plus two
top-level infrastructure fields (v1.7 Wave-3 M004 decomposition). The solver
reads `ctx.melodic.<field>`, `ctx.register.<field>`, `ctx.counterpoint.<field>`.

```python
@dataclasses.dataclass(frozen=True)
class MelodicSpec:
    """Subject-melodic core, read on every solve (subject AND CS)."""
    mode: str                              # "major" or "minor"
    metre: tuple[int, int]
    harmonic_slots: list[str]              # one chord per harmonic-rhythm slot
    inversion_distances: list[int]         # [7] or [9, 11]; Jv = -d. NOT CS-only:
                                           # consonant_cs_degrees seeds the tonic
                                           # chord from it with zero fixed voices.
    durations: list[Fraction]              # rhythm pattern for this voice
    zone_onset: Fraction                   # onset of first note in the piece
    strong_indices: list[int]              # indices of strong-beat notes
    weak_indices: list[int]                # indices of weak-beat notes
    kopfmotiv_intervals: tuple[int, ...] | None  # figure-placement objective
    zone_tag: str                          # "fortspinnung", "kadenz", "cs", ...
    closing_degrees: frozenset[int] | None # required final degree (Kadenz only)
    tonic_max_recurrence: int
    max_leap_diatonic: int                 # from interval_vocabulary
    contour: str                           # "arch", "ascending", "descending", "mixed"
    prefix_degrees: list[int] | None = None       # fixed kopfmotiv prefix
    preceding_degree: int | None = None           # junction constraint


@dataclasses.dataclass(frozen=True)
class RegisterBounds:
    """Register/tessitura constraints; all optional (absent = not emitted)."""
    max_span_diatonic: int | None = None          # cumulative pitch span limit
    max_descent_diatonic: int | None = None
    initial_pitch_level: int = 0
    global_pl_bounds: tuple[int, int] | None = None
    tessitura_pl_bounds: tuple[int, int] | None = None


@dataclasses.dataclass(frozen=True)
class CounterpointSpec:
    """Genuinely CS-only fields, read only when fixed_voices is non-empty."""
    fixed_voices: list[FixedVoice]                # all prior voices (empty for subject)
    suspension_types: frozenset[str]              # e.g. {"7-6", "2-3"} (PR-032)
    variable_intervals: frozenset[int]            # dissonant-treatment intervals (PR-022)
    stretto_offsets: list[Fraction] | None        # CS-vs-incoming check (PR-043)


@dataclasses.dataclass(frozen=True)
class SolverContext:
    """Container grouping the solver's inputs into named sub-objects."""
    melodic: MelodicSpec
    register: RegisterBounds
    counterpoint: CounterpointSpec
    objective_weights: ObjectiveWeights    # core melodic weight bundle (every solve)
    counterpoint_weights: CounterpointWeights  # CS-only weight bundle (gated)
    time_limit_ms: int                     # solver time limit (deterministic ms)
```

### `FixedVoice`

```python
@dataclasses.dataclass(frozen=True)
class FixedVoice:
    """A previously solved voice, provided as constants to the solver."""
    degrees: list[int]
    durations: list[Fraction]
    onsets: list[Fraction]
    distance: int                          # inversion distance from this voice
```

### `ObjectiveWeights`

The core melodic objective weights, read on EVERY solve (subject and CS
alike). The counterpoint-only weights live on `CounterpointWeights` (below);
they are read only behind a `fixed_voices`/suspension gate, so they have no
home here. `line_span_*` STAYS core: block H is voice-agnostic (no
`fixed_voices` gate).

```python
@dataclasses.dataclass(frozen=True)
class ObjectiveWeights:
    figure_weight: int
    ascending_bonus: int
    span_bonus: int = 0                  # reward d_max - d_min
    leap_bonus: int = 0                  # reward non-stepwise intervals
    span_excess_penalty: int = 0         # penalise tessitura past the soft limit
    span_soft_limit: int = 10            # soft span ceiling (diatonic)
    stepwise_bonus: int = 0              # reward |degree step| == 1
    line_span_excess_penalty: int = 0    # #0027 Move 4: relaxable line-span cost
    line_span_soft_target: int = 13      # soft line-span target (diatonic)
    continuity_weight: int = 40          # #0088: reward shared melodic direction
```

### `CounterpointWeights`

The counterpoint-only objective weights, read only behind a `fixed_voices`
(contrary motion, strong-beat dissonance) or suspension (the two suspension
bonuses) gate. The subject path passes a default `CounterpointWeights()`
(all 0); each CS contributor hits its `if weight > 0` gate and emits nothing.

```python
@dataclasses.dataclass(frozen=True)
class CounterpointWeights:
    contrary_motion_bonus: int = 0          # reward per strong-beat contrary move (CS)
    strong_beat_dissonance_penalty: int = 0 # #0036: price an unprepared strong-beat
                                            # dissonance during a CS sustain (CS)
    suspension_individual_bonus: int = 0    # #0037: bonus per sanctioned suspension (CS)
    suspension_chain_bonus: int = 0         # bonus per linked suspension cycle (CS)
```

### `solve_pitch_sequence`

```python
def solve_pitch_sequence(
    ctx: SolverContext,
) -> tuple[list[int], list[int]] | None:
```

Builds and solves a CP-SAT model. Returns `(degrees, pitch_levels)` -- the
solved degree sequence and the parallel cumulative pitch-level track -- or
None if INFEASIBLE.

**Model construction:**

1. **Variables.** One `model.NewIntVar(1, 7, f"d_{i}")` per note position.

2. **Hard constraints.** For each strong-beat index `k`:
   - Chord membership: `model.AddAllowedAssignments([d[k]], allowed_degrees)`
     where `allowed_degrees` is CHORD_TONES[active_chord] for the
     harmonic slot covering this onset.
   - Inversion consonance: the set of allowed degrees is further filtered
     to those consonant at all inversion distances (section 11).
     The filtering is done before encoding -- the allowed set is the
     intersection of chord tones and consonant degrees. If the
     intersection is empty for any strong beat, return None immediately
     (the model is provably infeasible without invoking the solver).

   For each weak-beat index `k`:
   - Step resolution: `|d[k] - d[k-1]| <= 2` and `|d[k] - d[k+1]| <= 2`.
     Degree-space wrapping (7<->1) is handled by encoding all valid
     (d[k], d[k-1]) pairs as an AllowedAssignments table. The table
     has 7x7 = 49 entries, pre-filtered to pairs within step distance.
   - If mode is minor and zone is not Kadenz: d[k] != 6 and d[k] != 7
     only when raised forms would be selected -- but since domain is
     {1..7} and these are natural degrees, no additional constraint is
     needed unless the domain is extended for the Kadenz.

   Tonic recurrence: define `is_tonic[k] = (d[k] == 1)` as BoolVar for
   each non-cadential index. `model.Add(sum(is_tonic) <= tonic_max_recurrence)`.

   Closing degree (Kadenz): `model.AddAllowedAssignments([d[last]], closing_set)`.

   Max leap: for each consecutive pair, `|d[k+1] - d[k]| <= max_leap_diatonic`.
   Encoded as AllowedAssignments on (d[k], d[k+1]).

   Contour: depends on `ctx.melodic.contour`:
   - "arch": d[0] <= d[mid], d[mid] >= d[last].
   - "descending": strict non-ascending step pairs via AllowedAssignments.
   - "ascending": d[last] >= d[0].
   - "mixed": no contour constraint.

   Cumulative span (when `ctx.register.max_span_diatonic` is set):
   - Auxiliary variables `pl[k]` track cumulative diatonic pitch offset
     from position 0. `pl[0] = 0`; `pl[k+1] = pl[k] + degree_distance(d[k], d[k+1])`.
   - Encoded via AllowedAssignments on `(d[k], d[k+1], pl[k], pl[k+1])`
     with a precomputed transition table.
   - `max(pl) - min(pl) <= max_span_diatonic` via AddMinEquality/AddMaxEquality.
   - Prevents cumulative ascending thirds (e.g. 1-3-5-7-2-4) from blowing
     out the tessitura across a zone. Default 7 = one octave.

3. **Pairwise constraints (CS phases only).** For each FixedVoice in
   `ctx.counterpoint.fixed_voices`, at each strong-beat index `k`:
   - Compute the fixed voice's degree sounding at the onset of d[k].
   - The interval (fixed_degree - d[k]) % 7 must be in the safe set
     for that voice's Jv value. Variable intervals (ctx.counterpoint.variable_intervals)
     are excluded from the safe set at strong beats unless the note is a
     properly prepared suspension (PR-022). Encoded as AllowedAssignments
     on d[k].
   - No parallel perfect intervals: for consecutive common-offset
     positions (k, k+1), the pair (interval[k], interval[k+1]) must
     not be (0,0), (4,4), or (7,7) mod 7. Encoded as ForbiddenAssignments
     on (d[k], d[k+1]) given the fixed voice's degrees.
   - Realised-pitch coupling (#0028, #0032): the degree-class rule above
     is attack-sampled (the CS's own strong beats) and degree-collapsed
     (`%7`), so it misses a CS attack during a SUSTAINED fixed-voice note
     and the realised octave -- exactly where a bold gesture head's CS
     parallels the subject and the statement walk then drops the pair.
     This is NOT closed inside the solve. Encoding it as a hard
     ForbiddenAssignments veto (the reverted Step 8c) over-constrained the
     CS model to infeasibility for some gesture subjects that have plenty
     of realised-clean CS (#0032). It is enforced at SELECTION time
     instead: `_solve_best_cs_safe` solves freely, then for a GESTURE-led
     solve (every FixedVoice carries an explicit `pitch_levels` contour)
     DECLINES any CS whose realised statement walk has a D013 parallel or
     unprepared dissonance -- via `_cs_realised_clean`, the same
     `check_piece` authority and realisation
     (`harmony.realise_statement_voices`) the pair gate
     (`generate._pair_statement_faults`) uses -- and picks best-by-score
     among the clean survivors, dropping the gesture (with the L021
     warning) only if none is clean. It early-exits on the CLEAN count and
     drops the rhythm-candidate cap for this path (a wide head's clean CS
     can sit past the complementarity-preferred rhythms). Plain enumerated
     heads carry no `pitch_levels`, skip the filter, and stay
     byte-identical. A selection filter can never make a clean-feasible CS
     disappear; a hard veto can.

   **Suspension reification** (`_SuspensionReification`, idx 1, CS only;
   #0037 / #0092). Active when `len(ctx.counterpoint.fixed_voices) >= 1` AND a
   `ctx.counterpoint_weights.suspension_*_bonus > 0` (the subject path passes
   all-zero `CounterpointWeights`, so the block is inert there). The reference
   voice -- the one the held note LEANS against -- is the SUBJECT,
   `fixed_voices[0]` (always the subject in every live CS solve: subject+answer
   for CS1, subject+cs1 for CS2). The block was formerly gated on
   `len(fixed_voices) == 1`, which made it dead through `compose()` once the CS
   solve grew its second fixed voice (#0092); it is now generalised to the
   two-fixed-voice shape.

   For each sanctioned suspension index `k` (a strong-beat index with
   `1 <= k <= n-2` and `k-1` past the fixed prefix) a reified-repeat BoolVar
   `susp_rep_{k}` is created, and `r := susp_rep_{k}` means `d[k] == d[k-1]`
   (the held repeat; `r` negated means `d[k] != d[k-1]`). `r` is written to
   `st.rep_bool[k]` and read by the strong-beat consonance gate (idx 2, which
   licenses the held dissonance via `susp_cons_{k}` OR `rep_bool[k]`), the
   degree<->pl coupling (idx 8, which admits the held equal-pitch transition at
   `k`), the repeat bans (idx 14, which exempt the sanctioned held repeat), and
   the suspension-reward objective (idx 24). When `r` is true:
   - Preparation: `d[k]` (= the held `d[k-1]`) must be CONSONANT with the
     SUBJECT sounding at the prep onset `onsets[k-1]`.
   - Dissonance: `d[k]` must be DISSONANT with the subject sounding at the
     suspension onset `onsets[k]` (the subject has moved underneath the held
     note, turning it dissonant).
   - Resolution: `d[k+1]` must be consonant with the subject sounding at
     `onsets[k+1]`; the reward block (idx 24) additionally forces
     `pl[k+1] == pl[k] - 1` (down by step). Against every OTHER fixed voice
     (the answer, or cs1) the RESOLUTION `d[k+1]` must also be consonant -- but
     consonance against the other voice is NOT demanded at the suspension onset
     itself: where the other voice doubles the subject's degree (subject and
     answer in unison/octaves at an entry, including the cadence tonic) the held
     dissonance is the SAME suspension against both voices, licensed because it
     resolves down by step to a consonance against every voice. Demanding
     consonance against the doubled voice at the suspension onset would empty
     the cadence.
   - All constraints fire via `OnlyEnforceIf(susp_rep_{k})`; when `r` is false
     standard consonance applies (the index is not a suspension).

   The realiser (`harmony.tie_suspensions`) merges the held equal-pitch
   `(k-1, k)` pair into the one sustained note R015 accepts, so a rewarded
   suspension survives the CS realised-clean gate rather than being declined as
   an unprepared re-articulation. `ctx.counterpoint.suspension_types` is no
   longer the gate (it is retained for the legacy interval-type metadata); the
   suspension fires off the bonuses, not the type set.

   **Stretto compatibility check** (when ctx.counterpoint.stretto_offsets is not None):
   For each stretto offset in ctx.counterpoint.stretto_offsets:
   - Compute which CS notes overlap with the incoming subject entry at
     that offset.
   - At each overlap point, the interval between CS and incoming subject
     must not produce parallel fifths or octaves (PR-043).
   - Encoded as ForbiddenAssignments on the relevant (CS_degree, subject_degree)
     pairs at consecutive overlap positions.

4. **Objective terms.**

   Figure placement (subject continuation only, when kopfmotiv_intervals
   is not None):
   - For each candidate position p where a cell of length K fits:
     - For each transposition level L in {-6..+6}:
       - BoolVar `placed_p_L`.
       - For each i in 0..K-2:
         `model.Add(d[p+i+1] - d[p+i] == kopfmotiv_intervals[i] + L_delta).OnlyEnforceIf(placed_p_L)`
         where L_delta accounts for the transposition.
       - Objective: `+= placed_p_L * figure_weight`.
   - Inversion variant: interval signs negated.

   Oscillation (k+2 repetition) is a HARD constraint, not an objective
   term (#0005): `model.Add(d[k] != d[k+2])` for every triple. D010 —
   generators prevent; there is no priced oscillation penalty.

   Ascending bias:
   - For each consecutive pair: BoolVar `asc_k = (d[k+1] > d[k])`.
     Objective: `+= asc_k * ascending_bonus`.

   Contrary motion (CS only, when `ctx.counterpoint_weights.contrary_motion_bonus`
   > 0):
   - For each strong-beat pair where the fixed voice moves:
     BoolVar `contrary_k` = CS moves in opposite direction.
     Objective: `+= contrary_k * contrary_motion_bonus`.

   Strong-beat dissonance price (CS only, #0036 / #0092, when
   `ctx.counterpoint_weights.strong_beat_dissonance_penalty` > 0; lifted off 0
   in `data/rules/cs_weights.yaml` by #0092):
   - Price (do not constrain) an unprepared strong-beat dissonance at a
     fixed-voice attack landing DURING a CS sustain -- the case the
     attack-only consonance gate cannot see. Objective subtracts the price.
   - The note that resolves DOWN by step into its successor is EXEMPT (it is a
     suspension, not an unprepared clash). With the reification now live
     (#0092) the licensed dissonance is the prepared, step-down-resolving
     suspension; this price discourages the bare unprepared downbeat clash.

   Suspension bonuses (CS only, when a
   `ctx.counterpoint_weights.suspension_*_bonus > 0`; #0037 / #0092):
   - Individual: each sanctioned suspension index `k` (a held `rep_bool[k]`)
     carries `+= rep_bool[k] * suspension_individual_bonus`.
   - Chain: for each consecutive pair of reified suspensions `(k1, k2)`,
     BoolVar `chain = rep_bool[k1] AND rep_bool[k2]`. Objective:
     `+= chain * suspension_chain_bonus`.
   - Note: the bonuses bias each INDIVIDUAL solve toward a suspension for its
     own rhythm; the cross-rhythm SELECTION (`countersubject._solve_best_cs_safe`)
     additionally rewards a candidate carrying a true (step-down-resolving)
     suspension by `SUSPENSION_SELECTION_BONUS` per suspension, so a leaning CS
     wins over a species-one one even though a held repeat costs a variety point
     (#0092). The selection still yields to the harsh-contact penalty -- a
     suspension is never preferred over avoiding a genuine clang.

5. **Solve.** `solver.parameters.max_deterministic_time = time_limit_ms / 1000`
   (#0020: CP-SAT DETERMINISTIC time, not wall-clock, so the same brief + seed
   returns the same incumbent on any machine). `solver.parameters.num_workers
   = 1` (single thread for determinism). If status is OPTIMAL or FEASIBLE:
   return `(degrees, pitch_levels)`. Otherwise return None.

---

## Objective (`subject_generator/objective.py`)

> Facade over `objective_kopfmotiv_score.py` (`score_kopfmotiv`),
> `objective_ranking.py` (`rank_candidates`), `objective_transform_counts.py`
> (the clean-offset/inversion/sequence counters), `objective_pair_quality.py`
> and `objective_pair_consonance.py` (`score_pair_quality`).

### `score_kopfmotiv`

```python
def score_kopfmotiv(
    degrees: tuple[int, ...],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
) -> KopfmotivCandidate:
```

Computes the full transform-utility score for a Kopfmotiv candidate.

Calls:
- `count_clean_stretto_offsets`: iterate all beat offsets from 1 beat
  to the candidate's total duration (sum of its pattern durations);
  for each, check parallel perfect intervals between subject and
  itself, and subject and tonal answer.
- `count_clean_inversion_keys`: iterate CANONICAL_KEYS; for each, run
  subject_checker.detect_parallel_faults on the inversion.
- `count_transposable_levels`: for each diatonic level (2nd through 5th),
  check whether the transposed cell produces consonant intervals against
  the original at the strong beats.
- `compute_fragmentation_score`: find internal split points where both
  halves have a chord tone on a strong beat.

Returns a `KopfmotivCandidate` with all component scores and the weighted
total.

### `rank_candidates`

```python
def rank_candidates(
    candidates: list[KopfmotivCandidate],
    genre_type: str,
) -> list[KopfmotivCandidate]:
```

Sorts candidates by the per-genre priority table (section 18).
Fugue genres: stretto viability first. Invention genres: sequenceability
first.

### `score_pair_quality`

```python
def score_pair_quality(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    cell_catalogue: CellCatalogue,
) -> PairQualityScore:
```

Multi-viewpoint quality assessment (pair_design.md §4). Returns a composite
score with component breakdowns:

1. **Solo melodic quality** (each voice): step preference ratio, leap
   recovery count, climax uniqueness, range check, repeated-note count,
   forbidden interval check, rhythmic variety (PR-001 through PR-009).
2. **Voice-pair consonance**: strong-beat consonance check, parallel
   fifths/octaves count, hidden fifths/octaves count, cross-relation
   count, voice crossing count, minimum separation check (PR-010 through
   PR-019).
3. **Global pair quality**: invertibility check at all required Jv values,
   stretto compatibility at all required offsets (CS vs incoming subject),
   sequenceability score (distinct strong-beat interval count, 0-5),
   fragment yield from cell catalogue (PR-043 through PR-058).

### `PairQualityScore`

```python
@dataclasses.dataclass(frozen=True)
class PairQualityScore:
    solo_melody_subject: float
    solo_melody_cs: float
    pair_consonance: float
    invertibility_clean: bool
    stretto_clean_offsets: int
    sequenceable_levels: int
    fragment_yield: int
    total: float
    hard_violations: int      # count of PR hard-rule violations; must be 0 to pass
```

---

## Transforms (`subject_generator/transform.py`)

> Facade re-exporting `transform_catalogue.py` (`apply_transform`,
> `apply_compound_transform`), `transform_cs_kopfmotiv.py` (`check_metric_accent`,
> `generate_cs_kopfmotiv_candidates`), `transform_consonance.py`, and
> `transform_result.py` (`TransformResult`). (A separate rhythm-only
> `episode/rhythm_transform_apply.py` also defines an `apply_transform` for the
> episode layer — not this one.)

### `TransformResult`

```python
@dataclasses.dataclass(frozen=True)
class TransformResult:
    """Result of applying a transformation to a degree/duration sequence."""
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    transform_name: str           # e.g. "inversion", "inverted_augmentation"
    source: str                   # e.g. "subject_kopfmotiv", "answer"
```

### `apply_transform`

```python
def apply_transform(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    transform: str,
    pivot_degree: int = 1,
) -> TransformResult:
```

Applies a named transformation. `pivot_degree` is the axis for inversion
(default: tonic). Supported transforms: `"inversion"`, `"augmentation"`,
`"diminution"`, `"retrograde"`, `"retrograde_inversion"`.

**Inversion**: each interval is negated around the pivot. Degree d becomes
`pivot_degree - (d - pivot_degree)`, wrapped to 1-7.

**Augmentation**: each duration is doubled. If any doubled duration is not
in VALID_DURATIONS, returns None.

**Diminution**: each duration is halved. If any halved duration is not in
VALID_DURATIONS, returns None.

**Retrograde**: time order reversed for both degrees and durations.

**Retrograde-inversion**: inversion then retrograde.

### `apply_compound_transform`

```python
def apply_compound_transform(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    transforms: list[str],
    pivot_degree: int = 1,
) -> TransformResult | None:
```

Applies a sequence of transformations in order. Returns None if any
intermediate step produces an invalid duration.

### `check_metric_accent`

```python
def check_metric_accent(
    durations: tuple[Fraction, ...],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> bool:
```

Returns True if the longest note(s) fall on strong beats (PR-027).
Used to validate retrograde and diminution transforms.

### `generate_cs_kopfmotiv_candidates`

```python
def generate_cs_kopfmotiv_candidates(
    subject_kopfmotiv_degrees: tuple[int, ...],
    subject_kopfmotiv_durations: tuple[Fraction, ...],
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> list[TransformResult]:
```

Generates CS kopfmotiv candidates by applying transformations from the
safety ranking (TRANSFORM_SAFETY_ORDER) to the subject's kopfmotiv.
For each transform:
1. Apply the transform.
2. Check metric accent preservation.
3. Check strong-beat consonance at all required Jv values.
4. If 1-2 pitches clash, attempt pitch adjustment (max 1 step, contour
   preserved, max 1/3 of notes adjusted).
5. If valid, add to candidates list.

Returns candidates in safety-ranking order (safest first).

---

## Cells (`subject_generator/cells.py`)

> Facade over `cells_types.py` (`Cell`, `CellCatalogue`, `CellChain`),
> `cells_extract.py` (`build_cell_catalogue`), `cells_pairing.py`, and the
> `cell_tables*.py` selection/geometry helpers.

### `Cell`

```python
@dataclasses.dataclass(frozen=True)
class Cell:
    """A contiguous sub-sequence extracted from a voice."""
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    source: str                    # "subject", "cs", "answer"
    source_zone: str               # "kopfmotiv", "fortspinnung", "kadenz", "full"
    transform: str                 # "original", "inversion", "augmentation", etc.
    original_voice: int            # voice index of the source (for voice exchange)
```

### `CellCatalogue`

```python
@dataclasses.dataclass(frozen=True)
class CellCatalogue:
    """The shared cell catalogue built from a subject pair."""
    cells: tuple[Cell, ...]
    chains: tuple[CellChain, ...]  # pre-built valid chains
```

### `CellChain`

```python
@dataclasses.dataclass(frozen=True)
class CellChain:
    """A concatenation of cells filling a zone."""
    cells: tuple[Cell, ...]
    total_duration: Fraction
    boundary_smoothness: float     # score from PR-039
    source_diversity: int          # count of distinct sources (PR-041)
```

### `build_cell_catalogue`

```python
def build_cell_catalogue(
    subject_degrees: tuple[int, ...],
    subject_durations: tuple[Fraction, ...],
    cs_degrees: tuple[int, ...] | None,
    cs_durations: tuple[Fraction, ...] | None,
    answer_degrees: tuple[int, ...] | None,
    answer_durations: tuple[Fraction, ...] | None,
    zone_boundaries: dict[str, tuple[int, int]],
) -> CellCatalogue:
```

Extracts all cells from all sources and their transformations. For each
source (subject, CS if available, answer if available):
1. Extract every contiguous sub-sequence of 2+ notes.
2. For each, generate all 5 transformations via `transform.apply_transform`.
3. Deduplicate by (degree pattern, duration pattern).
4. Build chains for each zone duration.
5. Score chain boundary smoothness (PR-039) and source diversity (PR-041).

The catalogue is built incrementally: after subject generation (Phase 3),
build with subject only. After CS generation (Phase 4), rebuild with
subject + CS + answer. The CS generation uses the subject-only catalogue;
the episode generator later uses the full catalogue.

### `find_cells_for_zone`

```python
def find_cells_for_zone(
    catalogue: CellCatalogue,
    zone_duration: Fraction,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    zone_onset: Fraction,
    harmonic_slots: list[str],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
) -> list[tuple[Cell | CellChain, float]]:
```

Returns (cell_or_chain, quality_score) pairs for all catalogue entries
that span the given zone duration and pass consonance checks against
the subject at the zone alignment. Pitch adjustment (§18.4) is applied
where needed. Entries requiring adjustment of > 1/3 of notes are
rejected (PR-038).

### `adjust_cell_pitches`

```python
def adjust_cell_pitches(
    cell_degrees: tuple[int, ...],
    subject_degrees: list[int],
    zone_onset: Fraction,
    cell_durations: tuple[Fraction, ...],
    harmonic_slots: list[str],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
) -> tuple[int, ...] | None:
```

CP-SAT micro-problem: fix consonant degrees, let dissonant ones vary by
+/-1 with contour preservation. Returns adjusted degrees or None if
infeasible or > 1/3 of notes need adjustment.

### `count_fragment_yield`

```python
def count_fragment_yield(
    catalogue: CellCatalogue,
    subject_degrees: list[int],
    cs_degrees: list[int],
    subject_durations: list[Fraction],
    cs_durations: list[Fraction],
    harmonic_slots: list[str],
    inversion_distances: list[int],
    mode: str,
    metre: tuple[int, int],
) -> int:
```

Counts the number of validated two-voice fragment pairs from the
catalogue. A fragment pair is validated if both cells pass consonance
checks when one is in each voice at a given alignment. Returns the
count (must be >= FRAGMENT_YIELD_MIN = 10 for PR-055).

---

## Pipeline (`subject_generator/generate.py`)

> `generate.py` is the orchestration facade; the seed/candidate machinery lives
> in `generate_seed_setup.py`, `generate_seed_context.py`,
> `generate_candidate_cascade.py`, `generate_candidate_assembly.py` and
> `generate_statement_gate.py`. Answer-type detection is
> `generate_candidate_cascade._detect_answer_type`.

### Internal structure

```python
def generate(brief: ResolvedBrief) -> GeneratedSubjectPair:
    # Raw generation draws ONE derived seed off brief.seed (the retry breadth
    # lives at the pair level in generate(); this per-raw single seed replaced
    # the degenerate SEED_COUNT loop, knob diet 2026-07-21).
    base_rng = random.Random(brief.seed)
    seed = base_rng.randint(0, 2**31 - 1)
    if True:  # single derived seed
        rng = random.Random(seed)
        length_bars = rng.randint(*brief.subject_length_bars)
        total_dur = bar_length(brief.metre) * length_bars

        # Phase 0
        harmonic_slots = build_harmonic_skeleton(...)

        # Phase 1: Kopfmotiv rhythms only (curated templates)
        km_patterns = enumerate_km_rhythm_patterns(
            total_dur=total_dur, length_bars=length_bars, bl=bl,
            rhythmic_archetype=brief.rhythmic_archetype,
        )

        # Phase 2
        kopfmotiv_candidates = search_kopfmotiv(..., rhythm_patterns=km_patterns)

        # Phase 3+: lazy continuation search; fort/kad rhythms are
        # enumerated per kopfmotiv candidate from its remainder
        for cand in search_continuations(kopfmotiv_candidates, ..., total_dur):
            # zones are per-subject, from note counts
            zones = compute_zone_boundaries(
                km_notes=len(cand.km_degrees),
                fort_notes=len(cand.fort_degrees),
                kad_notes=len(cand.kad_degrees),
            )
            subject_degrees = list(cand.km_degrees) + cand.fort_degrees + cand.kad_degrees
            subject_durations = list(cand.km_durations) + cand.fort_rhythm + cand.kad_rhythm
            # reject cross-zone duration runs, then proceed to answer,
            # CS1, cell catalogue, and the pair quality gate; the first
            # candidate to pass every gate is returned
            # Phase 4a: answer (octave when brief.answer_interval == 8,
            # else tonal/real detected from the degree sequence)
            answer_degrees, answer_durations = generate_answer(...)

            # Phase 4b: CS1 against the subject, with the candidate's
            # own stretto offset
            cs1 = generate_countersubject(
                ..., zones=zones, stretto_offset=cand.km_stretto_offset,
            )
            if cs1 is None:
                continue  # next continuation candidate

            # Cell catalogue (subject + CS1), then the pair quality gate
            catalogue = build_cell_catalogue(..., zone_boundaries=zone_bounds)
            pair_score = score_pair_quality(..., cell_catalogue=catalogue)
            if not pair_gate_passes(pair_score):
                continue

            # Cell tables + assembly. The pair's stretto delay is chosen from
            # the FULL subject + answer by the beat-strength-aware criterion
            # (subject_stretto), NOT the kopfmotiv head length. None => the
            # subject strettos at no clean delay and is stated plainly.
            stretto_offset = select_stretto_offset(
                subject_degrees, subject_durations,
                answer_degrees, answer_durations, brief.metre, brief.home_key,
            )
            return GeneratedSubjectPair(
                ..., zones=zones,
                stretto_offset=stretto_offset,
                cell_catalogue=catalogue,
            )

    assert False, "No subject survived (seed=...)"
```

CS2 (voice_count >= 3) follows CS1 with subject + CS1 as fixed voices;
the codetta is generated after the pair gate when the brief requires it.

### `generate_countersubject`

```python
def generate_countersubject(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    catalogue: CellCatalogue,
    fixed_voices: list[FixedVoice],
    zone_boundaries: dict[str, tuple[int, int]],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
```

Generates one countersubject using the transformation-guided pipeline
from subject_architecture.md §21 Phase 4:

**Step 1: CS kopfmotiv** via `generate_cs_kopfmotiv_candidates`
(`transform_cs_kopfmotiv.py`). Tries transformations in safety order. Takes the
first valid candidate.

**Step 2: CS fortspinnung.** Two strategies tried in order:

*Strategy A: Cell assembly.* Call `find_cells_for_zone` from `cells.py`.
If any cell/chain passes consonance at this alignment with quality score
above threshold, use the best one.

*Strategy B: CP-SAT.* If no catalogue cell fits, enumerate CS rhythm
candidates for the fortspinnung zone, pre-filter by complementarity,
and solve via `solve_pitch_sequence` with a `ctx.counterpoint`
(`CounterpointSpec`) carrying:
- `suspension_types` derived from the required Jv values (non-empty enables
  the suspension blocks; the suspension bonuses on `ctx.counterpoint_weights`
  reward them)
- `variable_intervals` computed from the Jv interval tables
- `stretto_offsets` from the brief's viable stretto offsets

**Step 3: CS kadenz.** Same two strategies as fortspinnung. Conventional
cadential formulae are tried first (deterministic); CP-SAT as fallback.

**Step 4: Assembly and validation.** Concatenate zones. Check step
connection at boundaries. Run `score_pair_quality`. If hard violations
> 0, try next-best candidates from each zone.

Returns (degrees, durations) or raises RuntimeError if no valid CS found.

---

## Tests

### sg_kopfmotiv tests

**test_exhaustive_finds_all_valid**
For a minimal 2-note Kopfmotiv (7^2 = 49 candidates), verify that
search_kopfmotiv returns exactly the candidates that pass all filters
when checked independently.

**test_opening_degree_filter**
All returned candidates have d[0] == brief.opening_degree.

**test_span_filter_fugue**
For stretto=required, all candidates have span <= KOPFMOTIV_SPAN_FUGUE.

**test_span_filter_invention**
For stretto=optional, all candidates have span <= KOPFMOTIV_SPAN_INV.

**test_direction_change**
Every candidate has at least one direction reversal.

**test_stretto_clean**
Every candidate passes stretto check at the primary offset (subject vs
subject, and subject vs tonal answer).

**test_ranking_fugue_prefers_stretto**
For a fugue brief, the top candidate has the highest n_clean_stretto_offsets
among all candidates with equal n_clean_inversion_keys.

**test_ranking_invention_prefers_sequence**
For an invention brief, the top candidate has the highest
n_transposable_levels among all candidates with equal scores on higher-
priority criteria.

### sg_rhythm_enum tests

**test_running_fortspinnung_moderate_4_4**
For "running", "moderate", 1-bar 4/4, zone="fortspinnung": returns
multiple patterns — at least the uniform pattern (8 quavers) and at
least one pillar variant. The uniform pattern is `[Fraction(1,8)] * 8`.
Each pillar variant replaces one quaver pair on a strong beat with a
crotchet.

**test_running_fortspinnung_has_pillar**
For "running", "moderate", 1-bar zone="fortspinnung" in 4/4: at least
one returned pattern contains a crotchet (Fraction(1,4)) among quavers.

**test_kopfmotiv_long_opening**
For zone="kopfmotiv", notes_per_bar=(3,5), half-bar (Fraction(1,2)) in 4/4:
returns patterns including a long-opening variant (longest note first) and,
where a uniform multiset exists, a uniform variant.

**test_kopfmotiv_sparse_short**
For zone="kopfmotiv", notes_per_bar=(2,3), half-bar in 4/4:
returns at least one pattern. Patterns include both 2-note and 3-note
partitions of the half-bar zone.

**test_kadenz_broadening_moderate**
For zone="kadenz", notes_per_bar=(3,5), 1-bar 4/4: all returned patterns
are sorted ascending (cadential broadening). The last note is at least as
long as every other note.

**test_kadenz_short_zone_fallback**
For zone="kadenz", notes_per_bar=(3,5), quarter-bar (Fraction(1,4)): zone
too short for broadening at more than 1 note. Returns at least one valid
partition.

**test_all_patterns_valid_durations**
For every returned pattern (all zones, all archetypes), every duration
is in VALID_DURATIONS.

**test_all_patterns_sum_to_zone**
For every returned pattern, sum(durations) == zone_duration.

**test_dotted_produces_pairs**
For "dotted", zone="fortspinnung", every pattern consists of
alternating long-short values.

**test_classify_beats_correct**
For a known 4/4 quaver pattern, strong_indices are exactly those at
beat 1 and beat 3 positions.

**test_complementarity_no_overlap**
Subject [1/4, 1/4, 1/4, 1/4], CS [1/8]*8. Many CS onsets fall between
subject onsets. Score > 0.5.

**test_complementarity_full_overlap**
Subject [1/4]*4, CS [1/4]*4 (identical rhythms). All non-trivial CS
onsets coincide with subject onsets. Score = 0.0.

**test_complementarity_single_onset**
CS = [1/1] (one note spanning the whole zone). Only onset is zone_onset.
Returns 0.0 (no non-trivial onsets to evaluate).

### sg_solver tests

**test_solver_respects_chord_membership**
Build a SolverContext with one strong beat. The solution degree must be
in CHORD_TONES[active_chord].

**test_solver_respects_step_resolution**
Build a context with three notes: strong-weak-strong. The weak-beat
degree must be within step distance of both neighbours.

**test_solver_infeasible_returns_none**
Build a context where the strong-beat allowed set is empty. Returns None.

**test_solver_bans_oscillation**
Oscillation (d[k] == d[k+2]) is a hard generator ban (#0005), not a
priced penalty: the solution has zero A-B-A triples with no oscillation
knob in the objective at all.

**test_solver_rewards_figure_placement**
Build a context where a transposed Kopfmotiv cell fits at one position.
The solution places the figure there.

**test_solver_cs_pairwise_consonance**
Build a CS context with one fixed voice. At every strong beat, the
interval between the solution and the fixed voice is in the safe set.

**test_solver_cs_no_parallel_fifths**
Build a CS context where the only two candidates at consecutive strong
beats would produce parallel fifths. The solver avoids them or returns
None.

**test_solver_deterministic**
Two calls with identical SolverContext produce the same result.

### sg_generate integration tests

**test_generate_returns_pair**
generate(brief) returns a GeneratedSubjectPair.

**test_generate_deterministic**
Same seed produces identical output.

**test_generate_degrees_in_range**
All degrees in [1, 7].

**test_generate_durations_valid**
All durations in VALID_DURATIONS.

**test_generate_no_oscillation**
The winning subject has zero A-B-A-B triples longer than 2 (the
symptom that motivated this rewrite).

**test_generate_cs1_consonant**
At every strong beat, subject-CS1 interval is in the safe set for
all inversion distances.

**test_generate_cs2_triple_consonance**
At every strong beat, all three pairwise intervals (subject-CS1,
subject-CS2, CS1-CS2) are in their respective safe sets.

**test_generate_figure_placement**
The Fortspinnung contains at least one subsequence whose interval
sequence matches a transposed or inverted copy of the Kopfmotiv.

**test_generate_seed_variation**
Different seeds produce different subjects.

### sg_transform tests

**test_inversion_reverses_intervals**
Inversion of degrees [1, 2, 3] around pivot=1 produces [1, 7, 6] (intervals
negated). Verify each interval sign is flipped.

**test_augmentation_doubles_durations**
Augmentation of [1/8, 1/8, 1/4] produces [1/4, 1/4, 1/2]. All durations
in VALID_DURATIONS.

**test_augmentation_rejects_invalid**
Augmentation of [1/2, 1/2] produces [1/1, 1/1]. Augmentation of [1/1]
would produce 2/1 which is not in VALID_DURATIONS; returns None.

**test_diminution_halves_durations**
Diminution of [1/4, 1/4, 1/2] produces [1/8, 1/8, 1/4].

**test_retrograde_reverses_order**
Retrograde of degrees [1, 3, 5] with durations [1/4, 1/8, 1/8] produces
degrees [5, 3, 1] with durations [1/8, 1/8, 1/4].

**test_compound_inverted_augmentation**
Applying ["inversion", "augmentation"] to [1, 2, 3] with [1/8, 1/8, 1/4]
produces inverted degrees with doubled durations.

**test_metric_accent_preserved**
For a pattern [1/2, 1/8, 1/8, 1/4] starting on beat 1 in 4/4: the longest
note (minim) falls on beat 1 (strong). Returns True.

**test_metric_accent_violated**
For a retrograde of [1/4, 1/8, 1/2] = [1/2, 1/8, 1/4] starting on beat 2
(weak) in 4/4: the longest note falls on a weak beat. Returns False.

**test_cs_kopfmotiv_candidates_safety_order**
generate_cs_kopfmotiv_candidates returns candidates ordered by the safety
ranking. The first candidate uses inverted_augmentation if valid.

**test_cs_kopfmotiv_skips_forbidden**
No candidate uses transposition_same_rhythm (PR-025).

### sg_cells tests

**test_cell_extraction_produces_all_subsequences**
For a 4-note subject, cell extraction produces subsequences of lengths
2, 3, and 4. Count = 3 + 2 + 1 = 6.

**test_cell_extraction_with_transforms**
Each extracted cell generates up to 5 additional transforms (inversion,
augmentation, diminution, retrograde, retrograde_inversion). Verify that
the catalogue contains transformed cells with correct degree patterns.

**test_deduplication**
A cell and its identity transform (no change) are not stored twice.
Two cells with identical (degree_pattern, duration_pattern) are deduplicated.

**test_chain_boundary_smoothness**
A chain of two cells where the last degree of cell_1 and first degree of
cell_2 differ by 1 step has boundary_smoothness = 1.0. A chain where they
differ by 4 steps has lower smoothness.

**test_chain_no_cadential_mid**
A chain placing a cell with a long final note (minim) in the middle position
is rejected or penalised (PR-040).

**test_pitch_adjustment_preserves_contour**
adjust_cell_pitches on a cell [1, 3, 2, 4] (up-down-up) returns a result
where every interval sign is preserved.

**test_pitch_adjustment_rejects_over_threshold**
A cell where 3 of 4 notes need adjustment (> 1/3) returns None (PR-038).

**test_pitch_adjustment_max_one_step**
Adjusted degrees differ from originals by at most 1 diatonic step (PR-036).

**test_find_cells_for_zone_returns_consonant**
All cells returned by find_cells_for_zone pass strong-beat consonance
against the subject at the given alignment.

**test_fragment_yield_minimum**
For a well-formed pair, count_fragment_yield returns >= 10 (PR-055).

**test_cell_catalogue_includes_stretto_truncated**
The catalogue includes kopfmotiv-only cells (stretto-truncated subject
versions) as first-class entries.

### Pair quality tests (sg_objective)

**test_pair_quality_hard_violations_zero**
For a pair produced by generate(), score_pair_quality returns
hard_violations == 0.

**test_pair_quality_stretto_compatibility**
score_pair_quality checks CS vs incoming subject at stretto offsets.
A pair that fails at a stretto offset has stretto_clean_offsets reduced.

**test_pair_quality_sequenceability_full_pair**
score_pair_quality.sequenceable_levels tests the full subject+CS pair,
not just the kopfmotiv.

**test_pair_quality_fragment_yield**
score_pair_quality.fragment_yield counts two-voice fragments from the
shared catalogue.

### Updated sg_generate integration tests

**test_generate_cs_derived_from_subject**
The CS kopfmotiv's interval sequence matches a recognised transformation
of the subject's kopfmotiv (inversion, augmentation, or compound).

**test_generate_cs_rhythmic_complementarity**
CS rhythmic complementarity is enforced structurally by the CS rhythm pre-filter
(sort by complementarity, take top N), not a hard 0.3 gate — the former
COMPLEMENTARITY_MIN tunable was dead and removed 2026-07-21.

**test_generate_cs_no_parallel_fifths**
At every strong beat, no parallel fifths or octaves between subject and CS.

**test_generate_pair_invertible**
The pair works in both voice positions (subject above CS, CS above subject)
with zero hard-rule violations (PR-056).

**test_generate_pair_fragment_yield**
count_fragment_yield(catalogue, subject, CS) >= FRAGMENT_YIELD_MIN.

**test_generate_pair_sequenceable**
The full subject+CS pair has sequenceability score >= 1 (invention) or
>= 0 (fugue). Score = count of distinct generic intervals on strong beats,
capped at 5.

---

## Appendix: Pair Rules (PR-001 through PR-058)

Merged from `pair_rules.md` (2026-03-19). See pair_design.md for rationale
and cross-references.

The full pair rule set is maintained in `docs/Tier3_Design/pair_rules.md`
and is incorporated here by reference. Key updates since the original
rule set:

- **PR-047a (new, hard, invention only):** Sequenceability score > 0
  required for inventions. Score = count of distinct generic intervals
  on strong beats between subject and CS. A pair with 0 distinct
  intervals cannot support sequential episodes.
- **PR-047 (revised, soft):** Target sequenceability score ≥ 3.
- **PR-048 (revised, preference):** Prefer score ≥ 4.
- Sequenceability is no longer measured by transposition-level counting
  (the old metric was invariant under equal transposition and always
  returned 0 or 5).
