# Spec: episode_solver.py

**Status:** As-built and canonical (operator ruling 2026-06-10) — the
native implementation of the viterbi_design compositional model.

**Responsibility:** Diatonic second-order pathfinder for episode voice
generation. Given a rhythm grid, structural knots (pinned degrees), an
existing voice, and a cost function encoding baroque voice-leading
preferences, find the optimal pitch at every grid position.

**File:** `src/episode/episode_solver.py` (the public facade; the implementation
lives in the `solver_*` submodules listed in §11)

**Directory:** `src/episode/` (episode generation package).

**Depends on:** `theory.sg_constants`, `theory.metre`, `theory.harmony`. All cost
computation is in diatonic degrees (1-7) and pitch levels (cumulative
diatonic offsets from an opening position). MIDI conversion is the
renderer's job; the one place the solver touches MIDI is the pair solve's
termination check against the next repetition's opening (`PairBoundary`,
`theory.harmony.diatonic_pos_to_midi`).

---

## 1. Domain Representation

### 1.1 Pitch Level

A **pitch level** (pl) is a signed integer counting diatonic steps from
an arbitrary opening position. pl=0 is the opening note. pl=+1 is one
diatonic step up, pl=-1 is one step down, pl=+7 is an octave up.

The degree at any pitch level is:

```python
degree = ((opening_degree - 1 + pl) % 7) + 1
```

Pitch level is the representation that makes register explicit without
involving MIDI. Two notes with the same degree but pl differing by 7
are an octave apart.

### 1.2 Vertical Interval

The vertical interval class between two voices is:

```python
interval = (upper_degree - lower_degree) % 7
```

This is a generic diatonic interval class (0=unison, 1=second, 2=third,
3=fourth, 4=fifth, 5=sixth, 6=seventh). Consonance is checked against
`CONSONANT_INTERVAL_CLASSES = {0, 2, 4, 5}` (unison, third, fifth,
sixth).

### 1.3 Melodic Interval

The melodic interval between consecutive notes in one voice is:

```python
step = abs(curr_pl - prev_pl)
```

This is a non-negative count of diatonic steps. step=0 is a repeated
note, step=1 is stepwise, step=2 is a third, etc.

### 1.4 Perfect Intervals

Perfect consonances (for parallel detection), a module-level constant
in `episode/solver_types.py` (re-exported by the `episode_solver` facade):

```python
PERFECT_INTERVAL_CLASSES: frozenset[int] = frozenset({0, 4})
```

0 = unison/octave. 4 = fifth.

### 1.5 Tritone Detection

The tritone (augmented fourth / diminished fifth) occurs between
specific degree pairs. Defined as module-level constants in
`episode/voice_leading.py` (their canonical leaf home, #0090), re-exported by
`solver_types` and the `episode_solver` facade:

```python
TRITONE_PAIRS_MAJOR: frozenset[frozenset[int]] = frozenset({
    frozenset({4, 7}),
})
TRITONE_PAIRS_MINOR: frozenset[frozenset[int]] = frozenset({
    frozenset({2, 6}),
})
```

A vertical interval is a tritone when `{follower_degree, leader_degree}`
is in the appropriate set for the current mode.

---

## 2. Data Types

All frozen dataclasses per L022.

### 2.1 EpisodeKnot

```python
@dataclass(frozen=True)
class EpisodeKnot:
    """A structural tone the solver must pass through."""
    onset: Fraction       # absolute position in whole-note units
    degree: int           # 1-based diatonic degree
    pitch_level: int      # diatonic offset from opening position
```

### 2.2 ExistingVoiceGrid

```python
@dataclass(frozen=True)
class ExistingVoiceGrid:
    """The other voice's degrees and pitch levels at each grid position."""
    degrees: tuple[int, ...]        # one per grid position
    pitch_levels: tuple[int, ...]   # one per grid position
    opening_degree: int             # the other voice's opening degree
    is_above: bool                  # True if this voice is registrally above the solver's voice
    pre_pitch_levels: tuple[int, ...] | None = None  # the leader's level at its latest attack
                                    # strictly BEFORE each grid onset (HC3, #0023); None = attack-sampled
```

### 2.2a FrozenNeighbour

```python
@dataclass(frozen=True)
class FrozenNeighbour:
    """One frozen neighbour voice in a multi-voice solve context."""
    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    opening_degree: int
    is_above: bool
    pre_pitch_levels: tuple[int, ...] | None = None
    reg_off: int = 0                # diatonic offset into the SOLVED voice's realisation frame (#0059)
```

The same data as `ExistingVoiceGrid` plus `reg_off`. `_find_path` solves one voice
against an ordered tuple of these (§5.10a); an `existing_voice` lifts to a single
`reg_off == 0` neighbour (`_neighbour_from_existing`). Register facts compare
`pitch_levels[t] + reg_off`; pitch-class facts ignore `reg_off`.

### 2.3 GridPosition

```python
@dataclass(frozen=True)
class GridPosition:
    onset: Fraction
    duration: Fraction
    beat_strength: str     # "strong" | "moderate" | "weak"
    is_knot: bool
    knot_pl: int | None    # pinned pitch level if is_knot, else None
    chord_tones: frozenset[int] | None  # diatonic degrees of the active chord; None if unknown
    leading_tone_degree: int | None = None  # a functioning dominant's leading-tone degree here
                                            # (#0046/#0047), rewarded by leading_tone_bonus
```

### 2.4 SolverResult

```python
@dataclass(frozen=True)
class SolverResult:
    degrees: tuple[int, ...]         # one per grid position
    pitch_levels: tuple[int, ...]    # one per grid position
    total_cost: float
    cost_breakdown: tuple[dict[str, float], ...]  # one per grid position (from beat 1 onward)
    priced: int = 0                  # priced texture faults on the path (the pair solve only;
                                     # operator ruling 2026-10-07); 0 is a clean path
```

The data types live in `episode/solver_types_data.py`, `SolverConfig` and its loader in
`episode/solver_types_config.py`; `episode/solver_types.py` re-exports them.

### 2.5 SolverConfig

```python
@dataclass(frozen=True)
class SolverConfig:
    """All tuneable parameters for the solver. Loaded from YAML (A003)."""
    # Step costs (indexed by diatonic step count 0-7+)
    step_costs: tuple[float, ...]        # index 0 = unison, 1 = second, ... 7 = octave
    step_beyond_octave_base: float
    step_beyond_octave_per: float

    # Motion costs
    contrary_bonus: float
    oblique_bonus: float
    similar_penalty: float
    direct_perfect_cost: float

    # Melodic shape
    leap_no_recovery: float
    zigzag_cost: float
    pitch_return_cost: float
    run_penalty_per_step: float
    run_penalty_threshold: int

    # Dissonance
    passing_tone_cost: float
    half_resolved_cost: float
    unresolved_dissonance_cost: float
    suspension_reward: float
    suspension_zone_onset: float  # phrase fraction where the HC1 suspension license opens
    suspension_chain_reward: float  # a suspension whose preparation IS the previous resolution
    accented_passing_cost: float
    unprepared_strong_dissonance: float
    moderate_beat_multiplier: float
    tritone_surcharge: float
    melodic_tritone_penalty: float  # an exposed MELODIC tritone left by leap (#0062/#0063)

    # Spacing (in diatonic steps)
    spacing_critical: int
    spacing_tight: int
    ideal_spacing_low: int
    ideal_spacing_high: int
    spacing_wide: int
    cost_spacing_critical: float
    cost_spacing_tight: float
    cost_spacing_wide: float
    cost_spacing_extreme: float

    # Interval quality
    perfect_on_strong_cost: float
    beat_octave_cost: float       # W4: octave/unison on consecutive beats, a voice moving (5.11a)

    # Chord tone
    non_chord_tone_cost: float
    leading_tone_bonus: float     # a reward for landing on the leading tone in a dominant slot

    # Voice crossing
    voice_crossing_base: float
    voice_crossing_per_step: float
    shared_crossing_cost: float   # pair solve: one player's two hands crossing or in unison (L004, keyboards)
    part_collision_cost: float    # pair solve: a collision between two players
    forbidden_degree_cost: float  # single-line solve: a degree the caller forbids at a position

    # Phrase position
    cadence_bonus: float
    cadence_onset: float          # phrase fraction where cadence shaping begins

    # Contour and figure pulls
    contour_cost_per_step: float
    figure_target_cost: float     # per-step pull toward the selected diminution figure
    anti_planing_pull: float      # per-step pull toward an anti-planing inverted figure (#0095)

    # Solver parameters
    beam_width: int
    max_run: int

    # Hard constraint: max consecutive identical pitches
    max_stasis: int
    # Hard constraint: max spacing (diatonic steps)
    max_spacing: int
```

---

## 3. Default Constants

Translated from Andante's semitone-based tuning to diatonic equivalents.

```yaml
# data/episode/solver_config.yaml
step_costs: [15.0, 0.0, 1.5, 5.0, 8.0, 12.0, 20.0, 25.0]
step_beyond_octave_base: 25.0
step_beyond_octave_per: 5.0

contrary_bonus: -4.0
oblique_bonus: 0.0
similar_penalty: 2.5
direct_perfect_cost: 60.0

leap_no_recovery: 20.0
zigzag_cost: 1.0
pitch_return_cost: 4.0
run_penalty_per_step: 5.0
run_penalty_threshold: 4

passing_tone_cost: 1.0
half_resolved_cost: 15.0
unresolved_dissonance_cost: 50.0
suspension_reward: -18.0
suspension_zone_onset: 0.5
suspension_chain_reward: -12.0
accented_passing_cost: 6.0
unprepared_strong_dissonance: 120.0
moderate_beat_multiplier: 3.0
tritone_surcharge: 80.0
melodic_tritone_penalty: 0.0

spacing_critical: 4
spacing_tight: 6
ideal_spacing_low: 7
ideal_spacing_high: 14
spacing_wide: 16
cost_spacing_critical: 25.0
cost_spacing_tight: 10.0
cost_spacing_wide: 3.0
cost_spacing_extreme: 6.0

perfect_on_strong_cost: 1.5
beat_octave_cost: 90.0
non_chord_tone_cost: 5.0
leading_tone_bonus: 0.0

voice_crossing_base: 15.0
voice_crossing_per_step: 3.0
shared_crossing_cost: 1000000.0
part_collision_cost: 1000000.0
forbidden_degree_cost: 1000000.0

cadence_bonus: -2.5
cadence_onset: 0.65

contour_cost_per_step: 1.5
figure_target_cost: 5.0
anti_planing_pull: 100.0

beam_width: 500
max_run: 6
max_stasis: 1
max_spacing: 21
```

---

## 4. Algorithm

### 4.1 State

Second-order dynamic programming over the last two pitch levels
(`episode/solver_types.py`):

```python
State = tuple[int, int]
# (prev_pl, curr_pl)
```

- `prev_pl`: pitch level at t-1 (gives prev_prev_pl via the
  predecessor state's prev_pl)
- `curr_pl`: pitch level at t

The state keeps the beam affordable: run tracking would multiply it by
`3 * max_run`, so `_find_path` leaves `run_penalty` out of its inner loop (the
function stays, unit-tested, in `solver_costs`). A cost or veto that must see
further back reads the path's history along the backpointers
(`episode/solver_path_history.py`).

The joint pair solve (`solve_episode_pair`) uses
`PairState = tuple[int, int, int, int]`: each voice's two most recent attack
pitch levels, `(leader_pp, leader_pv, follower_pp, follower_pv)`.

### 4.2 Pitch Level Range

The legal pitch levels at each grid position are computed from an
instrument range expressed as `(pl_low, pl_high)` — integers relative
to the opening position. These are precomputed by the caller using
`theory.harmony.compute_diatonic_bounds` and passed to the solver. The
solver widens the range to include every knot's pitch level: the skeleton
is authoritative.

At knot positions, the legal set is exactly `{knot.pitch_level}`.
At free positions, it is `range(pl_low, pl_high + 1)`, narrowed to the
voice's capability compass when the caller threads one (`comp_pl_low`,
`comp_pl_high`, `allowed_pls`; `cap_filter_pls`).

### 4.3 Beat Strength

`classify_beat` (`episode/solver_types_grid.py`) computes it from
`theory.metre.bar_length` and the onset's bar offset. The three levels:

```python
def classify_beat(onset: Fraction, metre: tuple[int, int]) -> str:
    bl: Fraction = bar_length(metre=metre)
    bar_offset: Fraction = onset % bl
    if bar_offset == Fraction(0) or bar_offset == bl / 2:
        return "strong"
    beat_unit: Fraction = Fraction(1, metre[1])
    if bar_offset % beat_unit == Fraction(0):
        return "moderate"
    return "weak"
```

### 4.4 Forward Pass

1. **Build grid**: convert the rhythm grid + knots + existing voice
   into a list of `GridPosition` objects with beat strength classified.

2. **Beat 0**: seed. Must be a knot. Initial state:
   `(knot_pl, knot_pl)` with cost 0 (a `soft_first_window` also seeds each
   chord-tone level within the window, at `soft_last_pull` per step of
   distance from the knot).

3. **Beat 1**: for each legal pl, compute `transition_cost` from
   the seed. `prev_prev_pl` is None, so leap recovery and zigzag
   are skipped.

4. **Beats 2..N-1**: for each legal pl at beat t, for each surviving
   state at beat t-1, compute `transition_cost` with full second-order
   awareness (prev_prev_pl from predecessor's prev_pl). Accumulate
   cost. Store (state → cumulative_cost) and (state → predecessor).

5. **Beam prune**: after each beat, keep only the top
   `config.beam_width` states by cumulative cost.

6. **Termination**: find the lowest-cost state at beat N-1 whose
   curr_pl matches the final knot's pitch level (`final_pl` when given;
   a soft last knot sets no target), else the lowest-cost state outright.
   Backtrack to recover the full path.

### 4.5 Infeasible Solve

The hard constraints always apply (L030). If they block every transition
at some beat, `solve_episode_voice` returns None and the caller rejects the
repetition at source (or retries with a lighter transform); the solver
never relaxes a hard constraint to manufacture a path. A caller that passes
`infeasible_out` receives one `SolveDeath` describing the column where the
search emptied (§6.1).

### 4.6 Contour Targets

Precomputed per beat using piecewise-linear interpolation. The caller
provides optional `contour_start`, `contour_apex`, `contour_apex_pos`,
`contour_end` (all in pitch-level offsets from the midpoint of the
legal range). Default: rise to +4 at position 0.65, return to 0.

---

## 5. Cost Function

### 5.1 Hard Constraints

Return infinity and short-circuit.

```python
def hard_constraint_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_degree: int,
    curr_degree: int,
    leader_prev_degree: int,
    leader_curr_degree: int,
    config: SolverConfig,
) -> tuple[float, str]:
```

| ID | Name | Condition |
|---|---|---|
| HC1 | Anti-stasis | any `prev_pl == curr_pl` repeat — EXCEPT under the suspension license below, and EXCEPT a re-strike the skeleton pins (below) |
| HC2 | Spacing ceiling | `abs(curr_pl - leader_curr_pl) > config.max_spacing`. In a multi-neighbour solve this is measured against the ADJACENT neighbour only (§5.10a), never folded over every frozen voice. |
| HC3 | Parallel perfects | Both voices move, same perfect interval class at t-1 and t. The leader's t-1 vertical is read at the common offset just BEFORE this voice's attack (`ExistingVoiceGrid.pre_pitch_levels`) when supplied, not its attack-sampled value, so a leader move landing during this voice's sustain — a figure or neighbour the attack-sampled resample collapses — is still seen (#0023 realised-parallel leak). Falls back to the attack-sampled previous when `pre_pitch_levels` is None. |
| HC6 | Similar-motion leaps | Both voices leap >= third (step >= 2) in same direction into perfect consonance |

**HC7 is retired** (W4, 2026-09-23; `docs/Tier4_Specs/fingerprints_w4_octaves.md` §4.1). It was
"strong-beat parallels" -- the same perfect interval on two strong/moderate beats one weak beat
apart -- a hard, degree-domain veto reachable only from `transition_cost`, which no production
module calls, and it compared the leader's t-1 degree where it meant t-2. Its replacement is a
PRICE, never a veto: the octave/unison on consecutive beats with a voice moving,
`beat_octave_cost`, charged by the joint pair solve (§5.11a). With it went the
`_transition_hard_veto` parameters only it read (`prev_beat_strength`,
`prev_prev_beat_strength`, `opening_degree`) and `transition_cost`'s `prev_prev_beat_strength`.

Returns `(INF, rule_name)` if violated, `(0.0, "")` otherwise.
`hard_constraint_cost` (the context-free primitive) keeps HC1 strict;
the license lives in `transition_cost` and the DP fast path, which
have beat and leader context. The pinned-re-strike exemption lives only
in the two DP loops (`_find_path`, `solve_episode_pair`), which have the
grid; `hard_constraint_cost` and `transition_cost` see no knots and stay
strict.

**A re-strike the skeleton pins (#0377).** Grid position i is PINNED when
it and position i-1 are both knots pinned HARD to the same pitch level —
hard meaning the caller did not soften the knot (the solo solve's soft
last knot; a pair voice's `knot_window` / `knot_soft_last` knots), so the
voice's candidate set there is the single skeleton level
(`episode/solver_pinning.pinned_restrike_mask`, one mask per voice per
solve, the softened indices read off the same expression that builds the
candidates). At a pinned position the anti-stasis tests do not fire: the
solo HC1, the pair solve's leader repeat, and the follower's license test.
Every state arriving there already sounds the level and the level is the
only candidate, so the veto could only refuse what the subject itself
states — and a re-strike on a note shorter than an eighth is not separable
by any rhythm transform (every diminish carries `min_input_duration` 1/8
or 1/4). A free position or a softened knot keeps both vetoes in full: the
voice has alternatives there, so a repeat is a choice. Because a
hard-pinned re-strike empties its column unconditionally, the exemption
fires only inside a solve that would otherwise return None — no line that
realises without it changes.

**Suspension license (v1.1 item 1; v1.2 Phase R item 7 adds the
zone gate and the chain reward).** HC1 made suspension preparation
structurally impossible, leaving the long-standing
`suspension_reward` in solver_config.yaml dead. A repeat
`prev_pl == curr_pl` is now admitted ONLY when all hold:
- a leader voice exists and the landing position is a strong beat;
- the phrase position is at or past `suspension_zone_onset` (the
  pre-cadential zone — the v1.1 license fired anywhere, which is
  where the out-of-character mid-phrase syncopation came from);
- the landing interval against the leader is dissonant (degree class
  outside CONSONANT_INTERVAL_CLASSES, or a tritone pair);
- the previous transition was not itself a repeat (one preparation,
  never two).

A licensed repeat whose preparation IS the previous resolution
(`prev_prev_pl == prev_pl + 1` — prev reached by step down) is a
chain link (the 7-6 sequence shape) and earns
`suspension_chain_reward` on top of the departure-evaluation's
`suspension_reward`, so consecutive strong-beat suspensions beat
scattered singles.

After a licensed repeat the only legal next move is `prev_pl - 1`
(rule `suspension_resolution`; R015: suspensions resolve downward by
step, no exception). A repeat the skeleton PINNED (above) was admitted
by the pin, not the license, prepares no suspension, and is not followed
by this rule: the move after it is free (#0377 — without this a subject
pinning three equal notes still refuses, one column later). The renderer
notates the licensed pair as a tie (`theory.harmony_realise.tie_suspensions`
merges contiguous equal-pitch pairs whose second note attacks on a strong
beat), so the tie license is pre-cadentially restricted by construction.
Under HC1 those are the licensed shapes plus one more: a pinned re-strike
whose second note attacks on a strong beat is merged the same way, so the
subject's re-articulation engraves as a held note there.

### 5.2 Step Cost

```python
def step_cost(
    prev_pl: int,
    curr_pl: int,
    config: SolverConfig,
) -> float:
```

`step = abs(curr_pl - prev_pl)`. If step <= 7, return
`config.step_costs[step]`. Otherwise return
`config.step_beyond_octave_base + config.step_beyond_octave_per * (step - 7)`.

### 5.3 Motion Cost

```python
def motion_cost(
    prev_follower_pl: int,
    curr_follower_pl: int,
    prev_leader_pl: int,
    curr_leader_pl: int,
    config: SolverConfig,
) -> float:
```

`f_dir = curr_follower_pl - prev_follower_pl`
`l_dir = curr_leader_pl - prev_leader_pl`

If `f_dir * l_dir < 0`: contrary → `config.contrary_bonus`.
If `f_dir == 0 or l_dir == 0`: oblique → `config.oblique_bonus`.
Otherwise: similar → `config.similar_penalty`.

### 5.4 Direct Perfect Cost

```python
def direct_perfect_cost(
    prev_follower_pl: int,
    curr_follower_pl: int,
    prev_leader_pl: int,
    curr_leader_pl: int,
    curr_follower_degree: int,
    curr_leader_degree: int,
    config: SolverConfig,
) -> float:
```

If either voice doesn't move, return 0.0. If motion is contrary,
return 0.0. If similar motion and the arrival interval
`(curr_follower_degree - curr_leader_degree) % 7` is in
`PERFECT_INTERVAL_CLASSES`, return `config.direct_perfect_cost`.
Otherwise 0.0.

### 5.5 Leap Recovery Cost

```python
def leap_recovery_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    config: SolverConfig,
) -> float:
```

If `prev_prev_pl is None`, return 0.0. Compute
`prev_step = abs(prev_pl - prev_prev_pl)`. If `prev_step < 2`,
return 0.0 (not a leap). Check: `curr_step == 1` and direction
reversed. If yes, 0.0 (recovered). Otherwise
`config.leap_no_recovery`.

### 5.6 Zigzag Cost

```python
def zigzag_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    config: SolverConfig,
) -> float:
```

If `prev_prev_pl is None`, return 0.0. Both intervals must be
exactly 1 step. Both must have nonzero direction. Directions must
be opposite. If all true, return `config.zigzag_cost`. Otherwise
0.0.

### 5.7 Pitch Return Cost

```python
def pitch_return_cost(
    prev_prev_pl: int | None,
    curr_pl: int,
    config: SolverConfig,
) -> float:
```

If `prev_prev_pl is not None and curr_pl == prev_prev_pl`, return
`config.pitch_return_cost`. Otherwise 0.0.

### 5.8 Run Penalty

```python
def run_penalty(
    run_count: int,
    config: SolverConfig,
) -> float:
```

If `run_count > config.run_penalty_threshold`, return
`config.run_penalty_per_step * (run_count - config.run_penalty_threshold)`.
Otherwise 0.0. `transition_cost` charges it; the DP (`_find_path`) keeps
its two-level state and leaves it out (§4.1).

### 5.9 Dissonance Cost

Assessed **at departure** — when we know both approach and departure.

```python
def dissonance_at_departure(
    follower_degree: int,
    leader_degree: int,
    beat_strength: str,
    approach_pl: int | None,
    departure_pl: int,
    follower_pl: int,
    leader_pl: int,
    mode: str,
    config: SolverConfig,
) -> float:
```

Compute `interval = (follower_degree - leader_degree) % 7`.

First, check tritone: if `{follower_degree, leader_degree}` is in
the tritone pairs for the current mode, the interval is treated as
dissonant regardless of `CONSONANT_INTERVAL_CLASSES`. Skip the
consonance early-return and proceed to the dissonance classification
below. Add `config.tritone_surcharge` to whatever cost is computed.

If not a tritone, and the interval is consonant (in
`CONSONANT_INTERVAL_CLASSES`), return 0.0.

**Strong beat:**

1. Suspension: approach_pl is not None AND approach_pl == follower_pl
   (held) AND departure goes down by step
   (`departure_pl == follower_pl - 1`). Return
   `config.suspension_reward + tritone`.

2. Accented passing tone: approach by step AND departure by step
   AND same direction. Return
   `config.accented_passing_cost + tritone`.

3. Otherwise: `config.unprepared_strong_dissonance + tritone`.

**Moderate beat:** weak-beat cost × `config.moderate_beat_multiplier`.

**Weak beat:**

- Step approach AND step departure: `config.passing_tone_cost`.
- One of approach/departure by step: `config.half_resolved_cost`.
- Neither: `config.unresolved_dissonance_cost`.

Add tritone surcharge to the result.

"Step" means `abs(pl_diff) == 1`.

### 5.10 Spacing Cost

```python
def spacing_cost(
    follower_pl: int,
    leader_pl: int,
    config: SolverConfig,
) -> float:
```

`distance = abs(follower_pl - leader_pl)`.

Graduated ramp identical in structure to Andante, with diatonic
thresholds from config (they are DIATONIC STEPS, not semitones: ideal
7-14 is one to two octaves, and `max_spacing` 21 is three):

- Below critical: `cost_spacing_critical * (critical - distance) + cost_spacing_tight * (tight - critical)`
- Below tight: `cost_spacing_tight * (tight - distance)`
- Below ideal_low: `2.0 * (ideal_low - distance)`
- In ideal zone: 0.0
- Above ideal_high, below wide: `cost_spacing_wide * (distance - ideal_high)`
- Above wide: above cost + `cost_spacing_extreme * (distance - wide)`

### 5.10a Which neighbour a REGISTER fact is measured against

`_find_path` solves one voice against an ordered tuple of
`FrozenNeighbour`s. The PITCH-CLASS facts — dissonance, parallel
perfects, similar-motion leaps into a perfect, direct perfects,
interval quality, motion — fold over EVERY neighbour: a clash is a
clash however many voices lie between the two that make it.

The three REGISTER facts do not. `spacing_cost` (§5.10), the HC2
spacing ceiling (§5.1) and `voice_crossing_cost` (§5.13) are measured
against the ADJACENT neighbours only, chosen per grid position by
`solver_adjacency.adjacent_neighbours`: among the neighbours flagged
`is_above` the one whose REALISED level (`pitch_levels[t] + reg_off`)
is lowest, among those flagged below it the highest. Adjacency is read
from the realised levels, so a neighbour pair that crosses — the
inverted canons — changes which of them is adjacent exactly where it
crosses; a tie takes the earlier tuple position, so the choice is
deterministic.

The reason is that a spacing width is a fact about the gap a voice
stands IN. Folding it charged a voice for gaps on the far side of its
neighbour, and summed two wells whose minimum is a point rather than
leaving the one octave-wide free band the adjacent voice gives; the
ceiling, folded, bounded a bass by `max_spacing` less the span of the
pair above it. Measured on the accompanied canon's free bass, the
non-adjacent voice was charging 28-53 % of the spacing cost the path
paid (`canon_engine.md` §11.10).

A one-neighbour context (the two-voice follower, and every
`existing_voice` call lifted by `_neighbour_from_existing`) is
trivially adjacent, and a middle voice between one neighbour above and
one below has both adjacent — so both are byte-identical to the
uniform fold. Only a voice with two or more neighbours on the SAME
side is affected.

**Fixtures:** `CheckAdjacentNeighbourSelection` (the selection rule,
including the crossing and tie cases) and
`CheckRegisterFactsUseTheAdjacentNeighbourOnly` (two neighbours above a
tenth apart: the far one charges no spacing and vetoes no ceiling; one
neighbour on each side keeps both charged) in
`tests/episode_solver_test.py`.

### 5.11 Interval Quality Cost

```python
def interval_quality_cost(
    follower_degree: int,
    leader_degree: int,
    beat_strength: str,
    config: SolverConfig,
) -> float:
```

On strong beats only. If `(follower_degree - leader_degree) % 7` is
in `PERFECT_INTERVAL_CLASSES`, return `config.perfect_on_strong_cost`.
Otherwise 0.0. This favours imperfect consonances (thirds, sixths)
over perfect ones (unisons, fifths) on strong beats.

### 5.11a Beat Octave Cost (W4, the joint pair solve only)

```python
# episode/solver_costs_beat.py
def beat_octave_term(
    *,
    metre: tuple[int, int],
    onsets: list[Fraction],        # the pair solve's merged grid, absolute from bar 1's downbeat
    p: int,                        # the merged position being entered
    end: Fraction,                 # the solve's end: where the last merged position stops sounding
    state: PairState,              # the state extended, at merged position p - 1
    pred_map: list[dict[PairState, PairState | None]],   # the DP's backpointers, 0..p-1
    leader_pl: int,
    follower_pl: int,
    leader_degrees: dict[int, int],
    follower_degrees: dict[int, int],
    config: SolverConfig,
) -> float:
```

Returns `config.beat_octave_cost` (90.0: above a hidden octave's `direct_perfect_cost` 60.0,
below an unprepared strong dissonance's 120.0) when all of these hold, else 0.0 -- the guards run
in this order, cheapest first:

1. the current vertical is the octave/unison DEGREE class, `(follower - leader) % 7 == 0`;
2. a BEAT falls inside position p's span `[onsets[p], next)`, where `next` is `onsets[p + 1]` or,
   at the last position, `end`: the priced beat is the first one at or after `onsets[p]`,
   `ceil(onsets[p] / beat_length(metre)) * beat_length(metre)` -- the checker's one beat model,
   every beat, never `classify_beat`'s strong ones alone, and attacked OR sustained across (the
   checker's sounding walk reads a beat both voices hold through). Later beats in the same span
   sound the same state and are `held` against it, so each beat is priced at exactly one
   position;
3. the previous beat, one `beat_length(metre)` before the priced beat, lies inside the solve (at
   or after `onsets[0]`);
4. the state sounding at that previous beat -- read back along `pred_map` from `state`, since
   passing notes may lie between the beats -- is also the octave/unison class;
5. at least one voice's PITCH LEVEL differs between the two beats (degrees wrap every 7, so an
   octave leap against a held note is motion).

`solve_episode_pair` folds it into the perfect-on-strong statement, `c += (perfect_on_strong_cost
if strong and perfect else 0.0) + beat_octave_term(...)`, so the surface is byte-identical wherever
the term is 0.0. The class is the checker's `beat_octaves` warning
(`checker.piece_checker_beat_octaves`), which judges it on MIDI; the solver judges it on diatonic
degrees before `spell_line`, so a raised 6th/7th can make the two disagree. The backpointer read
is NON-MARKOV -- it prices the best path INTO `state`, not every path that reaches it; carrying
the last beat's pitches in the state was rejected because it multiplies the state space under the
fixed 500-state beam. Consistent, not optimal: the chain read is the one the backtrack
reconstructs, so a returned path's cost is exact; but when a voice attacks twice or more after the
previous beat, its pitch there is no longer in the state key, histories with different
previous-beat verticals merge at `state`, and an unpriced twin can be discarded before the price
is seen -- the same class of approximation as the 500-state beam. `solve_episode_pair` passes
`end` as the earlier of the two voices' last note ends, read off the grids' own durations.
`_find_path` (the single-voice path) is NOT priced: in episodes its pairwise
block never runs, and elsewhere (the canon's free bass, its one production caller since the dances'
dead development bass was deleted at the N-voice parts core's K11) pricing it awaits the operator's word.

### 5.12 Chord Tone Cost

```python
def chord_tone_cost(
    follower_degree: int,
    chord_tones: frozenset[int] | None,
    beat_strength: str,
    config: SolverConfig,
) -> float:
```

On strong beats only. If `chord_tones` is None, return 0.0. If
`follower_degree in chord_tones`, return 0.0. Otherwise
`config.non_chord_tone_cost`.

### 5.13 Voice Crossing Cost

```python
def voice_crossing_cost(
    follower_pl: int,
    leader_pl: int,
    is_above: bool,
    config: SolverConfig,
) -> float:
```

If `is_above` (leader is above follower) and `follower_pl > leader_pl`:
crossing. Depth = `follower_pl - leader_pl`. Return
`config.voice_crossing_base + config.voice_crossing_per_step * depth`.

If `not is_above` and `follower_pl < leader_pl`: crossing.
Depth = `leader_pl - follower_pl`. Same formula.

Otherwise 0.0.

### 5.14 Phrase Position Cost

```python
def phrase_position_cost(
    curr_pl: int,
    target_pl: int,
    phrase_position: float,
    config: SolverConfig,
) -> float:
```

If `phrase_position < config.cadence_onset`, return 0.0. Otherwise,
if `abs(curr_pl - target_pl) <= 2`, return
`config.cadence_bonus * phrase_position`. Otherwise 0.0.

### 5.15 Contour Cost

```python
def contour_cost(
    curr_pl: int,
    contour_target_pl: int,
    config: SolverConfig,
) -> float:
```

`distance = abs(curr_pl - contour_target_pl)`. Return
`config.contour_cost_per_step * distance`.

### 5.16 Transition Cost (composite)

```python
def transition_cost(
    prev_prev_pl: int | None,
    prev_pl: int,
    curr_pl: int,
    leader_prev_pl: int,
    leader_curr_pl: int,
    prev_beat_strength: str,
    curr_beat_strength: str,
    run_count: int,
    phrase_position: float,
    target_pl: int,
    contour_target_pl: int,
    chord_tones: frozenset[int] | None,
    mode: str,
    opening_degree: int,
    leader_opening_degree: int,
    config: SolverConfig,
    has_leader: bool = True,
    is_above: bool = False,
) -> tuple[float, dict[str, float]]:
```

(`prev_prev_beat_strength` was removed 2026-09-23 with HC7, the only rule that read it; §5.1.)

(The former `hard_constraints: bool` toggle was removed 2026-08-21, L030: the
hard constraints always apply; there is no hard-blocks-off relaxation mode.)

Derives degrees from pitch levels:
```python
curr_degree = ((opening_degree - 1 + curr_pl) % 7) + 1
prev_degree = ((opening_degree - 1 + prev_pl) % 7) + 1
leader_curr_degree = ((leader_opening_degree - 1 + leader_curr_pl) % 7) + 1
leader_prev_degree = ((leader_opening_degree - 1 + leader_prev_pl) % 7) + 1
```

Calls each sub-cost, sums, returns `(total, breakdown_dict)`.

Hard constraints checked first. If any returns INF, short-circuit.

Dissonance is assessed **at departure**: evaluate the prev_pl note's
dissonance now that we know its departure (curr_pl). Approach is
prev_prev_pl.

---

## 6. Public API

### 6.1 solve_episode_voice

```python
def solve_episode_voice(
    rhythm_grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    existing_voice: ExistingVoiceGrid | None,
    pl_low: int,
    pl_high: int,
    opening_degree: int,
    metre: tuple[int, int],
    mode: str,
    chord_tones_per_beat: list[frozenset[int]] | None = None,
    phrase_position_start: float = 0.0,
    phrase_position_end: float = 1.0,
    final_pl: int | None = None,
    contour_apex: int = 4,
    contour_apex_pos: float = 0.65,
    config: SolverConfig | None = None,
    # ... further keyword parameters, listed below
) -> SolverResult | None:
    """Find the optimal diatonic path through the rhythm grid.

    Args:
        rhythm_grid: list of (onset, duration) pairs in whole-note units.
        knots: structural tones the path must pass through. Must include
            at least the first and last grid position.
        existing_voice: the other voice (if composing the follower).
            None when composing the leader with no other voice yet.
        pl_low, pl_high: legal pitch-level range (from
            compute_diatonic_bounds).
        opening_degree: the voice's degree at pl=0.
        metre: (numerator, denominator).
        mode: "major" or "minor".
        chord_tones_per_beat: optional chord context per grid position.
        phrase_position_start/end: range [0,1] for this voice within the
            episode. Allows sub-phrase position when rendering one
            repetition of a multi-repetition episode.
        final_pl: required pitch level at the last grid position. If None,
            uses the last knot's pl.
        contour_apex: peak pitch-level offset for contour shaping.
        contour_apex_pos: phrase fraction where apex sits.
        config: solver configuration. If None, load default from YAML.

    Returns:
        SolverResult with one degree and pitch_level per grid position,
        or None when the hard constraints block every path (§4.5).
    """
```

The full signature (`src/episode/solver_path.py`) adds, in order:
`leading_tone_per_beat` and `figure_targets` (both between `chord_tones_per_beat` and
`phrase_position_start`), then after `config`: `frozen_neighbours` (§5.10a; mutually
exclusive with `existing_voice`), `soft_first_window`, `soft_last_window`, `soft_last_pull`,
`oriented_intervals`, `cadence_strong_consonance`, `anti_planing_targets` (#0095),
`comp_pl_low`, `comp_pl_high`, `allowed_pls` (the capability compass, §4.2),
`infeasible_out`, `forbid_figure_loops`, `history_gate`, `hard_chord_tones`, `free_repeats`,
`forbidden_degrees` (priced by `forbidden_degree_cost`, never filtered) and `beat_octaves`.
The function's docstring documents each. One of them is diagnostic only: `infeasible_out: list[SolveDeath] | None = None`. When the solve returns
None, a caller that passed the list receives one `SolveDeath` (`episode.solver_infeasibility`) for
the column where the search emptied: its onset and beat, the candidates there, the pitch levels the
surviving states sounded, and how many transitions each hard constraint vetoed (a transition counts
against the first veto that fires). `solve_episode_pair` takes the same parameter and reports both
voices. Nothing reads the counts back, so a solve realises the same path with or without the list
(#0377); the episode renderer puts the report on its L030 rejection.

### 6.2 load_solver_config

```python
def load_solver_config(
    path: Path | None = None,
) -> SolverConfig:
    """Load solver config from YAML. Default: data/episode/solver_config.yaml."""
```

---

## 7. Internal Functions (private)

### 7.1 build_grid

```python
def _build_grid(
    rhythm_grid: list[tuple[Fraction, Fraction]],
    knots: list[EpisodeKnot],
    metre: tuple[int, int],
    chord_tones_per_beat: list[frozenset[int]] | None,
    leading_tone_per_beat: list[int | None] | None = None,
) -> list[GridPosition]:
```

For each (onset, duration) in rhythm_grid:

1. Classify beat strength.
2. Check if onset matches any knot's onset (within Fraction tolerance).
3. Build GridPosition.

Asserts: knots[0].onset == rhythm_grid[0][0].
Asserts: knots[-1].onset == rhythm_grid[-1][0].

### 7.2 compute_contour_targets

```python
def _compute_contour_targets(
    grid: list[GridPosition],
    pl_low: int,
    pl_high: int,
    contour_apex: int,
    contour_apex_pos: float,
) -> list[int]:
```

Piecewise-linear interpolation: start at midpoint, rise to
`midpoint + contour_apex` at `contour_apex_pos`, return to midpoint.
Clamp to `[pl_low, pl_high]`.

### 7.3 find_path

The core DP loop as described in §4.

### 7.4 beam_prune

Keep top `config.beam_width` states by cost, discard rest in-place.

---

## 8. Constraints on Callers

1. `rhythm_grid` must have at least 2 positions.
2. `knots` must have at least 2 entries (first and last grid position).
3. Knot onsets must be in strictly increasing order.
4. Every knot onset must correspond exactly to a rhythm_grid onset.
5. `knots[0].onset == rhythm_grid[0][0]`.
6. `knots[-1].onset == rhythm_grid[-1][0]`.
7. `existing_voice`, if provided, must have exactly `len(rhythm_grid)`
   entries.
8. `chord_tones_per_beat`, if provided, must have exactly
   `len(rhythm_grid)` entries.
9. `pl_low <= 0 <= pl_high` (the opening position must be reachable).

All enforced by assertions at entry to `solve_episode_voice`. A knot whose
pitch level lies outside `[pl_low, pl_high]` widens the range to include it
(the skeleton is authoritative, §4.2).

---

## 9. Tests

The tests below live in `tests/episode_solver_test.py`, as `check_*` methods
grouped in `Check*` classes (`CheckStepCost`, `CheckHardConstraints`,
`CheckSolverIntegration`, `CheckEdgeCases`, ...). Tests use small grids
(4-12 positions) for determinism and speed, deterministic inputs and
diatonic values throughout. The file carries further classes beyond this
section (the suspension zone and chain, the leading-tone bonus, the pair
solve, the frozen multi-voice context, adjacency; §5.10a).

### 9.1 Cost Function Unit Tests

#### `check_step_cost_values`

Assert specific costs for step sizes 0-8:
```python
cfg = load_solver_config()
assert step_cost(prev_pl=0, curr_pl=0, config=cfg) == 15.0    # unison
assert step_cost(prev_pl=0, curr_pl=1, config=cfg) == 0.0     # second
assert step_cost(prev_pl=0, curr_pl=-1, config=cfg) == 0.0    # second down
assert step_cost(prev_pl=0, curr_pl=2, config=cfg) == 1.5     # third
assert step_cost(prev_pl=0, curr_pl=3, config=cfg) == 5.0     # fourth
assert step_cost(prev_pl=0, curr_pl=7, config=cfg) == 25.0    # octave
assert step_cost(prev_pl=0, curr_pl=8, config=cfg) == 30.0    # beyond
```

#### `check_motion_cost_contrary`

```python
cfg = load_solver_config()
# Follower goes up, leader goes down: contrary
assert motion_cost(0, 2, 0, -1, cfg) == cfg.contrary_bonus
```

#### `check_motion_cost_similar`

```python
# Both go up: similar
assert motion_cost(0, 2, 0, 3, cfg) == cfg.similar_penalty
```

#### `check_motion_cost_oblique`

```python
# Follower moves, leader holds
assert motion_cost(0, 2, 5, 5, cfg) == cfg.oblique_bonus
# Both hold
assert motion_cost(3, 3, 5, 5, cfg) == cfg.oblique_bonus
```

#### `check_direct_perfect_similar_into_fifth`

```python
cfg = load_solver_config()
# Follower opening_degree=1: pl=0 → degree 1, pl=2 → degree 3.
# Leader opening_degree=4: pl=-3 → degree 4, pl=-2 → degree 5.
# Both move upward (similar motion).
# Arrival interval: (3 - 5) % 7 = 5 (sixth). NOT perfect. No penalty.
#
# For a penalised case: follower degree 5, leader degree 1.
# Interval (5 - 1) % 7 = 4 (fifth). Perfect.
# Follower opening_degree=1: pl=4 → degree 5, prev pl=3 → degree 4.
# Leader opening_degree=1: pl=0 → degree 1, prev pl=-1 → degree 7.
# Both ascend. Similar motion into perfect fifth.
cost = direct_perfect_cost(
    prev_follower_pl=3, curr_follower_pl=4,
    prev_leader_pl=-1, curr_leader_pl=0,
    curr_follower_degree=5, curr_leader_degree=1,
    config=cfg,
)
assert cost == cfg.direct_perfect_cost
```

#### `check_direct_perfect_contrary_into_fifth`

```python
# Contrary motion into fifth: no penalty.
cost = direct_perfect_cost(
    prev_follower_pl=0, curr_follower_pl=2,
    prev_leader_pl=0, curr_leader_pl=-1,
    curr_follower_degree=3, curr_leader_degree=5,
    config=cfg,
)
assert cost == 0.0
```

#### `check_dissonance_passing_tone_weak_beat`

```python
cfg = load_solver_config()
# degree 2 against degree 1: interval = 1, dissonant.
# approach by step (pl 0→1), departure by step (pl 1→2). Weak beat.
cost = dissonance_at_departure(
    follower_degree=2, leader_degree=1,
    beat_strength="weak",
    approach_pl=0, departure_pl=2, follower_pl=1,
    leader_pl=-7, mode="major", config=cfg,
)
assert cost == cfg.passing_tone_cost
```

#### `check_dissonance_suspension_reward`

```python
# Held note on strong beat, resolves down by step.
# degree 6 against degree 5: interval = 1, dissonant.
# approach_pl == follower_pl (held). departure_pl = follower_pl - 1.
cost = dissonance_at_departure(
    follower_degree=6, leader_degree=5,
    beat_strength="strong",
    approach_pl=4, departure_pl=3, follower_pl=4,
    leader_pl=-3, mode="major", config=cfg,
)
assert cost == cfg.suspension_reward  # negative = reward
```

#### `check_dissonance_unprepared_strong`

```python
# Dissonant on strong beat, not prepared, not passing.
cost = dissonance_at_departure(
    follower_degree=6, leader_degree=5,
    beat_strength="strong",
    approach_pl=2, departure_pl=6, follower_pl=4,
    leader_pl=-3, mode="major", config=cfg,
)
assert cost == cfg.unprepared_strong_dissonance
```

#### `check_tritone_surcharge`

```python
cfg = load_solver_config()
# Degrees 4 and 7 in major form a tritone (augmented fourth).
# Generic interval class: (4 - 7) % 7 = 4, nominally consonant (fifth).
# But {4, 7} is in TRITONE_PAIRS_MAJOR, so the dissonance function
# must override consonance and apply the tritone surcharge.
cost = dissonance_at_departure(
    follower_degree=4, leader_degree=7,
    beat_strength="weak",
    approach_pl=2, departure_pl=4, follower_pl=3,
    leader_pl=-4, mode="major", config=cfg,
)
assert cost >= cfg.tritone_surcharge
```

#### `check_spacing_ideal_zone`

```python
cfg = load_solver_config()
# 10 diatonic steps apart: in ideal zone [7, 14]
assert spacing_cost(follower_pl=0, leader_pl=-10, config=cfg) == 0.0
```

#### `check_spacing_too_close`

```python
# 3 diatonic steps: below critical (4)
cost = spacing_cost(follower_pl=0, leader_pl=-3, config=cfg)
assert cost > 0
```

#### `check_voice_crossing_penalised`

```python
cfg = load_solver_config()
# Leader is above (is_above=True), follower at pl=5, leader at pl=3.
# Follower is above leader: crossing by 2 steps.
cost = voice_crossing_cost(
    follower_pl=5, leader_pl=3, is_above=True, config=cfg,
)
assert cost == cfg.voice_crossing_base + cfg.voice_crossing_per_step * 2
```

#### `check_voice_crossing_no_crossing`

```python
# Leader above, follower below: no crossing.
cost = voice_crossing_cost(
    follower_pl=0, leader_pl=5, is_above=True, config=cfg,
)
assert cost == 0.0
```

#### `check_leap_recovery_after_third`

```python
cfg = load_solver_config()
# Leap of a third (2 steps), then step in opposite direction: recovered.
assert leap_recovery_cost(prev_prev_pl=0, prev_pl=2, curr_pl=1, config=cfg) == 0.0
# Leap of a third, then continue same direction: not recovered.
assert leap_recovery_cost(prev_prev_pl=0, prev_pl=2, curr_pl=3, config=cfg) == cfg.leap_no_recovery
```

#### `check_zigzag_detection`

```python
cfg = load_solver_config()
# Step up then step down (1, -1): zigzag.
assert zigzag_cost(prev_prev_pl=0, prev_pl=1, curr_pl=0, config=cfg) == cfg.zigzag_cost
# Step up then third down: not zigzag (second interval > 1).
assert zigzag_cost(prev_prev_pl=0, prev_pl=1, curr_pl=-1, config=cfg) == 0.0
```

#### `check_run_penalty_under_threshold`

```python
cfg = load_solver_config()
assert run_penalty(run_count=3, config=cfg) == 0.0
assert run_penalty(run_count=4, config=cfg) == 0.0
```

#### `check_run_penalty_over_threshold`

```python
assert run_penalty(run_count=5, config=cfg) == cfg.run_penalty_per_step * 1
assert run_penalty(run_count=6, config=cfg) == cfg.run_penalty_per_step * 2
```

#### `check_chord_tone_on_strong_beat`

```python
cfg = load_solver_config()
# Degree 1 is a chord tone of I = {1, 3, 5}. No cost.
assert chord_tone_cost(1, frozenset({1, 3, 5}), "strong", cfg) == 0.0
# Degree 2 is not a chord tone. Penalised.
assert chord_tone_cost(2, frozenset({1, 3, 5}), "strong", cfg) == cfg.non_chord_tone_cost
# Weak beat: no cost regardless.
assert chord_tone_cost(2, frozenset({1, 3, 5}), "weak", cfg) == 0.0
```

### 9.2 Hard Constraint Tests

#### `check_hc1_stasis_blocks`

```python
# Three identical pitch levels → INF
cost, rule = hard_constraint_cost(
    prev_prev_pl=5, prev_pl=5, curr_pl=5,
    leader_prev_pl=0, leader_curr_pl=0,
    prev_degree=6, curr_degree=6,
    leader_prev_degree=1, leader_curr_degree=1,
    config=cfg,
)
assert cost == float("inf")
assert "stasis" in rule
```

#### `check_hc1_single_repeat_blocked`

```python
# HC1 as built: ANY immediate repeat is stasis, not only three in a row.
# prev_prev_pl stays in the signature for context; HC1 does not read it.
cost, rule = hard_constraint_cost(
    prev_prev_pl=4, prev_pl=5, curr_pl=5,
    leader_prev_pl=0, leader_curr_pl=0,
    prev_degree=6, curr_degree=6,
    leader_prev_degree=1, leader_curr_degree=1,
    config=cfg,
)
assert cost == float("inf")
assert "stasis" in rule
```

#### `check_hc3_parallel_fifths_blocked`

```python
# Setup: follower opening_degree=1, leader opening_degree=1.
# Follower: prev_pl=0 (degree 1) → curr_pl=1 (degree 2). Moves up.
# Leader: prev_pl=-4 (degree 4) → curr_pl=-3 (degree 5). Moves up.
# Interval at t-1: (1 - 4) % 7 = 4 (fifth).
# Interval at t:   (2 - 5) % 7 = 4 (fifth).
# Same perfect interval class, both move, same direction → parallel fifth.
cost, rule = hard_constraint_cost(
    prev_prev_pl=None, prev_pl=0, curr_pl=1,
    leader_prev_pl=-4, leader_curr_pl=-3,
    prev_degree=1, curr_degree=2,
    leader_prev_degree=4, leader_curr_degree=5,
    config=cfg,
)
assert cost == float("inf")
assert "parallel" in rule
```

#### `check_hc3_contrary_into_fifth_allowed`

```python
# Follower: prev_pl=0 (degree 1) → curr_pl=1 (degree 2). Moves up.
# Leader: prev_pl=-3 (degree 5) → curr_pl=-4 (degree 4). Moves down.
# Interval at t-1: (1 - 5) % 7 = 3. Not perfect.
# Interval at t:   (2 - 4) % 7 = 5 (sixth). Not perfect.
# Different interval classes, contrary motion → allowed.
cost, rule = hard_constraint_cost(
    prev_prev_pl=None, prev_pl=0, curr_pl=1,
    leader_prev_pl=-3, leader_curr_pl=-4,
    prev_degree=1, curr_degree=2,
    leader_prev_degree=5, leader_curr_degree=4,
    config=cfg,
)
assert cost == 0.0
```

### 9.3 Solver Integration Tests

#### `check_solve_all_knots_returns_knots`

When every grid position is a knot, the solver has no freedom.
It must return exactly the knot sequence and compute the total cost
of that fixed path.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
    EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
    EpisodeKnot(onset=Fraction(3, 4), degree=1, pitch_level=0),
]
grid = [(k.onset, Fraction(1, 4)) for k in knots]
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=None,
    pl_low=-7, pl_high=7,
    opening_degree=1,
    metre=(4, 4),
    mode="major",
)
assert result.degrees == (1, 2, 3, 1)
assert result.pitch_levels == (0, 1, 2, 0)
assert result.total_cost < float("inf")
```

#### `check_solve_prefers_stepwise`

A 4-position grid with knots at positions 0 and 3. Positions 1 and
2 are free. The solver should prefer stepwise motion.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(3, 4), degree=4, pitch_level=3),
]
grid = [
    (Fraction(0), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 2), Fraction(1, 4)),
    (Fraction(3, 4), Fraction(1, 4)),
]
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=None,
    pl_low=-7, pl_high=7,
    opening_degree=1,
    metre=(4, 4),
    mode="major",
)
# Stepwise: 0, 1, 2, 3
assert result.pitch_levels == (0, 1, 2, 3)
```

#### `check_solve_avoids_parallel_fifths`

Two voices. The leader ascends stepwise. The follower starts a fifth
below. Verify the solver avoids parallel fifths.

```python
# Leader opening_degree=1: pls (0, 1, 2, 3) → degrees (1, 2, 3, 4).
# Follower opening_degree=1: if follower also went (−4, −3, −2, −1),
# degrees would be (4, 5, 6, 7). Intervals: all (4−1)%7=3 ... no.
#
# Better: leader opening_degree=5, follower opening_degree=1.
# Leader pls (0, 1, 2, 3) → degrees (5, 6, 7, 1).
# Follower at pl=0 → degree 1. Interval (1−5)%7 = 3. Not perfect.
#
# To get a perfect interval: follower degree 5, leader degree 1.
# (5−1)%7 = 4. That's a fifth.
# Leader opening_degree=1: pls (0, 1, 2, 3) → degrees (1, 2, 3, 4).
# Follower opening_degree=5: pl=0 → degree 5. (5−1)%7 = 4 = fifth.
# If follower goes stepwise (0, 1, 2, 3) → degrees (5, 6, 7, 1).
# Intervals: 4, 4, 4, 4. All fifths, all same direction → parallel.
# The solver MUST avoid this.

leader = ExistingVoiceGrid(
    degrees=(1, 2, 3, 4),
    pitch_levels=(0, 1, 2, 3),
    opening_degree=1,
    is_above=True,
)
knots = [
    EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=0),
    EpisodeKnot(onset=Fraction(3, 4), degree=1, pitch_level=3),
]
grid = [
    (Fraction(0), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 2), Fraction(1, 4)),
    (Fraction(3, 4), Fraction(1, 4)),
]
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=leader,
    pl_low=-7, pl_high=7,
    opening_degree=5,
    metre=(4, 4),
    mode="major",
)
# Verify no parallel perfect intervals in the result.
for i in range(1, len(result.degrees)):
    prev_iv = (result.degrees[i - 1] - leader.degrees[i - 1]) % 7
    curr_iv = (result.degrees[i] - leader.degrees[i]) % 7
    if prev_iv in PERFECT_INTERVAL_CLASSES and curr_iv in PERFECT_INTERVAL_CLASSES:
        if prev_iv == curr_iv:
            f_dir = result.pitch_levels[i] - result.pitch_levels[i - 1]
            l_dir = leader.pitch_levels[i] - leader.pitch_levels[i - 1]
            assert not (f_dir != 0 and l_dir != 0 and (f_dir > 0) == (l_dir > 0)), (
                f"Parallel perfect at position {i}"
            )
```

#### `check_solve_suspension_preferred`

Set up a grid where holding a note into a strong beat creates a
suspension (prepared dissonance resolving down). Verify the solver
produces a valid path — the suspension reward (-18) makes this the
cheapest option when preparation and resolution are available.

```python
# Leader: degree 5 sustained throughout (pl=-3 at opening_degree=5).
# Follower opening_degree=1: knot at pl=4 (degree 5 above the
# opening octave), ending knot at pl=3 (degree 4).
# Beat 2 is strong (beat 3 in 4/4). If follower holds pl=4 from
# beat 1 into beat 2, interval (5-5)%7=0 (unison) — consonant, not
# a dissonance. We need the leader on a different degree to create
# dissonance. Use leader degree 4 (sustained at pl=-4).
# At beat 2: follower degree 5, leader degree 4.
# Interval (5-4)%7 = 1 → dissonant. If approached by holding
# (approach_pl == follower_pl) and resolved down (departure_pl =
# follower_pl - 1), that's a suspension → reward of -18.
leader = ExistingVoiceGrid(
    degrees=(4, 4, 4, 4),
    pitch_levels=(-4, -4, -4, -4),
    opening_degree=4,
    is_above=False,
)
knots = [
    EpisodeKnot(onset=Fraction(0), degree=5, pitch_level=4),
    EpisodeKnot(onset=Fraction(3, 4), degree=4, pitch_level=3),
]
grid = [
    (Fraction(0), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 2), Fraction(1, 4)),
    (Fraction(3, 4), Fraction(1, 4)),
]
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=leader,
    pl_low=-7, pl_high=14,
    opening_degree=1,
    metre=(4, 4),
    mode="major",
)
assert result.total_cost < float("inf")
assert len(result.degrees) == 4
```

#### `check_solve_no_existing_voice`

When existing_voice is None (leader with no other voice), the solver
runs purely on melodic costs. No pairwise terms.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(1), degree=5, pitch_level=-3),
]
grid = [
    (Fraction(0), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 2), Fraction(1, 4)),
    (Fraction(3, 4), Fraction(1, 4)),
    (Fraction(1), Fraction(1, 4)),
]
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=None,
    pl_low=-7, pl_high=7,
    opening_degree=1,
    metre=(4, 4),
    mode="major",
)
assert result.total_cost < float("inf")
assert result.pitch_levels[0] == 0
assert result.pitch_levels[-1] == -3
```

#### `check_solve_fallback_on_infeasible`

A pathologically tight range (two legal pitch levels) against a held
leader. HC1 forbids every repeat, so the only path oscillates; the test
verifies that the hard-constrained solve still finds it at finite cost.
(The name is historical: the soft-only fallback it once exercised was
deleted under L030; an infeasible solve now returns None, §4.5.)

```python
# Pathologically tight: pl range is [0, 1], leader at pl=-4.
# Only 2 legal pitches; HC1 blocks a repeated pl, so the line
# oscillates 0, 1, 0, 1.
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(3, 4), degree=2, pitch_level=1),
]
grid = [(Fraction(i, 4), Fraction(1, 4)) for i in range(4)]
leader = ExistingVoiceGrid(
    degrees=(5, 5, 5, 5),
    pitch_levels=(-4, -4, -4, -4),
    opening_degree=5,
    is_above=False,
)
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=leader,
    pl_low=0, pl_high=1,
    opening_degree=1,
    metre=(4, 4),
    mode="major",
)
assert result.total_cost < float("inf")
```

#### `check_solve_contour_shapes_path`

Two identical setups, one with contour apex at 0.3 (early peak),
one at 0.7 (late peak). The paths should differ: early-peak should
have higher pitch levels in the first half, late-peak in the second
half.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(2), degree=1, pitch_level=0),
]
grid = [(Fraction(i, 4), Fraction(1, 4)) for i in range(9)]

result_early = solve_episode_voice(
    rhythm_grid=grid, knots=knots, existing_voice=None,
    pl_low=-7, pl_high=7, opening_degree=1,
    metre=(4, 4), mode="major",
    contour_apex=4, contour_apex_pos=0.3,
)
result_late = solve_episode_voice(
    rhythm_grid=grid, knots=knots, existing_voice=None,
    pl_low=-7, pl_high=7, opening_degree=1,
    metre=(4, 4), mode="major",
    contour_apex=4, contour_apex_pos=0.7,
)
# Early peak: max pl should be in first half.
early_max_idx = result_early.pitch_levels.index(max(result_early.pitch_levels))
late_max_idx = result_late.pitch_levels.index(max(result_late.pitch_levels))
assert early_max_idx < late_max_idx
```

#### `check_solve_chord_tone_preference`

Provide a chord context (e.g. I = {1, 3, 5}) at a strong beat with
a free position. Verify the solver prefers a chord tone over a non-
chord tone.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(1, 2), degree=5, pitch_level=4),
]
grid = [
    (Fraction(0), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4)),   # free, strong beat in 2/4
    (Fraction(1, 2), Fraction(1, 4)),
]
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=None,
    pl_low=-7, pl_high=7,
    opening_degree=1,
    metre=(2, 4),
    mode="major",
    chord_tones_per_beat=[
        frozenset({1, 3, 5}),
        frozenset({1, 3, 5}),
        frozenset({5, 7, 2}),
    ],
)
# Position 1 is free on a strong beat with chord I.
# Degree 3 (pl=2) is a chord tone and stepwise from 1.
# Solver should choose it.
assert result.degrees[1] in {1, 3, 5}
```

### 9.4 Edge Case Tests

#### `check_solve_two_positions_minimal`

The smallest possible grid: just two positions, both knots.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
]
grid = [(Fraction(0), Fraction(1, 4)), (Fraction(1, 4), Fraction(1, 4))]
result = solve_episode_voice(
    rhythm_grid=grid, knots=knots, existing_voice=None,
    pl_low=-7, pl_high=7, opening_degree=1,
    metre=(4, 4), mode="major",
)
assert len(result.degrees) == 2
assert result.total_cost < float("inf")
```

#### `check_solve_single_free_position`

Three positions: knot, free, knot. The solver must fill one position.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(1, 2), degree=3, pitch_level=2),
]
grid = [
    (Fraction(0), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 2), Fraction(1, 4)),
]
result = solve_episode_voice(
    rhythm_grid=grid, knots=knots, existing_voice=None,
    pl_low=-7, pl_high=7, opening_degree=1,
    metre=(4, 4), mode="major",
)
assert result.pitch_levels[0] == 0
assert result.pitch_levels[2] == 2
# Middle should be stepwise: pl=1 (degree 2)
assert result.pitch_levels[1] == 1
```

#### `check_solve_wide_range_prefers_centre`

With a very wide legal range (pl -14 to +14) and distant knots,
the solver should prefer the central register (via contour cost and
spacing), not extremes.

```python
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(2), degree=1, pitch_level=0),
]
grid = [(Fraction(i, 4), Fraction(1, 4)) for i in range(9)]
result = solve_episode_voice(
    rhythm_grid=grid, knots=knots, existing_voice=None,
    pl_low=-14, pl_high=14, opening_degree=1,
    metre=(4, 4), mode="major",
)
# No pitch level should exceed ±7 (contour keeps it near centre).
for pl in result.pitch_levels:
    assert -8 <= pl <= 8
```

#### `check_knots_outside_range_widen_it`

```python
# Knot pl outside the legal range widens the range: the skeleton is authoritative.
result = solve_episode_voice(
    rhythm_grid=[(Fraction(0), Fraction(1, 4)), (Fraction(1, 4), Fraction(1, 4))],
    knots=[
        EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
        EpisodeKnot(onset=Fraction(1, 4), degree=1, pitch_level=10),
    ],
    existing_voice=None,
    pl_low=-7, pl_high=7,
    opening_degree=1, metre=(4, 4), mode="major",
)
assert result.pitch_levels[0] == 0
assert result.pitch_levels[-1] == 10
```

#### `check_assertion_mismatched_grid_lengths`

```python
# existing_voice length != grid length → assertion error.
import pytest
with pytest.raises(AssertionError):
    solve_episode_voice(
        rhythm_grid=[(Fraction(0), Fraction(1, 4)), (Fraction(1, 4), Fraction(1, 4))],
        knots=[
            EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
            EpisodeKnot(onset=Fraction(1, 4), degree=2, pitch_level=1),
        ],
        existing_voice=ExistingVoiceGrid(
            degrees=(1, 2, 3),  # 3 entries, grid has 2
            pitch_levels=(0, 1, 2),
            opening_degree=1, is_above=True,
        ),
        pl_low=-7, pl_high=7,
        opening_degree=1, metre=(4, 4), mode="major",
    )
```

### 9.5 Tritone Special Case

#### `check_tritone_treated_as_dissonant`

Degrees 4 and 7 in major have interval class (4-7)%7 = 4, nominally
in `CONSONANT_INTERVAL_CLASSES`. But `{4, 7}` is in `TRITONE_PAIRS_MAJOR`,
so the dissonance function must treat the pair as dissonant and apply
the tritone surcharge regardless of the generic interval class.

```python
cfg = load_solver_config()
cost = dissonance_at_departure(
    follower_degree=4, leader_degree=7,
    beat_strength="strong",
    approach_pl=None, departure_pl=4,
    follower_pl=3, leader_pl=-4,
    mode="major", config=cfg,
)
assert cost > 0
```

### 9.6 Performance Test

#### `check_solve_12_position_under_100ms`

A 12-position grid (3 bars of 4/4 at crotchet resolution) with
2 knots and 1 existing voice. Must complete in under 100ms.

```python
import time
knots = [
    EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
    EpisodeKnot(onset=Fraction(11, 4), degree=5, pitch_level=-3),
]
grid = [(Fraction(i, 4), Fraction(1, 4)) for i in range(12)]
leader = ExistingVoiceGrid(
    degrees=tuple(((i % 7) + 1) for i in range(12)),
    pitch_levels=tuple(range(-5, 7)),
    opening_degree=3,
    is_above=True,
)
start = time.perf_counter()
result = solve_episode_voice(
    rhythm_grid=grid,
    knots=knots,
    existing_voice=leader,
    pl_low=-10, pl_high=10,
    opening_degree=1,
    metre=(4, 4),
    mode="major",
)
elapsed = time.perf_counter() - start
assert elapsed < 0.1
assert result.total_cost < float("inf")
```

---

## 10. Design Notes

### 10.1 Why Not Import Andante's Viterbi

Andante operates in MIDI pitches. Every interval computation, every
consonance check, every spacing calculation uses semitones and pitch
classes. Sérenda operates in diatonic degrees and pitch levels (L025:
octave must be explicit, no proximity inference). Converting at the
boundary creates a seam where bugs accumulate — exactly the class of
problems that motivated L025. The cost terms are the same concepts;
the representation is not. Writing from scratch in Sérenda's native
domain is cleaner than adapting.

### 10.2 Why Second-Order

The cost function has three terms that require prev_prev_pl: leap
recovery (was the previous move a leap?), zigzag (was the previous
move a step in the opposite direction?), and pitch return (are we
returning to the note two steps back?). First-order DP cannot
evaluate these. The state stops at second order: a run-count dimension
would multiply the beam by `3 * max_run`, so the DP leaves the run penalty
out and reads longer history along its backpointers where a rule needs it
(§4.1).

### 10.3 Tritone Resolution

The tritone (diminished fifth / augmented fourth) is a special case
where the generic diatonic interval class (4 = fifth) is nominally
consonant but the specific degree pair produces a dissonant sound.
This is handled by an explicit degree-pair check in the dissonance
function, overriding the generic interval-class consonance. The
Andante codebase handles this via the semitone check (6 semitones mod
12 is not in the consonant set). In the diatonic domain we must
handle it explicitly.

### 10.4 Relationship to sounds_nice

The sounds_nice spec (`Tier4_Specs/sounds_nice.md`) is deleted. The
episode solver's cost function is the quality function. The total cost
of the solved path IS the quality score. The research document
(`Tier5_Guides/sounds_nice.md`) is retained as background reading.

---

## 11. File Dependencies

The solver is split behind a preserved public import surface (the
architectural-hygiene cycle, 2026-06-24): `episode_solver.py` is now a thin
FACADE that re-exports every public name from the cohesive submodules below,
so importers (`episode_renderer`, `figure_select`, the `render_*` modules,
`counterpoint_solver`, the tests) resolve unchanged.

```
src/episode/
    __init__.py              # empty (L018)
    episode_solver.py        # this spec — FACADE: __all__ re-exports the
                             #   public surface
    solver_types.py          # PERFECT_INTERVAL_CLASSES, INF, the State /
                             #   PairState aliases; re-exports the names below
    solver_types_data.py     # dataclasses (EpisodeKnot, ExistingVoiceGrid,
                             #   FrozenNeighbour, GridPosition, SolverResult)
    solver_types_config.py   # SolverConfig + load_solver_config (§2.5, §6.2)
    solver_types_grid.py     # pl/degree helpers, cap_filter_pls,
                             #   classify_beat, _build_grid, contour targets
    solver_costs.py          # named pure soft-cost term functions
                             #   (the single source of truth, §5)
    solver_costs_melodic.py  # the voice-internal terms (re-exported by
                             #   solver_costs)
    solver_costs_pairwise.py # the terms that price a voice against a partner
    solver_costs_beat.py     # beat_octave_term, the pair solve's W4
                             #   beat-octave price (§5.11a)
    solver_constraints.py    # public path for hard_constraint_cost,
                             #   transition_cost and the dissonance helpers
    solver_constraints_hard.py        # hard_constraint_cost (HC1-HC6 reference)
                                      #   and the composite hard veto
    solver_constraints_transition.py  # transition_cost (§5.16, tested reference)
    solver_constraints_dissonance.py  # oriented vertical-dissonance helpers
    solver_path.py           # _find_path + solve_episode_voice (single voice)
    solver_path_history.py   # the DP's backpointer tables: seeding and
                             #   reading a path's recent history
    solver_pinning.py        # pinned_restrike_mask (the #0377 re-strike, §5.1)
    solver_infeasibility.py  # SolveDeath: where a solve emptied (§6.1)
    solver_adjacency.py      # adjacent_neighbours (which neighbours a
                             #   REGISTER fact is measured against, §5.10a)
    solver_pair.py           # solve_episode_pair, PairVoiceInput,
                             #   PairBoundary, _voice_melodic_cost
    solver_pair_distinct.py  # the pair solve's readers for a distinct-body
                             #   pair (two players, L004)
    voice_leading.py         # TRITONE_PAIRS_MAJOR / TRITONE_PAIRS_MINOR (§1.5)

data/episode/
    solver_config.yaml       # default constants (§3)

tests/
    episode_solver_test.py        # the §9 tests and the solver's core fixtures
    episode_solver_infeasibility_test.py  # SolveDeath reporting (§6.1)
    episode_solver_pinned_restrike_test.py  # the #0377 pinned re-strike (§5.1)
    solver_cost_equivalence_test.py  # proves _find_path's inlined melodic
                                  #   terms equal the shared solver_costs funcs
    solver_costs_beat_test.py     # beat_octave_term on authored backpointer
                                  #   chains + its behaviour in solve_episode_pair
```

Imports from existing Sérenda code:
- `theory.sg_constants.CONSONANT_INTERVAL_CLASSES`
- `theory.metre.bar_length`, `theory.metre.beat_length`
- `theory.harmony.diatonic_pos_to_midi` (the pair solve's boundary check)

The solver is written natively in Sérenda's diatonic domain; it shares
Andante's cost concepts, not its code (§10.1).


---

## 12. Figure-target track (v1_4 Phase F, OD-1 route A)

The Quantz/CPE Bach diminution vocabulary (data/figuration) feeds the
solver as a per-position target track, selected upstream by
src/episode/figure_select.py and passed via solve_episode_voice's
figure_targets parameter (one entry per grid position, None = no
figure at that position).

Selection (figure_select.figure_targets_for_voice): for each pair of
consecutive knots with free positions between, figures whose span
equals the knot interval and whose note count equals the gap length
exactly are filtered by minor_safe (frame mode), requires_leading_tone
(the HarmonicGrid slot's declared raises, the OD-1/B2 warrant) and
cadential_safe (phrase position past the solver's cadence_onset), then
tiered: smooth figures (no internal move beyond a third) first, then
density match against the repetition's rhythm-transform class (the
tension coupling, v1_1 item 3a), then - for the bass table, which
carries fixed durations - an exact duration match against the gap's
grid. Within the best tier the figure is DRAWN, weighted by the
table's historical-frequency weights, via a stable hash of the gap's
coordinates: "style is the distribution of figures, not their
legality" (the Andante figuration lesson; an argmax played one figure
per interval forever). No RNG - the hash is pure arithmetic on the
gap, identical every run (A005). The Rule of Three rides the
per-voice selection history threaded through the renderer: a figure
may sequence at most twice consecutively (a non-repeatable figure not
even that); blocked figures fall through to worse tiers, and a forced
repeat is tolerated only when every candidate is blocked. The bass
voice (voice 1) draws from bass_diminutions.yaml before the melodic
table. Arrival-anchored shorter figures were tried and rejected: the
mid-gap return to the departure pitch manufactures the very leap the
vocabulary exists to remove. Selected figure names are traced (D003).

Cost: at a position with a figure target, figure_target_cost (YAML)
prices distance from the target per pitch level and REPLACES the
generic contour pull at that position; everywhere else the contour
cost applies unchanged. All hard constraints and pairwise costs
(dissonance treatment, parallels, spacing, crossing) are unaffected -
a figure guides, counterpoint rules.
