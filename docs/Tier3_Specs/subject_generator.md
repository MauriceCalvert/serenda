# Spec: subject_generator (CP-SAT rewrite)

**Responsibility:** Generate a baroque subject, countersubjects, and answer
from a `ResolvedBrief` using OR-Tools CP-SAT constraint programming.
Every pitch sequence (subject, CS1, CS2, ..., CS_N) is produced by a
constraint solver, not by random sampling.

**New files:**

| File | Responsibility |
|------|----------------|
| `sg_generate.py` | Top-level pipeline (rewrite) |
| `sg_kopfmotiv.py` | Exhaustive Kopfmotiv search |
| `sg_rhythm_enum.py` | Rhythm pattern enumeration |
| `sg_solver.py` | Generic CP-SAT model builder for pitch sequences |
| `sg_objective.py` | Objective function components |

**Retained files (unchanged):**

| File | Responsibility |
|------|----------------|
| `sg_layer1_harmony.py` | Harmonic skeleton (Phase 0) |
| `sg_harmony.py` | Consonance tables, safe interval lookups |
| `sg_metre.py` | bar_length, strong_beat_onsets, onset lists |
| `sg_constants.py` | CHORD_TONES, spans, limits, semitone tables |
| `sg_codetta.py` | Codetta generation |
| `sg_zones.py` | Zone boundary computation |

**Deleted files:**

| File | Reason |
|------|--------|
| `sg_layer2_degrees.py` | Replaced by sg_kopfmotiv.py + sg_solver.py |
| `sg_layer3_rhythm.py` | Replaced by sg_rhythm_enum.py |
| `sg_layer4_fill.py` | Replaced by sg_solver.py |
| `sg_relaxation.py` | Solver proves infeasibility; no iterative relaxation |
| `sg_countersubject.py` | Replaced by sg_solver.py (CS phases) |

**Moved:**

| Function | From | To |
|----------|------|-----|
| `detect_answer_type` | `sg_layer5_verify.py` | `sg_generate.py` |

`sg_layer5_verify.py` is deleted after extraction. `verify_stretto_and_inversion`
is no longer needed; its stretto-checking logic is absorbed into
`sg_kopfmotiv.py` for candidate filtering.

**External dependency:** `ortools` (pip install ortools). CPU-only.

---

## Constants

```python
# --- Existing (from sg_constants.py, unchanged) ---
# CHORD_TONES, MAJOR_SEMITONES, MINOR_SEMITONES, VALID_DURATIONS,
# KOPFMOTIV_SPAN_FUGUE, KOPFMOTIV_SPAN_INV, TONIC_MAX_RECURRENCE

# --- New (in sg_constants.py) ---
KOPFMOTIV_TOP_K:        int = 10       # candidates carried from Phase 2 to Phase 3
SOLVER_TIME_LIMIT_MS:   int = 2000     # per (kopfmotiv, rhythm) pair
MAX_RELAXATION_STEPS:   int = 3        # unchanged
KOPFMOTIV_EXHAUST_LIMIT: int = 100_000 # above this, use CP-SAT instead of enumeration

# Objective weights (subject continuation, Phase 3)
FIGURE_WEIGHT:          int = 100      # bonus per figure placement
OSCILLATION_PENALTY:    int = 50       # penalty per A-B-A triple
ASCENDING_BONUS:        int = 10       # bonus per ascending move meeting bias

# Objective weights (countersubject, Phase 4+)
CONTRARY_MOTION_BONUS:  int = 30       # bonus per strong-beat contrary move
OBLIQUE_MOTION_BONUS:   int = 20       # bonus per strong-beat oblique move

# CS rhythm pre-filtering
CS_RHYTHM_CANDIDATES_MAX: int = 50     # max rhythms passed to solver per CS voice

# Duration step-up tables (rhythm enumeration, zone-specific patterns)
LONGER_DURATION: dict[Fraction, Fraction] = {
    Fraction(1, 16): Fraction(1, 8),   # semiquaver -> quaver
    Fraction(1, 8):  Fraction(1, 4),   # quaver -> crotchet
    Fraction(1, 4):  Fraction(1, 2),   # crotchet -> minim
    Fraction(1, 2):  Fraction(1, 1),   # minim -> semibreve
}
LONGER_2: dict[Fraction, Fraction] = {
    Fraction(1, 16): Fraction(1, 4),   # semiquaver -> crotchet
    Fraction(1, 8):  Fraction(1, 2),   # quaver -> minim
    Fraction(1, 4):  Fraction(1, 1),   # crotchet -> semibreve
}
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
2. Phase 1: `enumerate_rhythm_patterns` for each zone.
3. Phase 2: `search_kopfmotiv` -- returns top-K candidates.
4. Phase 3: for each Kopfmotiv candidate x each Fortspinnung+Kadenz
   rhythm combination, call `solve_continuation`. Keep the best solution.
   If all INFEASIBLE, apply relaxation (section 21).
5. Phase 4: `solve_countersubject` for CS1, with subject degrees fixed.
6. Phase 5: `solve_countersubject` for CS2 (if voice_count >= 3), with
   subject + CS1 degrees fixed.
7. Phase N+3: repeat for CS3, CS4, etc.
8. `detect_answer_type` on the winning subject.
9. `generate_answer` (existing).
10. `generate_codetta` if needed (existing).
11. Assemble and return `GeneratedSubjectPair`.

Uses a single `random.Random` instance seeded from `brief.seed` for any
tie-breaking where the solver returns multiple optimal solutions.

Raises `RuntimeError` if all relaxation steps are exhausted without a
solution, naming the unsatisfied constraint.

---

## sg_rhythm_enum.py

### `enumerate_rhythm_patterns`

```python
def enumerate_rhythm_patterns(
    zone_duration: Fraction,
    archetype: str,
    density: str,
    metre: tuple[int, int],
    zone_onset: Fraction = Fraction(0),
    zone: str = "fortspinnung",
) -> list[list[Fraction]]:
```

Returns all valid duration sequences for a single zone. The `zone`
parameter selects zone-specific rhythm rules.

**Zone `"kopfmotiv"`:** Ignore `archetype`. Generate two patterns:

1. Long-opening pattern: first note = `LONGER_DURATION[base]`, rest =
   `base`. If `LONGER_DURATION[base]` alone exceeds `zone_duration`,
   fall back to uniform.
2. Uniform pattern: all notes at `base` (existing `_enumerate_running`).

`LONGER_DURATION` maps each base to one step longer:
`{1/16: 1/8, 1/8: 1/4, 1/4: 1/2, 1/2: 1/1}`.

**Zone `"kadenz"`:** Ignore `archetype`. Generate cadential broadening:
body notes at `base`, penultimate = `LONGER_DURATION[base]`, final =
`LONGER_2[base]` (two steps longer: `{1/16: 1/4, 1/8: 1/2, 1/4: 1/1}`).
If two-step value is not in VALID_DURATIONS or exceeds remaining
duration, use one-step for both penultimate and final. If the zone is
too short for any broadening (< 3 notes), fall back to uniform.

**Zone `"fortspinnung"` (default):** Apply archetype-driven rules:

- `"running"`: uniform pattern of equal `base` values (as before), PLUS
  pillar variants. A pillar replaces one `base` note on a strong beat
  with `LONGER_DURATION[base]`, absorbing the following `base` note. One
  pillar variant per internal strong beat. For multi-bar zones, also
  generate two-pillar variants (one per bar, each on the first strong
  beat of its bar). Return uniform + all valid pillar variants.

- `"dotted"`: unchanged (long-short pairs).

- `"suspensive"`: unchanged (barline-crossing ties).

- `"mixed"`: unchanged (bar-wise running/suspensive alternation).

**Constraints on all patterns (unchanged):**

- Every duration in VALID_DURATIONS (L006).
- Sum equals zone_duration exactly.
- At least one note onset on an internal strong beat (waived when none
  exists in the zone).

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

## sg_kopfmotiv.py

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
2. For each sequence, test all hard constraints (vectorised where possible):
   - d[0] == opening_degree
   - Span <= KOPFMOTIV_SPAN (computed via semitone table)
   - Direction change exists
   - Closing degree in CHORD_TONES["I"] | CHORD_TONES["V"]
   - Strong-beat chord membership (for each rhythm pattern)
   - Inversion consonance at all distances (section 11)
   - Stretto compatibility (primary offset, subject vs subject and
     subject vs tonal answer)
   - Natural minor constraint
   - interval_vocabulary conformance (step_bias, max_leap)
   - contour conformance
3. Score surviving candidates (see sg_objective.py).
4. Sort descending by score. Return top K.

**When N > 5 notes:** build a CP-SAT model with the same constraints
and objective. Solve with enumeration mode (enumerate up to K solutions).

### `KopfmotivCandidate`

```python
@dataclasses.dataclass(frozen=True)
class KopfmotivCandidate:
    degrees: tuple[int, ...]
    score: float
    n_clean_stretto_offsets: int
    n_clean_inversion_keys: int
    n_transposable_levels: int
    fragmentation_score: int
```

---

## sg_solver.py

### `SolverContext`

```python
@dataclasses.dataclass(frozen=True)
class SolverContext:
    """All inputs needed to build a CP-SAT pitch model."""
    mode: str                              # "major" or "minor"
    metre: tuple[int, int]
    harmonic_slots: list[str]              # one chord per harmonic-rhythm slot
    inversion_distances: list[int]         # e.g. [7] or [9, 11]
    durations: list[Fraction]              # rhythm pattern for this voice
    zone_onset: Fraction                   # onset of first note in the piece
    strong_indices: list[int]              # indices of strong-beat notes
    weak_indices: list[int]               # indices of weak-beat notes
    fixed_voices: list[FixedVoice]         # all prior voices (empty for subject)
    kopfmotiv_intervals: tuple[int, ...] | None  # for figure-placement objective
    zone_tag: str                          # "fortspinnung", "kadenz", "cs"
    closing_degrees: frozenset[int] | None # required final degree (Kadenz only)
    tonic_max_recurrence: int              # TONIC_MAX_RECURRENCE
    max_leap_diatonic: int                 # from interval_vocabulary
    contour: str                           # "arch", "ascending", "descending", "mixed"
    ascending_bias: float                  # from interval_vocabulary
    objective_weights: ObjectiveWeights    # configurable weight bundle
    time_limit_ms: int                     # solver time limit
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

```python
@dataclasses.dataclass(frozen=True)
class ObjectiveWeights:
    figure_weight: int
    oscillation_penalty: int
    ascending_bonus: int
    contrary_motion_bonus: int
    oblique_motion_bonus: int
```

### `solve_pitch_sequence`

```python
def solve_pitch_sequence(
    ctx: SolverContext,
) -> list[int] | None:
```

Builds and solves a CP-SAT model. Returns the degree sequence or None
if INFEASIBLE.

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

   Contour: depends on `ctx.contour`:
   - "arch": define auxiliary variables tracking cumulative direction.
     At least one ascending run followed by at least one descending run.
   - "descending": d[0] >= d[last].
   - "ascending": d[0] <= d[last].
   - "mixed": no contour constraint.

3. **Pairwise constraints (CS phases only).** For each FixedVoice in
   `ctx.fixed_voices`, at each strong-beat index `k`:
   - Compute the fixed voice's degree sounding at the onset of d[k].
   - The interval (fixed_degree - d[k]) % 7 must be in the safe set
     for that voice's distance. Encoded as AllowedAssignments on d[k].
   - No parallel perfect intervals: for consecutive common-offset
     positions (k, k+1), the pair (interval[k], interval[k+1]) must
     not be (0,0), (4,4), or (7,7) mod 7. Encoded as ForbiddenAssignments
     on (d[k], d[k+1]) given the fixed voice's degrees.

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

   Oscillation penalty:
   - For each triple (k, k+1, k+2): BoolVar `osc_k = (d[k] == d[k+2])`.
     Objective: `-= osc_k * oscillation_penalty`.

   Ascending bias:
   - For each consecutive pair: BoolVar `asc_k = (d[k+1] > d[k])`.
     Objective: `+= asc_k * ascending_bonus`.

   Contrary motion (CS only):
   - For each strong-beat pair where the fixed voice moves:
     BoolVar `contrary_k` = CS moves in opposite direction.
     Objective: `+= contrary_k * contrary_motion_bonus`.

   Oblique motion (CS only):
   - For each strong beat where one voice sustains and the other moves:
     BoolVar `oblique_k`. Objective: `+= oblique_k * oblique_motion_bonus`.

5. **Solve.** `solver.parameters.max_time_in_seconds = time_limit_ms / 1000`.
   `solver.parameters.num_workers = 0` (auto-detect cores).
   If status is OPTIMAL or FEASIBLE: extract and return degrees.
   If INFEASIBLE or MODEL_INVALID: return None.

---

## sg_objective.py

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
  to kopfmotiv_length; for each, check parallel perfect intervals
  between subject and itself, and subject and tonal answer.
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

---

## sg_generate.py (pipeline)

### Internal structure

```python
def generate(brief: ResolvedBrief) -> GeneratedSubjectPair:
    rng = random.Random(brief.seed)

    # Phase 0
    harmonic_slots = build_harmonic_skeleton(...)
    length_bars = rng.randint(...)

    # Phase 1
    zone_rhythms = {
        zone: enumerate_rhythm_patterns(..., zone=zone)
        for zone in ("kopfmotiv", "fortspinnung", "kadenz")
    }

    # Phase 2
    kopfmotiv_candidates = search_kopfmotiv(...)

    # Phase 3: try all (kopfmotiv, rhythm) pairs
    best = None
    for km in kopfmotiv_candidates:
        for fort_rhythm in zone_rhythms["fortspinnung"]:
            for kad_rhythm in zone_rhythms["kadenz"]:
                result = solve_continuation(...)
                if result is not None and (best is None or result.score > best.score):
                    best = result

    if best is None:
        # Relaxation (rare)
        ...

    subject_degrees = list(best.kopfmotiv.degrees) + best.continuation_degrees
    subject_durations = ... # from the winning rhythm combination

    # Phase 4: CS1
    cs1_rhythms = enumerate_cs_rhythm_patterns(...)
    cs1_result = solve_best_cs(
        fixed_voices=[FixedVoice(subject)],
        rhythm_candidates=cs1_rhythms,
        ...
    )

    # Phase 5: CS2 (if needed)
    if brief.voice_count >= 3:
        cs2_result = solve_best_cs(
            fixed_voices=[FixedVoice(subject), FixedVoice(cs1)],
            ...
        )

    # Phase N+3: CS3, CS4, etc.
    additional_cs = []
    for v in range(3, brief.voice_count):
        all_fixed = [FixedVoice(subject)] + [FixedVoice(cs) for cs in prior_cs]
        cs_result = solve_best_cs(fixed_voices=all_fixed, ...)
        additional_cs.append(cs_result)

    # Answer + codetta
    answer_type, mutations = detect_answer_type(...)
    answer = generate_answer(...)
    codetta = generate_codetta(...) if needed else None

    return GeneratedSubjectPair(...)
```

### `solve_best_cs`

```python
def solve_best_cs(
    brief: ResolvedBrief,
    fixed_voices: list[FixedVoice],
    rhythm_candidates: list[list[Fraction]],
    harmonic_slots: list[str],
    rng: random.Random,
) -> tuple[list[int], list[Fraction]]:
```

For each CS rhythm candidate, builds a SolverContext and calls
`solve_pitch_sequence`. Returns the best (degrees, durations) pair.

**Pre-filtering:** Before the solver loop, all `rhythm_candidates` are
scored by `score_rhythmic_complementarity` against the fixed voices'
durations, sorted descending by complementarity score, and truncated to
`CS_RHYTHM_CANDIDATES_MAX`. This reduces solver invocations from
potentially thousands to at most 50, while preserving the most
rhythmically independent candidates (Principle 2).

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
For zone="kopfmotiv", "moderate", half-bar (Fraction(1,2)) in 4/4:
returns two patterns. The first is `[Fraction(1,4), Fraction(1,8),
Fraction(1,8)]` (crotchet + 2 quavers). The second is
`[Fraction(1,8)] * 4` (4 quavers).

**test_kopfmotiv_sparse_short**
For zone="kopfmotiv", "sparse", half-bar in 4/4: base=crotchet,
long=minim. Minim alone = half-bar, so pattern is `[Fraction(1,2)]`.
Should also return the uniform `[Fraction(1,4), Fraction(1,4)]`.

**test_kadenz_broadening_moderate**
For zone="kadenz", "moderate", 1-bar 4/4: the last note is a minim
and the penultimate note is a crotchet. All other notes are quavers.

**test_kadenz_short_zone_fallback**
For zone="kadenz", "moderate", quarter-bar (Fraction(1,4)): zone too
short for broadening (< 3 notes). Falls back to uniform quavers.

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

**test_solver_penalises_oscillation**
Build a context where two solutions exist: one with A-B-A oscillation,
one without. The non-oscillating solution wins.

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
