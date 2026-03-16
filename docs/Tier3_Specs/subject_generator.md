# Spec: subject_generator.py

**Responsibility:** Generate a baroque subject and its answer from a
`ResolvedBrief`. Implements the five-layer generation model
(subject_architecture.md §21) and the relaxation protocol (§15).
Returns a `GeneratedSubjectPair`.

**File:** `subject_generator.py`

---

## Constants

```python
MAX_LAYER2_RETRIES:   int = 200   # before escalating to relaxation protocol
MAX_RELAXATION_STEPS: int = 3     # protocol steps before run failure
KOPFMOTIV_SPAN_FUGUE: int = 5     # semitones; stretto=required or expected
KOPFMOTIV_SPAN_INV:   int = 9     # semitones; stretto=optional or none
SAFE_STEP_INTERVALS:  tuple[int, ...] = (1, 2)    # diatonic steps; safe for fugue kopfmotiv
SAFE_LEAP_INTERVALS:  tuple[int, ...] = (3, 4)    # diatonic leaps; safe for fugue kopfmotiv
TONIC_MAX_RECURRENCE: int = 2     # max appearances of degree 1 in non-cadential body
DENSITY_BASE_DURATION: dict[str, Fraction] = {
    "dense":    Fraction(1, 16),   # semiquaver
    "moderate": Fraction(1, 8),    # quaver
    "sparse":   Fraction(1, 4),    # crotchet
}
```

---

## Entry Point: `generate`

```python
def generate(
    brief: ResolvedBrief,
) -> GeneratedSubjectPair:
```

Runs the five-layer model. On Layer 5 failure, applies the relaxation
protocol (§15). Raises `RuntimeError` if all relaxation steps are
exhausted, with a message naming the unsatisfied constraint.

The single `random.Random` instance is constructed once from `brief.seed`
and threaded through all random choices. No module-level random state.

---

## Layer 1: `build_harmonic_skeleton`

```python
def build_harmonic_skeleton(
    brief:      ResolvedBrief,
    length_bars: int,
    rng:        random.Random,
) -> list[str]:
```

Assigns an implied chord to each harmonic-rhythm slot.
`length_bars` is chosen randomly within `brief.subject_length_bars` using
`rng`.

One slot per harmonic-rhythm unit:
- `"bar"`: one slot per bar → `length_bars` slots.
- `"half_bar"`: two slots per bar → `2 * length_bars` slots.
- `"beat"`: four slots per bar (4/4) → `4 * length_bars` slots.

The first slot is always the tonic chord of `brief.home_key`. The last
slot is the dominant or leading-tone chord (preparation for the Kadenz).
Intermediate slots are chosen so that the progression is tonally coherent:
no consecutive dissonant successions (e.g. vii→ii without resolution).
The harmonic vocabulary table (subject_architecture.md §20) is the
reference for valid implied chords at each degree.

Returns a list of Roman numeral strings, one per slot.

Preconditions (assert):
- `length_bars >= brief.subject_length_bars[0]`
- `length_bars <= brief.subject_length_bars[1]`

---

## Layer 2: `select_strong_beat_degrees`

```python
def select_strong_beat_degrees(
    brief:             ResolvedBrief,
    harmonic_slots:    list[str],
    zone_onset:        Fraction,
    zone_end:          Fraction,
    zone:              str,
    rng:               random.Random,
) -> list[int]:
```

For each **metrical** strong beat in `[zone_onset, zone_end)`, selects
a degree that is:
- a member of the implied chord active at that onset (looked up from
  `harmonic_slots` via onset position, not by slot index), and
- consonant at all inversion distances simultaneously (§11 table),
  checked using `_has_consonant_pair` (the interval between the
  selected degree and some chord tone must be in the safe set).

Strong beats are derived from the metre (§9 step 8), not from the
harmonic rhythm. In 4/4, strong beats fall every half-bar (beats 1
and 3). With `harmonic_rhythm=bar`, a 2-bar subject has 2 harmonic
slots but 4 metrical strong beats. Layer 2 produces one degree per
metrical strong beat.

`zone` is `"kopfmotiv"`, `"fortspinnung"`, or `"kadenz"`. Zone
constrains which degrees are available:
- `"kopfmotiv"`: span constraint applies (§15). Degrees that would
  exceed `KOPFMOTIV_SPAN_FUGUE` (or `KOPFMOTIV_SPAN_INV`) from the
  opening degree are excluded.
- `"kadenz"`: closing degree must be 2 or 5 (or degree 1 of the
  dominant when `subject_modulates` is True). Raised degrees 6 and 7
  are available here (law L007).
- `"fortspinnung"`: no additional zone constraints; degrees 6 and 7
  must be in natural form (L007) when mode is minor.

Tonic recurrence constraint (§10): track degree-1 occurrences in the
non-cadential body. Reject any degree-1 selection in the non-cadential
body if it would be the second occurrence before the midpoint of that
body.

Returns one degree per metrical strong beat in the zone.
Raises `ValueError` if no valid degree exists at any onset (signals
Layer 2 exhaustion; caller escalates to relaxation protocol).

---

## Layer 3: `apply_rhythmic_archetype`

```python
def apply_rhythmic_archetype(
    brief:              ResolvedBrief,
    length_bars:        int,
    zone_note_counts:   dict[str, int],
    rng:                random.Random,
) -> dict[str, list[Fraction]]:
```

Fills the beat grid with note durations for each zone, according to
`brief.rhythmic_archetype`:

- `"running"`: fill with equal values. For dense affect, use
  semiquavers (`Fraction(1,16)`). For moderate, quavers (`Fraction(1,8)`).
- `"dotted"`: long-short pairs. Dotted crotchet + semiquaver
  (`Fraction(3,16)` + `Fraction(1,16)`) per half-bar in 4/4.
- `"suspensive"`: quaver + dotted crotchet pairs in Fortspinnung.
  A tie across the barline (ligature) is represented as a note whose
  duration spans the barline; duration = remainder of bar +
  portion of next bar (must be in VALID_DURATIONS; see law L006).
  In practice: crotchet tied to quaver = `Fraction(1,4)` + tied
  `Fraction(1,8)` as two separate notes with the second marked
  `tied=True`. Kadenz returns to straight note values.
- `"mixed"`: Kopfmotiv uses running; Fortspinnung alternates
  running and suspensive by bar.

Returns a dict keyed by zone name (`"kopfmotiv"`, `"fortspinnung"`,
`"kadenz"`, `"codetta"`) mapping to a list of durations.

When `brief.instrument_profile.requires_rest` is True, insert a rest
(duration >= `brief.instrument_profile.breath_unit`) into the
Fortspinnung at a rhythmically natural boundary (before a beat 1 or
beat 3 position). The rest is marked `breath_point=True` in the note
representation. Raise `ValueError` if the Fortspinnung is too short to
accommodate the minimum breath duration.

All durations must be in `VALID_DURATIONS` (law L006). Assert this
before returning.

`zone_note_counts` gives the number of notes needed per zone, derived
from `brief.rhythm_density` and the zone durations. The mapping from
density to base note duration is:

| `rhythm_density` | Base duration | Notes per bar (4/4) |
|------------------|---------------|---------------------|
| `"dense"` | semiquaver `Fraction(1,16)` | 16 |
| `"moderate"` | quaver `Fraction(1,8)` | 8 |
| `"sparse"` | crotchet `Fraction(1,4)` | 4 |

Note counts are independent of the strong-beat count from Layer 2.
Layer 2 produces sparse harmonic anchors; Layer 3 produces a dense
rhythm grid; Layer 4 maps anchors onto the grid and fills gaps.

The function must produce exactly `zone_note_counts[zone]` durations
per zone. Assert lengths match.

**Fortspinnung internal boundary requirement** (subject_architecture.md §18).
The Fortspinnung rhythm must contain at least one note onset that falls
on a metrically strong beat and is not tied from the preceding note,
other than the onset that defines cell B (the last such boundary before
the Kadenz). Assert this before returning the Fortspinnung rhythm. If
the Fortspinnung has too few beats to accommodate both cell B and one
additional internal boundary, raise `ValueError` with message
`"Fortspinnung too short for internal boundary requirement"`; the caller
should retry with a longer `subject_length_bars`.

---

## Layer 4: `fill_weak_beats`

```python
def fill_weak_beats(
    brief:              ResolvedBrief,
    strong_degrees:     list[int],
    rhythm_grid:        dict[str, list[Fraction]],
    harmonic_slots:     list[str],
    rng:                random.Random,
) -> tuple[list[int], list[Fraction]]:
```

Maps the sparse strong-beat anchors from Layer 2 onto the dense note
grid from Layer 3 and fills gaps with passing and neighbour tones.

The rhythm grid (from Layer 3) has many more notes than the strong-beat
list (from Layer 2). The function identifies which note positions in the
grid fall on metrical strong beats (using `_is_strong_beat_onset`),
asserts that count matches `len(strong_degrees)`, places the anchors at
those positions, and fills gaps between consecutive anchors with
stepwise motion.

At each weak-beat position, the degree must:
- resolve by step to the next strong-beat degree (passing tone rule,
  law R015),
- be on a weak beat (not a strong-beat position),
- not create an augmented or diminished melodic interval from the
  preceding note (unless the interval resolves by step, per R014 row 6).

In minor, degrees 6 and 7 must be natural outside the Kadenz (L007).

Returns `(degrees, durations)`: the complete sequence for the whole
subject (all zones concatenated).

---

## Layer 5: `verify_stretto_and_inversion`

```python
def verify_stretto_and_inversion(
    brief:              ResolvedBrief,
    degrees:            list[int],
    durations:          list[Fraction],
    kopfmotiv_end_idx:  int,
) -> bool:
```

Runs two checks and returns True only if both pass.

**Check A — Inversion consonance at all strong beats.**
For each strong-beat position in the complete sequence, verify that the
degree is consonant at every distance in `brief.inversion_distances`
simultaneously, using the table in subject_architecture.md §11.
This check covers the original subject and the tonal answer only.
CS consonance under thematic transforms (inversion, retrograde,
augmentation, diminution) is not checked here; that responsibility
belongs to the development generator, which re-checks using the same
tables.

**Check B — Stretto check.**
Required when `brief.stretto` is `"required"` or `"expected"`.
The stretto window covers `degrees[0:kopfmotiv_end_idx]` (the Kopfmotiv)
against itself offset by `brief.stretto_offset` (subject vs subject),
and then against the tonal answer (when `answer_type == "tonal"`).

For each common offset in the stretto overlap window, compute the
interval between the two voices using `CHECKER_LEAD_REGISTER` and
`CHECKER_CS_REGISTER` (same constants as `subject_checker.py`).
Detect parallel perfect intervals using the same algorithm as
`subject_checker.detect_parallel_faults`. Return False if any fault
is found.

When `brief.stretto` is `"optional"` or `"none"`, Check B always
returns True (stretto not required).

---

## Kopfmotiv templates

When `brief.stretto` is `"required"`, the Kopfmotiv generator does not
select degrees freely: it instantiates from pre-verified interval
templates.

```python
def kopfmotiv_from_template(
    brief:          ResolvedBrief,
    opening_degree: int,
    rng:            random.Random,
) -> list[int]:
```

Safe interval steps for fugue Kopfmotiv:
`SAFE_STEP_INTERVALS + SAFE_LEAP_INTERVALS` = diatonic moves of ±1,
±2, ±3, ±4. Leaps of ±5 or larger are deferred to the Fortspinnung.

A template is a sequence of diatonic interval moves (signed integers).
The function generates a random walk of `kopfmotiv_note_count` steps,
drawing only from the safe interval set, such that:
- The resulting degree sequence does not exceed `KOPFMOTIV_SPAN_FUGUE`
  semitones from `opening_degree`.
- Motion direction changes at least once.
- The closing degree of the Kopfmotiv is a chord tone of the tonic
  or dominant chord (to ensure a clean handoff to the Fortspinnung).

A walk that violates any of these is rejected; a new walk is drawn.
`MAX_LAYER2_RETRIES` attempts before raising `ValueError`.

---

## Countersubject generation

The subject generator produces CS degree and duration sequences as part
of the `GeneratedSubjectPair`. CS generation is sequential
(subject_architecture.md §11): CS1 is generated first, then CS2 when
`len(brief.inversion_distances) == 2`.

### `generate_cs1`

```python
def generate_cs1(
    brief:          ResolvedBrief,
    subject_degrees:   list[int],
    subject_durations: list[Fraction],
    harmonic_slots:    list[str],
    rng:            random.Random,
) -> tuple[list[int], list[Fraction]]:
```

Generates CS1 against the subject. At every metrically strong beat,
selects a degree that is:
- a member of the implied chord (§20 table), and
- consonant at ALL distances in `brief.inversion_distances`
  simultaneously (§11 table).

The CS rhythm interlocks with the subject rhythm: it is not parallel.
Weak beats may use passing and neighbour tones subject to the same
resolution rule as `fill_weak_beats`.

When `brief.subject_modulates` is True, the CS1 harmonic skeleton for
the answer entry is derived from `brief.answer_key_path`, not
`brief.subject_key_path` (subject_architecture.md §11 — modulating
subject).

Preconditions (assert):
- `len(subject_degrees) == len(subject_durations)`
- `len(brief.inversion_distances) >= 1`

Returns `(cs1_degrees, cs1_durations)` with the same total duration as
the subject.

### `generate_cs2`

```python
def generate_cs2(
    brief:          ResolvedBrief,
    subject_degrees:   list[int],
    subject_durations: list[Fraction],
    cs1_degrees:       list[int],
    cs1_durations:     list[Fraction],
    harmonic_slots:    list[str],
    rng:            random.Random,
) -> tuple[list[int], list[Fraction]]:
```

Generated only when `len(brief.inversion_distances) == 2`.
Generates CS2 against both the subject and CS1 simultaneously.
At every metrically strong beat, selects a degree consonant at all
three distances simultaneously: d1, d2, and the implicit third distance
`d2 - d1` (the CS1-vs-CS2 pair — subject_architecture.md §11 triple
counterpoint).

The three distances are derived automatically:
```python
d1, d2 = brief.inversion_distances
all_distances = [d1, d2, d2 - d1]
```

Check consonance at all three before accepting any degree. Reject
candidates that fail any one of the three.

Preconditions (assert):
- `len(brief.inversion_distances) == 2`
- `len(subject_degrees) == len(cs1_degrees)`

Returns `(cs2_degrees, cs2_durations)` with the same total duration as
the subject.

---

## Codetta generation

```python
def generate_codetta(
    brief:          ResolvedBrief,
    kadenz_last_degree: int,
    answer_opening_degree: int,
    rng:            random.Random,
) -> tuple[list[int], list[Fraction]] | None:
```

Called when `brief.codetta` is `"required"`, or when `"optional"` and
the Kadenz closing harmony would produce a dissonance or registral
collision at the answer's entry (tested by checking whether
`kadenz_last_degree` is a chord tone of the answer's opening harmony).

Returns `(degrees, durations)` for the codetta, or `None` when
`codetta == "optional"` and no preparation is needed.

Codetta degrees are voice-leading steps only: scalar motion from the
Kadenz closing degree to a degree that prepares the answer's opening.
No new motivic content. Length: 1–2 bars (`Fraction(1)` to
`Fraction(2)` in 4/4).

---

## Relaxation protocol

```python
def apply_relaxation(
    brief:          ResolvedBrief,
    step:           int,
) -> ResolvedBrief:
```

Applies step `step` (0-based) of the relaxation protocol from
subject_architecture.md §15. Returns a modified `ResolvedBrief`.
Raises `RuntimeError` if `step >= MAX_RELAXATION_STEPS`.

| Step | Action |
|------|--------|
| 0 | Coarsen `harmonic_rhythm` by one step: `beat→half_bar→bar`. |
| 1 | Widen `subject_length_bars[1]` by 1 bar. |
| 2 | Increase `stretto_offset` by one beat (`Fraction(1,4)` in 4/4). At most applied twice (the outer loop in `generate` tracks this). |

After step 2 applied twice without success, `generate` raises
`RuntimeError` naming the unsatisfied constraint.

---

## Zone boundary computation

```python
def compute_zone_boundaries(
    brief:       ResolvedBrief,
    length_bars: int,
) -> SubjectZones:
```

Computes `SubjectZones` from `brief.kopfmotiv_length` and `length_bars`.

- `kopfmotiv_end`: number of notes in `kopfmotiv_length` bars, derived
  from the rhythm grid.
- `fortspinnung_end`: notes up to 1 bar before the Kadenz.
- `kadenz_end`: notes up to end of the last bar before the Codetta
  (or end of the subject if no Codetta).
- `codetta_end`: `None` if no Codetta; otherwise `len(degrees)`.

---

## Answer type detection

```python
def detect_answer_type(
    degrees:        list[int],
    opening_degree: int,
) -> tuple[str, list[tuple[int, int]]]:
```

Returns `(answer_type, mutations)`.

- Iterates the degree sequence from `opening_degree`.
- If the sequence never crosses the tonic-dominant boundary
  (degrees 4–5), returns `("real", [])`.
- If the boundary is crossed once cleanly (degree lands on 4 or 5),
  returns `("tonal", [(mutation_note_idx, delta)])` where `delta`
  adjusts the interval at the mutation point.
- If a leap straddles degrees 4 and 5 without landing on either,
  raises `ValueError("subject has leap crossing tonic-dominant boundary; regenerate")`.
  This is a hard rejection (subject_architecture.md §10).

---

## Tests

### `test_generate_returns_type`
`generate(brief)` with a minimal invention brief returns a
`GeneratedSubjectPair`.

### `test_generate_degrees_in_range`
All degrees in `result.subject_degrees` are in [1, 7].

### `test_generate_durations_valid`
All durations in `result.subject_durations` are in `VALID_DURATIONS`.

### `test_generate_durations_sum_to_bars`
`sum(result.subject_durations)` is a whole number of bars
(`% bar_length == 0`).

### `test_generate_subject_length_in_range`
`total_bars` is within `brief.subject_length_bars`.

### `test_generate_deterministic`
Two calls with the same `ResolvedBrief` (same seed) produce equal
`GeneratedSubjectPair` instances.

### `test_generate_seed_variation`
Two briefs differing only in seed produce different degree sequences
(probabilistic; true for most seed pairs).

### `test_generate_kopfmotiv_span_fugue`
For `stretto=required`, the Kopfmotiv span (max_midi - min_midi over
the Kopfmotiv degrees) is <= `KOPFMOTIV_SPAN_FUGUE` semitones.

### `test_generate_kopfmotiv_span_invention`
For `stretto=optional`, the Kopfmotiv span is <= `KOPFMOTIV_SPAN_INV`.

### `test_generate_kadenz_closing_degree`
The final degree of the Kadenz zone is 2 or 5 (or 1 when
`subject_modulates` is True).

### `test_generate_tonic_recurrence`
In the non-cadential body, degree 1 appears at most `TONIC_MAX_RECURRENCE`
times.

### `test_generate_minor_natural_degrees`
For a minor-mode brief, degrees 6 and 7 in the Kopfmotiv and Fortspinnung
zones are not raised (no augmented sixth or leading tone).

### `test_generate_answer_type_real`
A brief with a degree sequence that never crosses the tonic-dominant
boundary produces `answer_type == "real"`.

### `test_generate_answer_type_tonal`
A brief producing a standard major invention subject has
`answer_type == "tonal"` and non-empty mutations.

### `test_generate_relaxation_coarsens_harmonic_rhythm`
When Layer 5 always fails (achieved by constructing a brief whose
constraints are satisfiable only after relaxation step 0), assert
`generate` still succeeds and `result.subject_durations` reflects
the coarsened harmonic rhythm.

### `test_generate_exhausted_raises`
Construct a brief whose constraints are provably unsatisfiable (e.g.
`stretto=required`, `archetype=sequence`, `subject_length_bars=[1,1]`).
Assert `generate` raises `RuntimeError`.

### `test_detect_answer_type_real`
Degree sequence `[1,2,3,2,1]` with `opening_degree=1`: no
boundary crossing → `("real", [])`.

### `test_detect_answer_type_tonal`
Degree sequence `[1,2,3,4,5,4,5]` with `opening_degree=1`: crosses
at degree 4 → 5 → `("tonal", [(mutation_idx, delta)])`.

### `test_detect_answer_type_leap_crossing_raises`
Degree sequence `[1,2,3,6,7]` with `opening_degree=1`: degree jumps
from 3 to 6, straddling both 4 and 5. Assert `ValueError` raised.

### `test_compute_zone_boundaries_no_codetta`
For a 2-bar 4/4 invention with `kopfmotiv_length=Fraction(1,2)`,
assert `zones.codetta_end is None` and `zones.kadenz_end == len(degrees)`.

### `test_kopfmotiv_from_template_span`
For `stretto=required` and default brief, assert the returned degree
sequence spans at most `KOPFMOTIV_SPAN_FUGUE` semitones.

### `test_fortspinnung_has_internal_boundary`
For any generated subject with `subject_length_bars >= 2`, assert the
Fortspinnung rhythm contains at least one note onset on a metrically
strong beat that is not tied from its predecessor, other than the cell B
boundary (the last such onset before the Kadenz). Verify by scanning
`pair.subject_durations` within the Fortspinnung zone.

### `test_generate_cs1_consonant_at_strong_beats`
For a 2-voice invention brief (`inversion_distances=[7]`), generate a
subject pair and assert that every strong-beat degree in `pair.cs1_degrees`
is consonant with the corresponding subject strong-beat degree at
distance 7, using the §11 table.

### `test_generate_cs2_consonant_all_distances`
For a 3-voice fugue brief (`inversion_distances=[9, 11]`), generate a
subject pair and assert that every strong-beat position satisfies
consonance at all three distances (9, 11, and 2) simultaneously, using
the §11 table for each.

### `test_generate_cs1_independent_of_cs2`
For a 3-voice brief, assert that `pair.cs1_degrees` is generated without
reference to `pair.cs2_degrees` — i.e., calling `generate_cs1` alone
produces the same result as the first half of the full pair generation.
Verify by generating cs1 in isolation and comparing to `pair.cs1_degrees`.
