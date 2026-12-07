# Spec: subject_checker.py

> **SUPERSEDED (Stage F, 2026-09-03).** The `subject_checker` facade and its `_cells`/`_treatments`
> satellites were removed in the Stage F dead-code sweep; only `subject_checker_voices` /
> `subject_checker_pitch` survive as the stretto gate's parallel-fault probe, joined by
> `subject_checker_lockstep` (the diatonic lockstep fault, #0509) and `subject_checker_suspension`
> (the prepared suspension the stretto gate admits, #0511). The live authority
> for the counterpoint checks is `docs/Tier3_Design/counterpoint_solver_legal_set.md`. Kept for
> history; its deletion, planned "after Stage G", is still owed (as of 2026-12-07 no later record
> marks Stage G done, and the file remains here).

**Responsibility:** Detect parallel perfect intervals (unisons, fifths,
octaves) between the subject voice and the CS voice at subject-pair
registration time, across every (treatment, key, stretto_offset)
combination that the skeleton planner might schedule. Produces an
`EntryValidityMap` stored by `SubjectLibrary`. The skeleton planner reads
this map before assigning any (treatment, key) to an entry slot.

**Rationale:** Parallel octaves and fifths within an entry are entirely
predictable from the degree sequences, the key, and the treatment. They
are a property of the (subject, CS) data, not of the rendered output. The
correct fix is to detect them at registration time and let the planner
avoid the faulty combinations, not to patch individual notes after the
fact. This implements D008 (no downstream fixes) and grounds D013
(checking at common offsets, not at attack points of one voice alone).

**File:** `subject_checker.py`

**Relationship to pair rules (pair_rules.md):** This module implements the
registration-time checks for PR-011 (no parallel fifths) and PR-012 (no
parallel octaves/unisons) across all (treatment, key, stretto_offset)
combinations. The pair-design rules define additional voice-pair constraints
that are checked at different stages:

- PR-020 (no fifths at Jv = -7 on strong beats): enforced at CS generation
  time by the CP-SAT solver in sg_solver.py, not at registration time.
- PR-015 (hidden fifths/octaves): soft rule; enforced as a penalty in the
  solver, not checked here.
- PR-017 (cross-relations): soft rule; enforced as a penalty in the solver.
- PR-043 (CS vs incoming subject at stretto offsets): enforced at CS
  generation time and validated by `score_pair_quality` in sg_objective.py.

The subject_checker's scope is post-generation registration-time validation.
The pair-design rules are enforced at generation time by the solver.

---

## Terminology

- **Common offset:** A time point at which both voices are simultaneously
  sounding. A note sounds from its onset up to (but not including) its
  onset plus its duration. Common offsets are found at the attack point of
  either voice, wherever the other voice also has a sounding note at that
  moment (D013).
- **Perfect interval:** A MIDI semitone distance whose value mod 12 is 0
  (unison or octave) or 7 (perfect fifth, simple or compound). Diminished
  fifths (6 semitones mod 12) are not perfect and are not checked here.
  Perfect fourths (5 semitones mod 12) are not flagged — parallel fourths
  are acceptable in two-voice baroque counterpoint.
- **Parallel motion into a perfect interval:** At two consecutive common
  offsets, both voices move in the same MIDI direction (both pitches rise
  or both fall) and the interval at the later offset is perfect.

---

## Reference Registers

The checker needs actual MIDI pitches to determine motion direction
(degree comparison is unreliable at scale boundaries, e.g. degree 7 to
degree 1 is upward by scale degree but downward in pitch). It uses fixed
reference registers — the same mechanism as `assign_octaves` in the
planner, but with constants that approximate the mid-arc register rather
than the bar-specific register. This is static analysis, not
planning-time pitch assignment.

```python
CHECKER_LEAD_REGISTER:  tuple[int, int] = (60, 74)   # C4 to D5
CHECKER_CS_REGISTER:    tuple[int, int] = (43, 57)   # G2 to A3
```

These are module-level constants. The exact values are conservative
mid-arc estimates; the checker's purpose is to detect faults that are
invariant under octave transposition, which they are: if degree sequence
X produces a parallel octave at these registers, it will produce a
parallel octave (or parallel double-octave) at any other register
assignment for the same pair.

**Perfect-interval detection uses mod 12:** `interval_st % 12 in {0, 7}`.
A fifth may span one octave (interval_st=7) or two (interval_st=19); both
are caught by mod 12. An octave may be simple (12) or compound (24);
both are caught.

```python
PERFECT_INTERVALS_MOD12: frozenset[int] = frozenset({0, 7})
```

---

## Data Types

### `VoiceEvent`

```python
@dataclass(frozen=True)
class VoiceEvent:
    onset:  Fraction  # beat offset from section start (Fraction(0) = first beat)
    end:    Fraction  # onset + duration; note sounds over [onset, end)
    degree: int       # 1-based diatonic degree in the local key
    midi:   int       # MIDI pitch, computed via assign_octaves with reference register
```

`midi` is computed once at construction time using `assign_octaves` with
the appropriate reference register (`CHECKER_LEAD_REGISTER` for voice A,
`CHECKER_CS_REGISTER` for voice B) and `raise_degree_7=False` throughout
(see **Minor-key convention** below).

### `IntervalPoint`

```python
@dataclass(frozen=True)
class IntervalPoint:
    onset:       Fraction  # time of this common offset
    interval_st: int       # actual MIDI semitone distance: abs(midi_a - midi_b)
                           # unambiguous: 12 = octave, 7 = fifth, 19 = 5th+octave, etc.
    dir_a:       int       # direction of voice A from previous offset: +1, 0, or -1
    dir_b:       int       # direction of voice B from previous offset: +1, 0, or -1
```

Direction for voice X at index i:
```python
if i == 0:
    dir_x = 0
else:
    prev_midi = midi of voice X at common_offsets[i-1]
    curr_midi = midi of voice X at common_offsets[i]
    if curr_midi > prev_midi:   dir_x = +1
    elif curr_midi < prev_midi: dir_x = -1
    else:                       dir_x =  0
```

For the first common offset, `dir_a` and `dir_b` are both 0.

### `ParallelFault`

```python
@dataclass(frozen=True)
class ParallelFault:
    onset_from:     Fraction        # onset of the earlier common offset
    onset_to:       Fraction        # onset of the later common offset
    interval_st:    int             # actual MIDI semitone distance at onset_to
                                    # e.g. 12 = octave, 7 or 19 = fifth
    treatment:      str
    key:            str
    stretto_offset: Fraction | None # None for non-stretto treatments
```

`interval_st` is the raw MIDI distance (`abs(midi_a - midi_b)`), not
folded or reduced. It is unambiguous: 12 means a simple octave, 24 means
a double octave, 7 or 19 means a fifth. The caller inspects
`interval_st % 12` to classify, or reads the value directly.

### `EntryValidityMap`

```python
@dataclass(frozen=True)
class EntryValidityMap:
    faults: tuple[ParallelFault, ...]  # all detected faults, sorted by onset_from
```

The skeleton planner queries this by filtering `faults` on
`(treatment, key, stretto_offset)`. A combination is clean if the
filtered list is empty.

---

## Minor-key convention

The checker sets `raise_degree_7 = False` for all notes. The raised
leading tone in minor is a cadential device; it does not appear in
subject or CS degree sequences for structural scale passages. Applying it
here would produce incorrect MIDI pitches for non-cadential contexts and
generate spurious or missed faults. If a future subject contains an
explicit raised 7th in its degree sequence, that should be represented as
a separate degree token, not inferred from key and `raise_degree_7`.

---

## Functions

### `build_voice_events`

```python
def build_voice_events(
    degrees:        list[int],
    durations:      list[Fraction],
    onset_offset:   Fraction,
    key:            str,
    reference_reg:  tuple[int, int],
) -> list[VoiceEvent]:
```

Builds the event sequence for one voice.

Preconditions (assert before use):
- `len(degrees) == len(durations)`
- All degrees in [1, 7]
- All durations > Fraction(0)
- `onset_offset >= Fraction(0)`

Assigns MIDI pitches by calling `assign_octaves(degrees, key, reference_reg)`
once to get the octave list, then calls `degree_and_octave_to_midi` for
each note with `raise_degree_7=False`.

Returns one `VoiceEvent` per note, with:
- `onset = onset_offset + sum(durations[:i])` for note index i
- `end = onset + durations[i]`
- `degree = degrees[i]`
- `midi` as above

Result is sorted ascending by onset (guaranteed by construction; no sort
needed).

### `find_common_offsets`

```python
def find_common_offsets(
    events_a: list[VoiceEvent],
    events_b: list[VoiceEvent],
) -> list[Fraction]:
```

Returns all time points at which both voices are simultaneously sounding,
sorted ascending and deduplicated.

Algorithm:
1. Collect all attack onsets from both voices into a single set.
2. For each candidate onset t, check whether voice A has a sounding note
   (`event.onset <= t < event.end`) AND voice B has a sounding note by
   the same criterion.
3. Return the sorted list of onsets satisfying both conditions.

This implements D013: common offsets include sustain-overlap points, not
just mutual attack points.

### `compute_interval_sequence`

```python
def compute_interval_sequence(
    events_a:       list[VoiceEvent],
    events_b:       list[VoiceEvent],
    common_offsets: list[Fraction],
) -> list[IntervalPoint]:
```

For each onset in `common_offsets`, find the sounding event in each voice
(the unique event covering that onset), compute `interval_st` as
`abs(event_a.midi - event_b.midi)`, and compute direction from the
previous offset's MIDI values.

Assert: every onset in `common_offsets` has exactly one covering event
in each voice (no simultaneous attacks within a single voice, which
would be a subject data error caught earlier by `validate_pair`).

### `detect_parallel_faults`

```python
def detect_parallel_faults(
    points:         list[IntervalPoint],
    treatment:      str,
    key:            str,
    stretto_offset: Fraction | None,
) -> list[ParallelFault]:
```

Scans `points` pairwise (consecutive pairs). For each pair
(p_prev, p_curr):

- If `p_curr.interval_st % 12` is in `PERFECT_INTERVALS_MOD12`
- AND `p_curr.dir_a == p_curr.dir_b`
- AND `p_curr.dir_a != 0`

then append a `ParallelFault(onset_from=p_prev.onset, onset_to=p_curr.onset,
interval_st=p_curr.interval_st, treatment=treatment, key=key,
stretto_offset=stretto_offset)`.

The first element of `points` cannot be a fault. Start scan from index 1.

### `check_treatment`

```python
def check_treatment(
    pair:           SubjectPair,
    treatment:      str,
    key:            str,
    stretto_offset: Fraction | None,
) -> list[ParallelFault]:
```

Builds degree/duration sequences for each voice under the given
treatment, calls `build_voice_events` with the appropriate reference
register per voice, then calls `find_common_offsets`,
`compute_interval_sequence`, `detect_parallel_faults`.

Treatment dispatch:

**statement:**
- Voice A (lead): `pair.subject_degrees`, `pair.subject_durations`,
  onset=0, `CHECKER_LEAD_REGISTER`
- Voice B (CS): `pair.cs_degrees`, `pair.cs_durations`,
  onset=0, `CHECKER_CS_REGISTER`
- Assert `stretto_offset is None`

**inversion:**
- Anchor = `pair.subject_degrees[0]`
- Inverted degrees: `[((2 * anchor - d - 1) % 7) + 1 for d in pair.subject_degrees]`
- Voice A (lead): inverted degrees, `pair.subject_durations`,
  onset=0, `CHECKER_LEAD_REGISTER`
- Voice B (CS): `pair.cs_degrees`, `pair.cs_durations`,
  onset=0, `CHECKER_CS_REGISTER`
- Assert `stretto_offset is None`

**stretto:**
- Voice A (lead): `pair.subject_degrees`, `pair.subject_durations`,
  onset=0, `CHECKER_LEAD_REGISTER`
- Voice B (imitator): `pair.subject_degrees`, `pair.subject_durations`,
  onset=`stretto_offset`, `CHECKER_CS_REGISTER`
- Assert `stretto_offset is not None`
- Notes of B beyond the entry window (onset >= total subject duration)
  are included; `find_common_offsets` naturally limits overlap to the
  window where both voices sound.

**Scope of this checker.** CS consonance under thematic transforms
(inversion, retrograde, augmentation, diminution) is not checked here.
This checker covers statement and stretto treatments only — combinations
where the subject's original degree sequence is in play. Transformed
entries in development sections re-check consonance using the same
invertibility tables; that responsibility belongs to the development
generator.

**All other treatments** are not currently checked. Return empty list.
This is a scope boundary, not a limitation. When further treatments are
specced, add a dispatch arm here and add tests.

### `compute_cell_stretch_map`

```python
def compute_cell_stretch_map(
    pair: SubjectPair,
) -> CellStretchMap:
```

Computes the safe (transposition, delay) pairs for cell A and cell B of the subject.
Returns a `CellStretchMap`.

**Cell extraction.**

*Cell A* is the Kopfmotiv: the first N notes of the subject whose cumulative duration
equals `kopfmotiv_length`, where `kopfmotiv_length` is derived as:
- If `pair.stretto_offsets` is non-empty: `pair.stretto_offsets[0][0]` (the first
  listed offset, which is the intended stretto delay and equals the Kopfmotiv length
  by §15 of subject_architecture.md).
- Otherwise: sum durations until 4 notes have been included (fallback for subjects
  without viable stretto).

Count notes until `sum(pair.subject_durations[:n]) >= kopfmotiv_length`; use that `n`
as `kopfmotiv_end`.

*Cell B* is extracted using the §18 algorithm (subject_architecture.md §18):
1. Start at the last note of the subject (excluding any codetta — the subject is
   assumed to end at the Kadenz closing note; the checker has no zone information).
2. Working backwards from the final note, find the last note whose onset from the
   start of the subject falls on a metrical strong beat and is not tied from its
   predecessor. Use `pair.bar_length` and `STRONG_BEAT_OFFSETS` (derived from
   `pair.bar_length`) to identify strong beats.
3. Cell B = degrees and durations from that boundary to the end of the subject.
4. If no such boundary is found, or if the cell is shorter than `Fraction(1, 4)`,
   set `cell_b_clean = None`.

**Candidate delays and transpositions.**

```python
CANDIDATE_DELAYS: tuple[Fraction, ...] = (
    Fraction(1, 4),   # one beat (4/4)
    Fraction(1, 2),   # half bar (4/4)
    Fraction(3, 4),   # three beats (4/4)
    Fraction(1, 1),   # full bar (4/4)
)
CANDIDATE_TRANSPOSITIONS: tuple[int, ...] = (-4, -3, -2, -1, 1, 2, 3, 4)
```

Both are module-level constants.

**Check procedure for each cell.**

For each combination `(t, d)` from `CANDIDATE_TRANSPOSITIONS × CANDIDATE_DELAYS`:
1. Build `events_a` from the cell degrees and durations, onset=`Fraction(0)`,
   key=`"C"` (key-neutral check — diatonic interval structure is key-invariant),
   register=`CHECKER_LEAD_REGISTER`.
2. Produce transposed degrees: `[((deg - 1 + t) % 7) + 1 for deg in cell_degrees]`.
3. Build `events_b` from the transposed degrees, same durations, onset=`d`,
   register=`CHECKER_CS_REGISTER`.
4. Call `find_common_offsets(events_a, events_b)`. If empty, skip (no overlap —
   the delay exceeds the cell duration; still clean by definition; do not add).
5. Call `compute_interval_sequence` and `detect_parallel_faults` with
   treatment=`"cell_stretto"`, key=`"C"`, stretto_offset=`d`.
6. If no faults returned, add `(t, d)` to the clean set.

Note: only the overlap window (common offsets) is checked. Positions where only
one voice is sounding are not vertical interval positions and produce no faults.

Return `CellStretchMap(cell_a_clean=frozenset(a_clean), cell_b_clean=frozenset(b_clean) if b_extracted else None)`.

---

### `check_pair`

```python
def check_pair(
    pair: SubjectPair,
    keys: list[str],
) -> EntryValidityMap:
```

Runs `check_treatment` for every combination of:
- treatment in `{"statement", "inversion"}`, each key in `keys`,
  `stretto_offset=None`
- treatment `"stretto"`, each key in `keys`, each stretto offset from
  `pair.stretto_offsets` (the Fraction component of each tuple)

If `pair.stretto_offsets` is empty, no stretto combinations are checked.

Accumulates all faults, deduplicates, sorts by `(onset_from, treatment, key)`,
and returns `EntryValidityMap(faults=tuple(sorted_faults))`.

---

## Integration with SubjectLibrary

`SubjectLibrary.load` calls `check_pair` and `compute_cell_stretch_map` for each
loaded subject, passing `CANONICAL_KEYS`. Both results are stored alongside
the `SubjectPair`.

New methods on `SubjectLibrary`:

```python
def get_validity(name: str) -> EntryValidityMap:
def get_cell_stretch_map(name: str) -> CellStretchMap:
```

Both raise `KeyError` if the subject name is not found.

```python
CANONICAL_KEYS: list[str] = [
    "C", "G", "D", "A", "E", "F",
    "Am", "Em", "Bm", "Dm", "Gm",
]
```

---

## Integration with skeleton planner

Before assigning a (treatment, key) combination to an entry slot:

```python
validity = library.get_validity(subject_name)
faults = [
    f for f in validity.faults
    if f.treatment == treatment
    and f.key == key
    and f.stretto_offset == stretto_offset
]
if faults:
    # select fallback treatment or key; log warning (L021)
```

If no clean combination exists for a required slot, the planner logs
a warning using the L021 brief-fallback format and proceeds with the
least faulty option (fewest faults). It does not abort (D015).

---

## Tests

### `test_build_voice_events_basic`
Build events for degrees [5, 4, 3], durations [1/4, 1/4, 1/4], onset 0,
key "C", register CHECKER_LEAD_REGISTER. Assert three events at onsets
0, 1/4, 1/2. Assert MIDI values are G4=67, F4=65, E4=64 (nearest in
register to centre 67).

### `test_build_voice_events_onset_offset`
Build events with onset_offset=Fraction(1). Assert first event onset==1.

### `test_find_common_offsets_simultaneous`
Voice A: one note [0, 1). Voice B: one note [0, 1). Assert common
offsets == [Fraction(0)].

### `test_find_common_offsets_sustain_overlap`
Voice A: note [0, 1). Voice B: note [1/4, 1). Assert common offsets
include Fraction(1, 4) and exclude Fraction(0) (B not yet sounding).

### `test_find_common_offsets_no_overlap`
Voice A: note [0, 1/4). Voice B: note [1/4, 1/2). Assert common
offsets is empty.

### `test_compute_interval_octave`
Two voices with MIDI 67 and 55 (interval 12). Assert `interval_st == 12`
and `interval_st % 12 == 0`.

### `test_compute_interval_fifth`
Voices at MIDI 67 and 60 (interval 7). Assert `interval_st == 7` and
`interval_st % 12 == 7`.

### `test_detect_parallel_octaves`
Two IntervalPoints: interval_st=12 at both, dir_a=+1, dir_b=+1 at
second. Assert one ParallelFault with interval_st=12.

### `test_detect_parallel_fifths`
Two IntervalPoints: interval_st=7 at both, dir_a=-1, dir_b=-1 at
second. Assert one ParallelFault with interval_st=7.

### `test_detect_no_fault_contrary`
Two IntervalPoints: interval_st=12 at second, dir_a=+1, dir_b=-1.
Assert no fault (contrary motion).

### `test_detect_no_fault_fourth`
interval_st=17 (compound fourth; 17 % 12 = 5, not in {0,7}).
dir_a=+1, dir_b=+1. Assert no fault (parallel fourths are not errors).

### `test_detect_no_fault_diminished_fifth`
interval_st=6 (diminished fifth; 6 % 12 = 6, not in {0,7}).
dir_a=+1, dir_b=+1. Assert no fault.

### `test_check_treatment_statement_parallel_octave`
Construct a minimal pair where subject_degrees=[5, 3] and
cs_degrees=[5, 3], both with equal durations [1/4, 1/4], in key "C".
Both voices move from degree 5 to degree 3 together (G→E in soprano,
G→E in bass). At the reference registers, MIDI values will be in
different octaves but same pitch class, so interval_st % 12 == 0 and
both directions equal. Assert one ParallelFault returned with
interval_st % 12 == 0.

### `test_check_treatment_inversion_detects_fault`
Run check_treatment with treatment="inversion", key="G" on subject09
loaded from YAML. Assert at least one ParallelFault returned.

### `test_check_treatment_stretto_no_overlap`
check_treatment with treatment="stretto" and a stretto_offset equal to
the total subject duration (no temporal overlap). Assert empty fault list.

### `test_check_pair_subject09`
Run check_pair on subject09 with keys=["C", "G", "Am"]. Assert the
EntryValidityMap contains:
- At least one fault with treatment="inversion", key="G" (bar-8 faults)
- At least one fault with treatment="stretto", key="C",
  stretto_offset=Fraction(1,2) (bar-16 faults)
Assert no fault with treatment="statement", key="C" (statement in C is
clean for subject09).

### `test_library_get_validity`
Load SubjectLibrary from a directory containing subject09. Assert
get_validity("subject09") returns an EntryValidityMap instance and that
calling it twice returns the same object (not recomputed).

### `test_library_get_validity_unknown`
Assert get_validity("nonexistent") raises KeyError.

### `test_compute_cell_stretch_map_returns_type`
`compute_cell_stretch_map(pair)` returns a `CellStretchMap`.

### `test_compute_cell_stretch_map_cell_a_nonempty`
For any subject with a non-trivial Kopfmotiv (not just repeated tonic), assert
`cell_stretch_map.cell_a_clean` is non-empty: at least one (transposition, delay) pair
is clean.

### `test_compute_cell_stretch_map_cell_a_rejects_parallels`
Construct a cell whose degree sequence [1, 1, 1] with equal durations would produce
a parallel octave at any transposition by a fifth (+4) at delay `Fraction(1, 2)`.
Assert `(4, Fraction(1, 2))` is not in `cell_a_clean`.

### `test_compute_cell_stretch_map_cell_b_none_when_short`
Construct a pair whose subject has no extractable cell B (all notes tied or subject
too short for a second metrical boundary). Assert `cell_stretch_map.cell_b_clean is None`.

### `test_compute_cell_stretch_map_subject09`
Run `compute_cell_stretch_map` on subject09. Assert `cell_stretch_map.cell_a_clean`
contains at least one clean (transposition, delay) pair and does not contain pairs
that produce known parallel faults (verified by running the check manually for
transposition=+3, delay=Fraction(1,2)).

### `test_library_get_cell_stretch_map`
Load SubjectLibrary from a directory containing subject09. Assert
`get_cell_stretch_map("subject09")` returns a `CellStretchMap` instance.

### `test_library_get_cell_stretch_map_unknown`
Assert `get_cell_stretch_map("nonexistent")` raises `KeyError`.
