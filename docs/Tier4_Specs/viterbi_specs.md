# Andante Viterbi Engine — Extracted Specification

> **Reference record of an external engine (banner added 2026-12-07).** This document describes
> the Viterbi engine of Andante, a separate project (`andante/viterbi/`, as of 2025). It specifies
> no Sérenda module and is kept as background reading for the cost vocabulary Sérenda learned
> from. Sérenda's own episode pathfinder is the beam-search solver in `src/episode/episode_solver.py`
> and its `solver_*` submodules (`solver_path.solve_episode_voice`, its beam width and step costs
> in `data/episode/solver_config.yaml`), specified in [`episode_solver.md`](episode_solver.md) and
> designed in [`viterbi_design.md`](../Tier3_Design/viterbi_design.md). Section 7's remarks on
> Sérenda describe the project as it stood at the extraction; the sounds_nice specification it
> mentions has been deleted, and its research survey survives as
> [`sounds_nice.md`](../Tier5_Guides/sounds_nice.md).

## Purpose

Reference documentation of the Viterbi pathfinding engine built and
tuned in Andante (`andante/viterbi/`). This document captures the
complete functionality, cost vocabulary, and architectural patterns
so that Sérenda can reuse the musical knowledge without duplicating the
code or reinventing the tuning.

Extracted from six source files (3,700 lines total) plus four
architecture documents. Constants and signatures are verbatim from
the code as of 2025.

---

## 1. Architecture Overview

### Pipeline

```
caller (soprano_viterbi / bass_viterbi)
  │
  ├─ places structural knots (schema degrees → MIDI)
  ├─ builds rhythm grid (onset, duration) pairs
  ├─ builds ExistingVoice (pitch-per-beat map of finished voices)
  │
  └─ generate_voice()                          [generate.py]
       │
       └─ solve_phrase()                       [pipeline.py]
            │
            ├─ build_corridors()               [corridors.py]
            │   → list[Corridor] (legal pitches + beat strength per grid position)
            │
            └─ find_path()                     [pathfinder.py]
                 → (beats, pitches, total_cost)
```

### Core Principle

One algorithm for all voices. Differences between soprano, bass, and
inner voices are parametric (range, knots, existing voices, affinity
weights), never algorithmic. The cost function is the same; the
weights and context vary.

### Composition Order

Voices are composed sequentially. Each new voice sees all previously
composed voices as read-only `ExistingVoice` objects. The first voice
has only melodic and harmonic costs; each subsequent voice adds
pairwise terms against all predecessors.

Order is genre-determined: galant composes bass first (harmonic
foundation), then soprano against it. Imitative genres compose the
entering voice first, then the companion.

---

## 2. Data Types

### Knot

A structural pitch the path must pass through. Schema degrees
resolved to MIDI.

```python
@dataclass(frozen=True)
class Knot:
    beat: float        # absolute position in whole-note units
    midi_pitch: int    # MIDI pitch (pinned — solver cannot deviate)
```

Knots may be empty. A voice with no schema degrees (e.g. inner
harmony-fill) receives an empty knot list. The solver still works —
range, cost weights, and existing voices guide the path.

### ExistingVoice

A finished voice for pairwise evaluation.

```python
@dataclass(frozen=True)
class ExistingVoice:
    pitches_at_beat: dict[float, int]   # beat → MIDI pitch
    is_above: bool                       # True if registrally above the follower
```

### Corridor

Legal follower pitches at one grid position.

```python
@dataclass
class Corridor:
    beat: float
    leader_pitch: int       # diagnostic: first existing voice's pitch
    beat_strength: str      # "strong" | "moderate" | "weak"
    legal_pitches: list[int]
    intervals: dict[int, int]   # candidate_pitch → interval to leader
```

Legal pitches = all diatonic pitches within the instrument range.
No consonance filtering at corridor level — dissonance is a cost,
not a wall.

### Beat Strength Classification

```python
bar_pos = position % beats_per_bar
if bar_pos == 0 or bar_pos == beats_per_bar / 2:  → "strong"
elif position % 1.0 == 0:                          → "moderate"
else:                                               → "weak"
```

### KeyInfo

```python
@dataclass(frozen=True)
class KeyInfo:
    pitch_class_set: frozenset[int]   # e.g. {0,2,4,5,7,9,11} for C major
    tonic_pc: int                      # pitch class of tonic
```

### AffinityContext

Optional per-phrase biases that modulate the cost function.

```python
@dataclass(frozen=True)
class AffinityContext:
    contour: ContourShape | None = None
    degree_affinity: tuple[float, ...] | None = None      # 7 weights, one per scale degree
    interval_affinity: dict[int, float] | None = None      # signed interval → weight
    genome_entries: tuple[tuple[float, int], ...] | None = None  # (phrase_pos, target_interval)
```

### ContourShape

Three-point piecewise-linear phrase arc.

```python
@dataclass(frozen=True)
class ContourShape:
    start: float = 0.0        # degree offset at phrase start
    apex: float = 4.0         # degree offset at apex
    apex_pos: float = 0.65    # phrase fraction where apex sits
    end: float = 0.0          # degree offset at phrase end
    weight: float = 1.0       # multiplier on contour cost
```

---

## 3. Pathfinder Algorithm

### State Space

Second-order Viterbi with run-length tracking:

```
State = (prev_pitch, curr_pitch, run_dir, run_count)
```

- `prev_pitch`: the pitch at t-1 (gives access to prev_prev via
  the predecessor state's prev_pitch)
- `curr_pitch`: the pitch at t
- `run_dir`: -1 (descending), 0 (unison), +1 (ascending)
- `run_count`: consecutive steps in the same direction, capped at 6

This captures every dependency in the cost function: zigzag and leap
recovery need prev_prev_pitch; run penalty needs the count of
consecutive same-direction steps.

### Algorithm

Standard forward-pass dynamic programming with beam pruning.

1. **Beat 0**: seed with the first knot pitch (hard-pinned).

2. **Beat 1**: for each legal pitch, compute transition cost from
   seed. No prev_prev_pitch available, so leap recovery and zigzag
   are skipped.

3. **Beats 2..N-1**: for each legal pitch at beat t, for each
   surviving state at beat t-1, compute transition cost. State
   includes prev_prev_pitch (from predecessor's prev_pitch), full
   second-order awareness.

4. **Beam pruning**: after each beat, keep only the top
   BEAM_WIDTH=500 states by cumulative cost. Discard the rest.

5. **Knot enforcement**: at beats matching a knot, the legal pitch
   set is restricted to exactly that knot's MIDI pitch.

6. **Termination**: find the lowest-cost state at beat N-1 whose
   curr_pitch matches the final knot. Backtrack to recover the
   full path.

### Graceful Fallback

If hard constraints block all transitions at any beat (every
candidate has infinite cost), the solver logs a diagnostic and
restarts the entire phrase with hard constraints disabled
(soft-only mode). This ensures a path always exists.

### Contour Targets

Precomputed per beat using piecewise-linear interpolation between
start, apex (at apex_pos), and end of the ContourShape. Target
pitches are clamped to the corridor range.

---

## 4. Cost Function — Complete Catalogue

Every musical preference is an additive cost term. Lower = better.
The only hard constraint is instrument range (enforced by corridor
construction). Everything else is a tuneable cost.

### 4.1 Hard Constraints (infinite cost)

These return HARD (infinity) and short-circuit the transition.

| ID | Name | Condition |
|---|---|---|
| HC1 | Anti-stasis | Three consecutive identical pitches |
| HC2 | Spacing ceiling | > 36 semitones between any voice pair |
| HC3 | Parallel perfects | Same perfect interval class (P1/P5/P8) at t-1 and t, both voices moving |
| HC6 | Similar-motion leaps | Both voices leap ≥ 3rd in same direction into a perfect consonance |
| HC7 | Hidden parallel perfects | Same perfect interval on consecutive strong/moderate beats separated by one weak-beat note |

HC4 (tritone on strong beat) was removed — handled adequately by
the soft COST_TRITONE = 80.0.

### 4.2 Melodic Terms (follower voice only)

| Term | Function | Constants | Description |
|---|---|---|---|
| Step size | `step_cost` | unison=15, 2nd=0, 3rd=1.5, 4th=5, 5th=8, 6th=12, 7th=20, 8ve=25, beyond=25+5/step | Graduated preference for stepwise motion. Unison heavily penalised (stasis). |
| Leap recovery | `leap_recovery_cost` | 20.0 | After a leap ≥ 3rd, the next move must be a step in the opposite direction. |
| Zigzag | `zigzag_cost` | 1.0 | Step-step direction reversal (oscillation). Mild — allows neighbour tones. |
| Pitch return | `pitch_return_cost` | 4.0 | Return to the pitch two steps back. Anti-oscillation. |
| Run penalty | `run_penalty` | 5.0 per step beyond 4 | Consecutive same-direction steps beyond 4. Prevents scales. |
| Phrase position | `phrase_position_cost` | -2.5, onset=0.65 | Reward stepwise convergence toward final target near cadence. |
| Contour | `contour_cost` | 1.5 per degree | Distance from the contour target pitch. |
| Chord tone | `chord_tone_cost` | 5.0 | Non-chord-tone on strong beat (requires harmonic grid). |
| Implied voice | `implied_voice_dissonance_cost` | 18.0, threshold=3 steps | After a leap ≥ 4th, the departed pitch is perceptually sustained. If it doesn't fit the current chord, penalise. |

### 4.3 Pairwise Terms (follower vs each existing voice)

Evaluated once per existing voice, then summed across all voices.

| Term | Function | Constants | Description |
|---|---|---|---|
| Motion | `motion_cost` | contrary=-4, oblique=0, similar=+2.5 | Contrary motion rewarded. Similar motion penalised. |
| Dissonance | `dissonance_at_departure` | see below | Full approach+departure awareness. Assessed when both approach and departure are known. |
| Direct perfects | `direct_perfect_cost` | 60.0 | Similar motion into a perfect consonance (P1/P5/P8). Oblique and contrary into perfects: free. |
| Cross-relation | `cross_relation_cost` | 30.0 | Chromatic pitch-class pair within ±1 crotchet window between voices. |
| Spacing | `spacing_cost` | graduated ramp | <7st: severe (25/st). 7-10st: tight (10/st). 10-12st: mild (2/st). 12-24st: ideal (0). 24-28st: wide (3/st). >28st: extreme (6/st). |
| Interval quality | `interval_quality_cost` | 1.5 on strong beats | Perfect consonances slightly penalised on strong beats to favour imperfect consonances (3rds, 6ths). |
| Voice crossing | `voice_crossing_cost` | 15 base + 3/semitone | Graduated: deeper crossing costs more. |
| Tritone | (inline) | 80.0 | Surcharge on any dissonant interval where (interval mod 12) == 6. |

### 4.4 Dissonance Assessment (detail)

Dissonance is assessed **at departure** — when transitioning from
pitch A to pitch B, we evaluate A's dissonance with knowledge of
both how A was approached and how it departs.

**Strong beats:**

| Condition | Cost | Musical term |
|---|---|---|
| Prepared (held from prev beat) + resolves down by step | -18.0 | Suspension (rewarded) |
| Step approach + step departure in same direction | 6.0 | Accented passing tone |
| Anything else | 120.0 | Unprepared strong-beat dissonance |

**Moderate beats**: weak-beat cost × 3.0.

**Weak beats:**

| Condition | Cost | Musical term |
|---|---|---|
| Step approach + step departure | 1.0 | Passing tone |
| One of approach/departure by step | 15.0 | Half-resolved |
| Neither by step | 50.0 | Unresolved |

All dissonance costs receive a tritone surcharge (+80.0) when the
interval is a tritone (6 semitones mod 12).

### 4.5 Affinity Terms (optional)

These modulate the cost function per-phrase to bias toward the
thematic material of the piece.

| Term | Function | Max bonus | Description |
|---|---|---|---|
| Degree affinity | `degree_affinity_cost` | -3.0 | Discount pitches on scale degrees emphasised in the subject. 7-element weight vector. |
| Interval affinity | `interval_affinity_cost` | -4.0 | Discount transitions matching the subject's interval vocabulary. Signed interval → weight dict. |
| Vertical genome | `vertical_genome_cost` | -3.0 | Discount vertical intervals matching the subject/CS vertical profile at the current phrase position. |

---

## 5. Integration Patterns

### Soprano Viterbi (soprano_viterbi.py)

1. Place structural tones (schema degrees → MIDI via `place_near`).
2. Check structural tone consonance against finished bass.
3. Build rhythm grid (bar-by-bar `select_cell` or
   `compute_rhythmic_distribution` per span).
4. Build `ExistingVoice` from bass notes (sustain lookup per grid
   position).
5. Build `KeyInfo` from `plan.local_key`.
6. Build `chord_pcs_per_beat` from HarmonicGrid (or H3 surface
   fallback).
7. Call `generate_voice` with knots, grid, bass as existing voice.
8. Validate (hard invariants) + audit (counterpoint, soft).

### Bass Viterbi (bass_viterbi.py)

Same structure, reversed roles:

1. Place structural bass knots (schema lower degrees → MIDI).
2. Dissonance-check each knot against soprano at that offset;
   octave-shift if dissonant.
3. Build rhythm grid (bar-by-bar `select_cell` with complementary
   rhythm: `avoid_onsets` = soprano onset set per bar).
4. Build `ExistingVoice` from soprano notes.
5. Build `chord_pcs_per_beat` from HarmonicGrid or surface inference.
6. Call `generate_voice` with bass knots, grid, soprano as existing
   voice.
7. Validate.

### Voice Bias (VoiceBias)

Callers can override defaults via `VoiceBias`:

- `structural_knots`: override schema-derived knots entirely
- `degree_affinity`: 7-element tuple biasing toward subject degrees
- `interval_affinity`: signed interval → weight dict
- `vertical_genome`: target vertical intervals by phrase position

Used in thematic contexts where the companion voice should echo the
subject's melodic character without strict imitation.

---

## 6. Design Principles

### Everything is a cost

No boolean filters except instrument range. Parallel fifths: cost
60 (direct_perfect) + infinity (HC3 if literal parallel). Voice
crossing: cost 15 + 3/semitone. Dissonance on strong beat: 120 if
unprepared, -18 if suspension. The solver balances all constraints
simultaneously, finding the globally optimal tradeoff.

### Suspension as negative cost

The suspension reward (-18.0) is the mechanism for Principle 1
(tension and release) at beat level. The solver naturally produces
suspensions when the preparation is free (hold a consonance) and
the resolution available (step down to consonance). No special
suspension-planning code.

### Phrase position modulates cost

The `phrase_position` parameter (0→1 through the phrase) modulates
cadence bonuses and contour targets. Opening = stable (high
consonance weight, contour near midpoint). Middle = exploratory
(wider contour range). Cadential = directed (stepwise convergence
reward active from 0.65 onward).

### Style is a weight vector

Different composers/periods are different numbers in the same cost
vector, not different algorithms. A Telemann fantasia has lower
leap penalty and voice-crossing cost than a Bach invention. The
structure is identical.

---

## 7. Relevance to Sérenda

### What can be reused directly

The individual cost functions in `viterbi/costs.py` are pure
functions: they take pitches, intervals, and beat strengths, and
return floats. They have no dependency on the solver infrastructure,
on Andante's data types (except `KeyInfo`, which is trivial), or on
the pipeline. They can be imported and called from Sérenda code.

Specifically reusable:

| Function | What it computes |
|---|---|
| `step_cost(prev, curr, key)` | Melodic interval preference |
| `motion_cost(prev_f, curr_f, prev_l, curr_l)` | Contrary/oblique/similar motion |
| `dissonance_at_departure(pitch, leader, strength, approach, departure, key)` | Full dissonance classification |
| `direct_perfect_cost(prev_f, curr_f, prev_o, curr_o)` | Hidden/parallel perfect detection |
| `spacing_cost(follower, leader)` | Voice spacing quality |
| `interval_quality_cost(follower, leader, strength)` | Imperfect > perfect preference |
| `cross_relation_cost(curr, nearby_pcs)` | Cross-relation detection |
| `voice_crossing_cost(follower, other, is_above)` | Crossing depth penalty |
| `leap_recovery_cost(pp, prev, curr, key)` | Step recovery after leap |
| `zigzag_cost(pp, prev, curr, key)` | Anti-oscillation |
| `chord_tone_cost(curr, chord_pcs, strength)` | Harmonic awareness |
| `implied_voice_dissonance_cost(prev, curr, chord_pcs, key)` | Compound melody |

### What is Andante-specific (not directly reusable)

- `KeyInfo` uses pitch_class_set; Sérenda uses degree-based keys
  (conversion required)
- `scale_degree_distance` counts diatonic steps between MIDI
  pitches; Sérenda's `degree_distance` works on 1-based degrees
- `ExistingVoice` / `Corridor` / pathfinder infrastructure is
  note-level; Sérenda's cell assembly is cell-level
- Knot placement relies on Andante's schema system

### What Sérenda needs but Andante doesn't have

- **Key fidelity** (Krumhansl profile correlation): aggregate
  distributional check over a complete passage.
- **Tension arc shape**: whether the passage has a recognisable
  build-and-release contour. Andante has contour targets per beat
  but no full-passage shape metric.
- **Variety/entropy**: whether the assembled material is neither
  random nor mechanical.

These three are the genuinely novel sub-scorers in the sounds_nice
spec (since deleted; see the banner).

---

## 8. Constants Reference

All values from `viterbi/costs.py` as tuned.

### Step Costs

```
UNISON     15.0
SECOND      0.0
THIRD       1.5
FOURTH      5.0
FIFTH       8.0
SIXTH      12.0
SEVENTH    20.0
OCTAVE     25.0
BEYOND     25.0 + 5.0 per additional degree
```

### Motion Costs

```
CONTRARY_BONUS     -4.0
OBLIQUE_BONUS       0.0
SIMILAR_PENALTY     2.5
DIRECT_PERFECT     60.0
```

### Melodic Shape Costs

```
LEAP_NO_RECOVERY   20.0
ZIGZAG              1.0
PITCH_RETURN        4.0
RUN_PENALTY         5.0 per step beyond 4
```

### Dissonance Costs

```
PASSING_TONE        1.0    (weak beat, step approach + step departure)
HALF_RESOLVED      15.0    (one of approach/departure by step)
UNRESOLVED         50.0    (neither by step)
SUSPENSION_REWARD -18.0    (strong beat, prepared + resolves down by step)
ACCENTED_PASSING    6.0    (strong beat, step through-motion)
UNPREPARED_STRONG 120.0    (strong beat, not prepared, not passing)
TRITONE            80.0    (surcharge when interval mod 12 == 6)
```

### Spacing Costs

```
CRITICAL threshold   7 st    penalty 25.0 / st below
TIGHT threshold     10 st    penalty 10.0 / st below
IDEAL zone        12-24 st   penalty  0.0
WIDE threshold      28 st    penalty  3.0 / st above 24
EXTREME             28+ st   penalty  6.0 / st above 28
```

### Other Costs

```
PERFECT_ON_STRONG        1.5
NON_CHORD_TONE           5.0
CROSS_RELATION          30.0
COMPOUND_MELODY_DISS    18.0  (leap threshold: 3 diatonic steps)
VOICE_CROSSING_BASE     15.0
VOICE_CROSSING_PER_ST    3.0
CONTOUR                  1.5  per degree from target
CADENCE_BONUS           -2.5  (active from phrase position 0.65)
```

### Affinity Bonuses

```
DEGREE_AFFINITY_BONUS    3.0  (max discount for emphasised degree)
INTERVAL_AFFINITY_BONUS  4.0  (max discount for subject interval)
VERTICAL_GENOME_BONUS    3.0  (max discount for matching genome interval)
```

### Solver Parameters

```
BEAM_WIDTH                500
MAX_RUN                     6
CROSS_RELATION_WINDOW     0.25  whole-note units
```

---

## References

### Source files (andante/viterbi/)

| File | Lines | Purpose |
|---|---|---|
| `costs.py` | ~530 | All cost functions + hard constraints |
| `pathfinder.py` | ~340 | Second-order Viterbi DP + beam pruning |
| `pipeline.py` | ~120 | Orchestration: validate → corridors → pathfind |
| `corridors.py` | ~70 | Build legal-pitch corridors from existing voices |
| `generate.py` | ~80 | Entry point: grid → solve → Notes |
| `scale.py` | ~100 | KeyInfo, diatonic operations, consonance classification |
| `mtypes.py` | ~100 | Frozen data types |

### Caller files

| File | Purpose |
|---|---|
| `builder/soprano_viterbi.py` | Soprano wrapper: structural tones, rhythm grid, harmonic grid |
| `builder/bass_viterbi.py` | Bass wrapper: structural knots, complementary rhythm, harmonic grid |

### Architecture documents (andante/docs/)

| Document | Relevance |
|---|---|
| `viterbi/_readme.md` | Design rationale: corridor + pathfinding vs span-filling |
| `Tier2_Architecture/voice_generation.md` | Unified voice generation: one algorithm, style as weights |
| `Tier3_Guides/harmony_design.md` | HarmonicGrid: schema-annotated block harmony for chord_tone_cost |
| `Tier3_Guides/technique_roadmap.md` | Suspension costs, compound melody, parallel sixths |

---

## Consonance Classification

For reference, the interval classifications used throughout:

```
Consonant (mod 12): {0, 3, 4, 5, 7, 8, 9}
  = unison, m3, M3, P4, P5, m6, M6

Perfect (mod 12): {0, 7}
  = unison, P5  (octave = 0 mod 12)

Dissonant: everything else
  = m2(1), M2(2), TT(6), m7(10), M7(11)

Cross-relation pairs: {(0,1), (2,3), (5,6), (7,8), (9,10)}
  = C/C#, D/D#, F/F#, G/G#, A/A#
```
