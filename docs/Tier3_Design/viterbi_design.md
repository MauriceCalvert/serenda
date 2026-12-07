# Episode Generation via Kopfmotiv Sequencing

## Status

**Canonical compositional model — implemented natively** (operator
ruling 2026-06-10). The skeleton-sequencing architecture described
here is built in `src/episode/` (episode_planner.py, episode_solver.py,
episode_renderer.py, rhythm_transform.py). The elaboration engine is
NOT the Andante bridge described under "The Architecture" below: it is
a native diatonic second-order pathfinder (`episode_solver.py`, spec
in docs/Tier4_Specs/episode_solver.md) operating in degrees and pitch
levels, re-implementing the Viterbi approach in Sérenda's own domain.
The Andante-bridge sections are retained as design history.
(Checked 2026-12-07: the four modules and the spec exist; the
subject, and so the Kopfmotiv, now comes from the DCP library,
`counterpoint_solver_legal_set.md`, not the deleted subject
generator.)

Outstanding imports from the Andante line (tracked in
workflow/todo.md): the full 28K diminution table; an audit of
Andante's 30+ cost terms against the native solver's implemented set.

Supersedes chain_poc.py and the cell-assembly approach
(pair_design.md section 12) for episode generation.

---

## The Problem

Episode material assembled from independent cells sounds mechanical.
The chain_poc produces correct counterpoint — no parallel fifths, no
dissonances on strong beats — but the result has no musical direction,
no recognisability, no phrase arc. The listener hears fragments
stitched together, not a composed passage.

The root cause is not the scoring function. The root cause is the
compositional model. Assembling different cell pairs per bar is not
how baroque episodes work.

---

## What Bach Does

Bach's episodes follow a consistent pattern documented across the
WTC fugues:

1. **Take the Kopfmotiv** — the head of the subject, typically 4-8
   notes. This is the most recognisable fragment in the piece: the
   listener has heard it in every entry during the exposition.

2. **Pair it with the concurrent CS material** — the countersubject
   notes that sounded simultaneously with the Kopfmotiv in the
   exposition. The vertical consonance is pre-guaranteed by the
   invertible counterpoint composed during subject/CS design.

3. **Sequence the pair** — transpose both voices together by a
   fixed diatonic interval per repetition (typically descending step
   for relaxation, ascending step or descending fifth for drive).
   The vertical intervals are preserved because both voices shift
   equally. The harmonic progression emerges from the transposition
   pattern.

4. **Elaborate each repetition** — do not play the Kopfmotiv
   literally. Keep the strong-beat degrees (the skeleton) but add
   passing tones, neighbour notes, and rhythmic subdivision. Each
   repetition has the same skeleton at a new pitch level but
   different surface detail. The skeleton is recognisable; the
   surface is alive.

5. **Fragment for acceleration** — in later repetitions, use only
   the first 2-3 notes of the Kopfmotiv and sequence them more
   rapidly. This builds a natural tension curve toward the cadence.

The episode's musical interest comes from:

- **Recognition**: the listener connects the material to the subject
- **Harmonic direction**: sequential transposition creates inevitable
  motion toward the goal key
- **Surface variety**: diminution prevents literal repetition
- **Acceleration**: fragmentation creates a built-in arc

The chain_poc model gets none of these because it assembles different
fragments rather than sequencing one.

---

## The Architecture

Three systems, already existing, connected by a new interface.

```
Serenda                              Andante
─────                              ───────

Subject generator                  Viterbi engine
├─ Kopfmotiv degrees               ├─ costs.py (30+ cost terms)
├─ Kopfmotiv durations             ├─ pathfinder.py (2nd-order DP)
├─ CS degrees (concurrent)         ├─ corridors.py
├─ CS durations (concurrent)       ├─ pipeline.py
├─ SubjectZones.kopfmotiv_end      └─ generate.py
└─ home_key, metre
                                   Figuration system
Episode planner                    ├─ diminutions.yaml (Quantz/CPE Bach)
├─ target_bars                     ├─ rhythm_templates.yaml
├─ from_key → to_key               ├─ Figure dataclass
├─ transposition_interval           └─ selection logic
├─ n_repetitions
└─ fragmentation_schedule

         ┌──────────────────────────┐
         │   Episode Renderer       │
         │                          │
         │  For each repetition:    │
         │   1. Transpose skeleton  │
         │   2. Diminish rhythm     │
         │   3. Viterbi elaborates  │
         │      leader voice        │
         │   4. Viterbi elaborates  │
         │      follower voice      │
         │      against leader      │
         └──────────────────────────┘
```

---

## Step 1: Extract the Paired Skeleton

### Source

The Kopfmotiv is already identified. Given:

```yaml
subject:
  degrees: [1, 5, 4, 3, 2, 4, 7, 1, 2, 4, 1, 5]
  durations: [1/4, 1/8, 1/8, 1/4, 1/16, 1/16, 1/8, 1/8, 1/8, 1/4, 1/4, 1/4]
  pitch_levels: [0, -3, -4, -5, -6, -4, -1, 0, 1, 3, 0, -3]
zones:
  kopfmotiv_end: 4
```

The Kopfmotiv is degrees[0:4] = [1, 5, 4, 3] with durations
[1/4, 1/8, 1/8, 1/4].

### Concurrent CS

Extract the CS notes that sound during the Kopfmotiv's time span.
The Kopfmotiv spans `sum(durations[0:4])` = 3/4 of a whole note.
The CS degrees and durations covering that same time window form
the lower skeleton.

### The Paired Skeleton

```python
@dataclass(frozen=True)
class PairedSkeleton:
    upper_degrees: tuple[int, ...]       # Kopfmotiv degrees
    upper_durations: tuple[Fraction, ...]
    lower_degrees: tuple[int, ...]       # concurrent CS degrees
    lower_durations: tuple[Fraction, ...]
    total_duration: Fraction             # time span of one statement
```

This is similar to Andante's `PairedKernel` but understood as a
**structural skeleton** — the strong-beat anchors — not as literal
notes to replay. The durations define the skeleton's rhythmic
profile, not the final rhythm.

### Multiple Skeletons

The subject provides several candidates:

- **Head** (Kopfmotiv): degrees[0:kopfmotiv_end]. Primary episode
  material. Most recognisable.
- **Tail** (Kadenz): degrees[fortspinnung_end:kadenz_end]. Used for
  variety in later episodes.
- **Full Fortspinnung**: degrees[kopfmotiv_end:fortspinnung_end].
  Longer, for extended episodes.
- **Inverted head**: negate all degree offsets. Standard baroque
  technique for contrasting episodes.

Each skeleton gets paired with the concurrent CS material from the
exposition. The episode planner chooses which skeleton to use per
episode — different episodes use different skeletons for variety
across the piece, not within a single episode.

---

## Step 2: Plan the Sequence

The episode planner determines:

### Repetition Count

`n_repetitions` = ceil(target_bars × bar_length / skeleton.total_duration).
Typically 2-4 for a standard episode of 2-4 bars.

### Transposition Interval

Determined by the key journey (from_key → to_key):

| Direction | Interval | Harmonic effect |
|---|---|---|
| Descending step | -1 | Relaxation. I→vii°→vi→V. Most common. |
| Ascending step | +1 | Tension building. i→ii°→III→iv. |
| Descending fifth | -4 | Circle of fifths. Strong drive. |
| Ascending fourth | +3 | Reverse circle. Rare, for variety. |

### Fragmentation Schedule

Which notes of the skeleton to use per repetition. Encoded as a
list of slice endpoints:

```python
fragmentation_schedule: list[int]  # upper slice end per repetition
```

Example for a 4-note Kopfmotiv over 3 repetitions:

```python
[4, 4, 2]  # full, full, head-only (acceleration)
```

Example for 4 repetitions:

```python
[4, 4, 3, 2]  # full, full, partial, head-only
```

The schedule is determined by phrase position. Early repetitions use
the full skeleton (establishment). Later repetitions truncate
(fragmentation, urgency toward cadence). This is Principle 8:
emphasis requires contrast. The fragmentation IS the contrast.

When the skeleton is truncated to 2 notes, the remaining duration
in that repetition's time slot is filled by free Viterbi material —
no skeleton knots, just the solver drawing a line constrained by
range, key, the other voice, and phrase position. This is not
"padding" — it is genuine free counterpoint, the kind Bach writes
when the motivic material has been stated and the music needs to
arrive somewhere. The Viterbi cost function (contour shaping,
cadence bonus, chord-tone preference) ensures the free material
has direction.

### Voice Assignment

Which voice leads (is elaborated first):

- Default: the voice opposite to the one that just carried the
  subject entry. If soprano had the subject, bass leads the episode.
- This creates natural voice exchange and lets the subject voice
  "rest" with simpler material.

---

## Step 3: Transform the Rhythm

This is the critical step that prevents mechanical repetition.

### The Base Rhythm

The skeleton's durations define the base rhythm: `[1/4, 1/8, 1/8, 1/4]`.
This is the **recognisable** rhythmic profile.

### Diminution

For each repetition, some skeleton notes are **subdivided** — a
crotchet becomes two quavers, a quaver becomes two semiquavers —
while others remain at their original duration.

### Augmentation

In longer pieces, augmentation is equally important: double some or
all durations to create a broader, more spacious statement.
Augmented skeletons can then be **fragmented** — take the first 2-3
notes of the augmented version and sequence those. This produces a
distinct rhythmic character: the augmented fragment sounds stately
where the diminished fragment sounds urgent.

Augmentation and diminution are not mutually exclusive across an
episode. A typical longer episode might use:

- Repetition 1: original rhythm (establishment)
- Repetition 2: diminished (acceleration)
- Repetition 3: augmented head only (broadening, contrast)
- Repetition 4: diminished fragment (urgency toward cadence)

### Rhythmic Transform Vocabulary

| Transform | Duration effect | Character |
|---|---|---|
| Original | Unchanged | Establishment, recognition |
| Diminished (equal split) | d → d/2, d/2 | Scalar fill, energy |
| Diminished (dotted) | d → 3d/4, d/4 | Forward drive |
| Diminished (reverse dot) | d → d/4, 3d/4 | Anticipation |
| Augmented | d → 2d | Breadth, gravity |
| Augmented + fragmented | 2d on first N notes only | Stately opening |

These are data (A003), loaded from YAML, not hardcoded. The initial
implementation needs only original, equal-split, and augmented.
Dotted variants and Andante's full 28K diminution table
(`data/figuration/diminutions.yaml`, indexed by interval, with 20+
attributes per figure) are a must-do extension — the data structures
and selection interface must accommodate them from the start even if
only simple transforms are implemented first.

### The Result

- More grid positions than skeleton notes (diminution), or
- Fewer, longer grid positions (augmentation), or
- Original grid positions (first statement)
- Skeleton degrees sit on the structural positions (the knots)
- Extra positions from subdivision are free for the Viterbi to fill

### Rhythmic Transform Selector

Input: base rhythm, repetition index, total repetitions, phrase
position, other voice's rhythm at this repetition, piece scope
(short/medium/extended).

Output: a transformed rhythm grid — a list of (onset, duration)
pairs.

Rules:

1. **Repetition 1**: original rhythm or minimal diminution. At most
   one note subdivided. The listener must hear the original profile
   clearly to establish the pattern.

2. **Middle repetitions**: diminution or augmentation, chosen to
   contrast with the previous repetition. Never the same transform
   twice consecutively.

3. **Final repetition(s)**: diminished fragments (urgency) or
   augmented fragment (gravity), depending on whether the episode
   drives toward a cadence (diminish) or toward a new entry
   (augment for breadth).

4. **Extended pieces** (scope = "extended"): augmentation is
   expected at least once. Short pieces may use only diminution.

5. **Complementary density**: if the other voice has attacks at
   positions X, prefer transforms that place new attacks at
   positions NOT X. This creates rhythmic interlock rather than
   homophony.

6. **Strong beats intact**: the note on the strongest beat of the
   skeleton retains its original duration (or is subdivided into
   a dotted pair, not equal halves). The strong beat is the anchor
   of recognisability. Under augmentation, the strong beat becomes
   even more prominent.

7. **Minimum subdivision**: 1/16 (semiquaver). No further
   subdivision — 1/32 is virtuosic territory beyond pedagogical
   level.

### Which Notes to Subdivide

Not random. Governed by position within the skeleton:

- **Long notes** are better candidates than short ones (a crotchet
  subdivides naturally; a semiquaver doesn't).
- **Weak-beat notes** are better candidates than strong-beat notes
  (preserves the metric skeleton).
- **Notes preceding a leap** are good candidates (the scalar fill
  smooths the approach to the leap's destination).

### Subdivision Patterns

Handled by the Rhythmic Transform Vocabulary table above. Equal
split and dotted are the initial patterns; Andante's full diminution
table is the extension path.

---

## Step 4: Viterbi Elaborates

### Setup Per Repetition

For repetition `r` at transposition level `t`:

1. **Transpose the skeleton** — add `t * r` to each degree in both
   voices. Wrap within the diatonic scale.

2. **Apply the fragmentation schedule** — use only
   degrees[0:schedule[r]] and their corresponding durations.

3. **Apply rhythmic transform** — apply the selected transform
   (original, diminished, or augmented) to the fragmented base
   rhythm per the transform selector. This produces the rhythm
   grid: a list of (onset, duration) pairs with more, fewer, or
   the same number of positions as the skeleton.

4. **Identify knots** — the structural skeleton positions become
   Viterbi knots (pitch pinned). Positions added by subdivision
   are free (pitch determined by the solver). Under augmentation,
   all positions are knots but with longer durations — the Viterbi
   has less to fill but the musical effect is spaciousness.

5. **Build ExistingVoice** — if this is the follower voice, the
   leader's elaborated notes from this repetition are the existing
   voice context. If this is the leader, any notes from prior
   repetitions that are still sounding provide context.

6. **Set key context** — the local key at this transposition level.
   For descending-step sequence starting in C: repetition 0 = C,
   repetition 1 = the region around Bb/Am, etc. The key_journey
   resolver provides the exact key per repetition.

7. **Set phrase position** — normalised 0→1 across the full episode.
   This modulates the Viterbi cost function: early repetitions get
   contour shaping that stays near the midpoint; later repetitions
   get cadence bonus and tighter stepwise preference.

### Solver Call

```python
notes = generate_voice(
    structural_knots=transposed_knots,
    rhythm_grid=diminished_grid,
    existing_voices=existing,
    range_low=voice_range.low,
    range_high=voice_range.high,
    key=local_key_info,
    voice_id=voice_id,
    beats_per_bar=float(bar_length),
    chord_pcs_per_beat=chord_grid,
    affinity=AffinityContext(
        degree_affinity=subject_degree_weights,
        interval_affinity=subject_interval_weights,
    ),
)
```

The affinity parameters bias the Viterbi toward the subject's
melodic vocabulary — the free positions between knots will prefer
intervals and scale degrees that occur in the subject, making the
elaboration sound thematically connected even where the specific
pitches are new.

### Leader Then Follower

As established in the Viterbi architecture: one voice is elaborated
first (leader), then the other (follower) against the leader's
finished surface. The follower has richer context and tighter
constraints. This is musically correct — the follower is writing
counterpoint.

For episodes, the leader is typically the voice carrying the more
prominent (less fragmented) version of the skeleton. In a standard
descending-step sequence, both voices often carry equally prominent
material; in that case, the upper voice leads (soprano convention
in galant style) unless the brief specifies otherwise.

---

## Step 5: Assemble Repetitions

Each repetition produces a pair of note sequences (leader + follower)
covering `skeleton.total_duration` (or less, if fragmented). These
are concatenated in time, with onsets offset by the cumulative
duration of prior repetitions.

### Overlap Handling

Repetitions are normally contiguous — repetition 2 starts where
repetition 1 ends. No gap, no overlap. The total duration is
`sum(fragmented_duration[r] for r in range(n_repetitions))`.

If the total falls short of target_bars × bar_length, the final
repetition is extended (augmented final note) or a brief link
passage is inserted using Viterbi free-fill (no skeleton, just
smooth voice leading into the next section).

If the total exceeds target_bars, truncate: the last repetition
uses fewer notes from the skeleton. R016 (time-window contract)
applies.

### Cross-Repetition Voice Leading

The last note of repetition r constrains but does not determine the
first note of repetition r+1. The Viterbi sees the previous
repetition's final notes as context — it computes step_cost,
motion_cost, and dissonance_at_departure across the boundary — but
the first note of the new repetition is pinned to the transposed
skeleton knot, not to the previous pitch. The solver ensures smooth
voice leading into that knot via its standard cost function. If the
transposition produces a large interval at the boundary, the solver
pays the leap cost and applies leap recovery in the next free
position — exactly as it would within a phrase.

---

## Step 6: Episode Internal Structure

An episode has three phases, not one. The sequential skeleton
statements are the motivic core; a free connecting passage manages
register; and voice exchange provides textural variety. Not every
episode uses all three — short episodes (2 bars) may have only
the sequential phase — but the planner treats all three as
available tools.

### Phase 1: Sequential Statements

Repetitions 1 through N-1 (or all repetitions in a short episode).
These are the skeleton-driven, transposed, diminished repetitions
described in Steps 1-5. The Kopfmotiv material is recognisable.
The transposition creates harmonic direction. This is the episode's
motivic content.

The sequential phase descends, ascends, or moves by thirds/fifths
according to the transposition interval. It does not attempt to
manage register — it follows the musical direction the form
requires. A descending-step episode descends. That is correct.

### Phase 2: Free Connecting Passage

The final repetition of an episode may be a **free passage** — no
skeleton knots except two endpoints. This is the register
management mechanism.

**The problem it solves.** Sequential transposition accumulates
register drift. A descending subject with descending-step
transposition loses roughly 11 diatonic steps per 4-bar episode
(observed in the demo output). Without correction, the voices
fall below the instrument's tessitura within two episodes.

**Why free material, not skeleton inversion.** Inverting the
Kopfmotiv's pitch levels flips the within-repetition contour but
does not control the between-repetition transposition drift. It
also distorts the most recognisable material in the piece. The
inverted Kopfmotiv is a compositional device for contrasting
episodes — it should be deployed when the form calls for contrast,
not as a side effect of register correction. Free material solves
register directly and idiomatically: Bach ends sequential episodes
with exactly these scalar connecting passages.

**How it works.** The planner sets `fragmentation_schedule[-1] = 0`
for the final repetition. Zero skeleton notes means the entire
repetition is free grid positions. The renderer supplies exactly
two knots:

- **Start knot**: pitch level matching the end of the previous
  repetition (smooth voice leading across the boundary).
- **Target knot**: pitch level computed from the next section's
  starting register. The planner knows the formal plan and can
  look ahead to the next entry's opening octave and degree,
  converted back to pitch-level space.

The solver fills the middle with stepwise motion, guided by
chord-tone preference, contour shaping, and phrase position
(which is now 0.8+ so cadence bonus and stepwise convergence
are active). The result is a directed scalar passage — genuine
free counterpoint, not padding.

**Duration.** One statement span, same as any other repetition.
Roughly one-third of a standard 3-bar episode, or one-quarter
of a 4-bar episode.

**When to use it.** The planner computes a running register
estimate after each episode: starting pitch level + net drift
from (transposition × reps) + skeleton contour. If the estimated
ending position is more than a fifth outside the target register
centre for the next section, the final repetition becomes free.
If the drift is within a fifth, the solver's range constraints
handle it without intervention and the final repetition uses the
normal fragmented skeleton.

**What changes in the renderer.** `_build_knots` currently asserts
`len(degrees) >= 2`. When `fragmentation_schedule[r] == 0`, the
renderer bypasses `_build_knots` and supplies the two endpoint
knots directly. The solver call is otherwise identical — same
rhythm grid (beat-aligned from `_extend_grid`), same range
constraints, same phrase position, same existing-voice context.

**What changes in the planner.** `EpisodeSpec` gains one field:

```python
target_pitch_level: tuple[int, int] | None
    # (upper_pl, lower_pl) at the episode's end.
    # None = no free passage, all reps use skeleton.
    # When set, the last repetition uses these as
    # endpoint knots with fragmentation_schedule[-1] = 0.
```

The planner computes this from the next section in the formal
plan. For the last episode before a cadence, the target is the
cadence's approach register. For an episode before an entry, the
target is the entry's opening octave converted to pitch levels.

**Octave shift remains the safety net.** Per-repetition octave
shift (`_octave_shift_if_needed`) still applies to the sequential
repetitions when transposition pushes individual knots out of
range. The free passage handles the macro drift across sections;
octave shift handles micro drift within a sequence. They compose:
the sequential phase may octave-shift one repetition to stay in
range, and the free phase then connects back to the target
register for the next section.

### Phase 3: Voice Exchange

For episodes of 3+ repetitions, the planner may swap which voice
carries the KM degrees and which carries the CS degrees at a
midpoint repetition. This is standard baroque practice: the
melodic content crosses between voices while each voice stays in
its own register.

**What crosses.** At the exchange point, the upper voice takes the
CS skeleton degrees and the lower voice takes the KM skeleton
degrees — but each voice retains its own register bounds. The
solver fits the swapped material into the original voice's range.
This is what Bach does: the melodic content crosses, the voices
don't.

**Viability check.** Before committing to exchange, the planner
verifies that each skeleton voice's material fits in the target
register. The check is:

```
diatonic_ambitus = max(pitch_levels) - min(pitch_levels)
register_width = (reg_hi - reg_lo) in diatonic steps
viable = diatonic_ambitus <= register_width
```

Both directions must be viable: KM material must fit in the bass
register, and CS material must fit in the soprano register. If
either fails, exchange is skipped for this episode.

**What changes in the renderer.** The existing `exchange_at`
variable in `render_episode` already handles this — when
`leader_voice` flips at `exchange_at`, the material assignment
reverses. `_compute_pl_range` uses `spec.register[voice]`
regardless of which material the voice carries, so the register
stays fixed. The currently disabled code is correct; it needs
only the viability gate from the planner.

**What changes in the planner.** `EpisodeSpec` gains one field:

```python
exchange_at: int | None
    # Repetition index where voices swap material.
    # None = no exchange. Typically repetition_count // 2
    # for episodes with 3+ reps. Set only after viability
    # check passes.
```

**When to use it.** Episodes with 3+ sequential repetitions
(before the free phase, if any). The exchange point is the
midpoint: `repetition_count // 2` for the sequential phase. The
free connecting passage (if present) always uses the post-exchange
assignment — it inherits whatever voice layout the sequential
phase ended with.

**Interaction with the free phase.** The two mechanisms are
independent. An episode might have: 2 sequential reps with
original voice assignment, voice exchange at rep 2, 1 more
sequential rep with swapped assignment, then a free connecting
passage recovering register. Or: 2 sequential reps with no
exchange, then a free passage. Or: 3 sequential reps with
exchange at rep 2, no free passage needed because the drift is
small. The planner chooses each independently based on episode
length and register state.

### Typical Episode Layouts

**2-bar episode (short).** 2 sequential reps, no exchange, no
free passage. Register drift is small (one transposition step).

**3-bar episode (standard).** 2 sequential reps + 1 free
connecting passage. Exchange possible at rep 2 if episode has
enough material. The free passage recovers any drift.

**4-bar episode (extended).** 3 sequential reps with exchange at
rep 2, + 1 free connecting passage. Full toolkit: motivic
statements, textural variety from exchange, register recovery
from free passage.

**4-bar episode, minimal drift.** 3 sequential reps with exchange
at rep 2, final rep fragmented (not free). No register correction
needed because the transposition direction is mild or ascending.

### Running Register Estimate

The planner maintains a cumulative register state across the
formal plan. After each section (entry, episode, cadence), it
records the estimated pitch-level position of each voice at the
section's end. This estimate drives three decisions:

1. Whether the next episode needs a free connecting passage
   (drift exceeds a fifth from the next section's target).
2. The target pitch levels for the free passage endpoint knots.
3. The starting octave for the next section.

The estimate is approximate — the solver may deviate from the
skeleton by a step or two at free positions — but it is accurate
enough for planning. The solver's range constraints enforce the
hard limits; the register estimate guides the soft planning.

---

## What This Replaces

| Deleted | Reason |
|---|---|
| `POC/chain_poc.py` | Superseded by skeleton sequencing |
| Cell assembly model (sliding C+D over A+B) | Wrong compositional model |
| `sounds_nice.md` spec (Tier4) | Viterbi cost function is the quality function |
| `sounds_nice.md` research (Tier5) | Retained as background reading only |
| Cell tables (vertical compat, horizontal chains) | Not needed — consonance inherited from exposition |
| Seam validation (boolean pass/fail) | Not needed — Viterbi produces continuous voice leading |

| Old concept | New concept |
|---|---|
| Cell catalogue (330 independent cells) | Paired skeleton (1 per episode, from Kopfmotiv) |
| No quality gradient (legal = accepted) | 30+ cost terms distinguish good from legal |
| No phrase-position awareness | Viterbi phrase_position parameter modulates costs |
| No rhythmic variety | Transform selector varies rhythm per repetition |
| No recognisability | Skeleton = Kopfmotiv, the most recognisable fragment |

## What This Preserves

| Component | Status |
|---|---|
| Subject generator | Unchanged. Produces Kopfmotiv, CS, zones. *(Corrected 2026-12-07: the kopfmotiv subject generator was deleted 2026-08-19; subjects now come from the DCP library, `counterpoint_solver_legal_set.md`. The skeleton still reads `GeneratedSubjectPair` and `SubjectZones.kopfmotiv_end`, `src/common/domain_subject.py`.)* |
| SubjectZones | Unchanged. Identifies kopfmotiv_end. |
| Andante Viterbi engine | Copied and adapted. No modifications to cost function. |
| Andante cost function | The 30+ cost terms and their tuned constants are the quality function. |

---

## What Is New

### Episode Planner (Sérenda)

Determines per episode: which skeleton, transposition interval,
repetition count, fragmentation schedule, voice assignment. Small
module, ~100 lines.

### Rhythmic Transform Selector (Sérenda)

Chooses the rhythmic transform per repetition: original, diminished,
augmented, or augmented-then-fragmented. Governed by repetition
index, total repetitions, phrase position, piece scope,
complementary density. Small module, ~150 lines. Data-driven (A003):
transform patterns and selection weights in YAML. Interface must
accommodate Andante's full diminution table from the start.

### Episode Renderer (Sérenda → Andante bridge)

For each repetition: transposes skeleton, applies diminution, calls
`generate_voice` twice (leader then follower), concatenates results.
Moderate module, ~200 lines. The bridge between Sérenda's planning
domain (degrees, zones, skeletons) and Andante's execution domain
(MIDI pitches, KeyInfo, Viterbi grids).

### Skeleton Extractor (Sérenda)

Extracts paired skeletons from the subject+CS at zone boundaries.
Small module, ~80 lines. Mostly a reorganisation of data already
available in `GeneratedSubjectPair`.

---

## The sounds_nice Question

The original question was: how do you score assembled episode
material for quality?

The answer: **the Viterbi cost function is the quality function.**
It operates at note level, with full awareness of voice leading,
dissonance, motion, spacing, contour, chord tones, and phrase
position. The total cost of the solved path IS the quality score.
Lower cost = better episode.

The sounds_nice spec (`Tier4_Specs/sounds_nice.md`) is deleted.
The research document (`Tier5_Guides/sounds_nice.md`) is retained
as background reading. The three global metrics identified there —
key fidelity (Krumhansl), tension arc, variety — remain useful as
optional diagnostic checks on finished episodes but are not
load-bearing. The Viterbi cost function does the heavy lifting.

---

## Open Questions

1. ~~**Octave assignment per repetition.**~~ Resolved: see Step 6.
   Per-repetition octave shift (`_octave_shift_if_needed`) handles
   micro drift within sequential phases. Free connecting passages
   handle macro drift across sections. Starting octave per section
   is set by the running register estimate in the planner.

2. **Harmonic grid per repetition.** Each transposition level implies
   a local chord. For descending-step sequence: repetition 0 = I,
   repetition 1 = vii°, repetition 2 = vi, repetition 3 = V. This
   should be passed as `chord_pcs_per_beat` to the Viterbi so it
   can apply `chord_tone_cost`. Derivation is mechanical given the
   transposition level and the key.

3. ~~**Voice exchange at midpoint.**~~ Resolved: see Step 6, Phase 3.
   Exchange swaps which voice carries KM vs CS degrees. Each voice
   stays in its own register. Viability check required: skeleton
   ambitus must fit the target register. The renderer's existing
   `exchange_at` variable handles the mechanics.

4. **Weight learning from corpus.** SolverConfig weights are hand-tuned
   in v1. They could be learned by minimising the divergence between
   the solver's path and Bach's actual note choices. The key insight:
   use Bach's strong-beat chord tones as knots, run the solver on his
   rhythm grids, measure how often it reproduces his free-position
   choices. CMA-ES optimises the ~40 weight floats. ~15 minutes on the
   Threadripper for 15 inventions. (The full design, planned as
   `Tier3_Design/weight_learning.md`, was never written.)

---

## Worked Example

Subject: degrees [1, 5, 4, 3, ...], Kopfmotiv = [1, 5, 4, 3],
durations [1/4, 1/8, 1/8, 1/4].

CS concurrent material (example): degrees [5, 6, 7, 1],
durations [1/4, 1/4, 1/8, 1/8].

Episode: 3 bars, descending step, target key = Am (from C).

### Repetition 1 (C, bar 1)

Skeleton upper: [1, 5, 4, 3] at octave 4.
Skeleton lower: [5, 6, 7, 1] at octave 3.
Diminution: minimal — one note subdivided.
Upper grid: [1/4, 1/16, 1/16, 1/8, 1/4] (second note split).
Knots: positions 0, 2, 3, 4 pinned to [C, G, F, E].
Position 1 free — Viterbi chooses (probably A or B, scalar fill).
Lower grid: [1/4, 1/4, 1/8, 1/8] (unchanged).
Knots: all four pinned.

Viterbi elaborates upper against lower. Result: recognisably the
Kopfmotiv with one added passing tone.

### Repetition 2 (Bb region, bar 2)

Skeleton upper: [7, 4, 3, 2] (transposed down one step).
Skeleton lower: [4, 5, 6, 7] (transposed down one step).
Diminution: moderate — two notes subdivided.
Upper grid: [1/8, 1/8, 1/16, 1/16, 1/8, 1/4] (first and second
notes split).
Knots: positions 0, 2, 4, 5 pinned. Positions 1, 3 free.
Viterbi fills with scalar motion. Different surface, same skeleton.

### Repetition 3 (Am region, bar 3 — fragmented)

Skeleton upper: [6, 3] (first 2 notes only, transposed down two
steps). Fragmented — half the Kopfmotiv.
Skeleton lower: [3, 4] (first 2 CS notes, transposed).
Diminution: aggressive — the long note is split.
Upper grid: [1/8, 1/8, 1/4] (first note split).
Knots: positions 0, 2 pinned. Position 1 free.
Total skeleton: half a bar.

The remaining half-bar is free Viterbi material — no knots, just
the solver drawing a line constrained by range, key, the other
voice, and phrase position (now 0.85+, so cadence bonus is active
and stepwise convergence toward the goal key is rewarded). This
produces directed motion into the cadence without requiring any
additional compositional planning.

Result: three bars that descend from C toward Am, using recognisable
Kopfmotiv material with increasing elaboration and fragmentation.
The listener hears development, not patchwork.

### Alternative: Repetition 3 with augmentation

For a longer episode (4+ bars), repetition 3 might instead use
augmentation:

Skeleton upper: [6, 3] (first 2 notes, transposed).
Transform: augmented — durations doubled.
Upper grid: [1/2, 1/2] (broad, stately).
Total: one full bar. The broader rhythm contrasts with the
diminished repetition 2, providing variety (Principle 8).

Repetition 4 would then return to diminished fragments for the
final push toward the cadence.

---

## Document History

| Date | Change |
|---|---|
| 2026-03-30 | Step 6: episode internal structure — free connecting passages for register management, voice exchange for textural variety. Resolves Open Questions 1 and 3. Renumbers remaining questions. |
| 2026-03-27 | Initial design. Supersedes cell-assembly model. |
| 2026-03-27 | Revisions: free Viterbi material for fragmented tails; augmentation as rhythmic transform alongside diminution; cross-repetition voice leading clarified (constrained, not identical); octave shift for tessitura; copy-and-adapt integration; diminution table interface required from v1. Deletes chain_poc, cells, sounds_nice spec. |
