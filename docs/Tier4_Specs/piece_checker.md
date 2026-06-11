# Spec: piece_checker.py

**Responsibility:** Check a complete rendered piece — the flat
`list[Note]` across all voices that the driver assembles before
writing `.note`/`.mid` — for the hard-fault classes of acceptance
criterion 2 (v1_plan ruling 6), plus the chromatic warrant of the
amended L007/L010 (v1.2). Report every fault; never raise on a
musical fault (D015); never modify anything (D008).

**File:** `src/checker/piece_checker.py`
**Tests:** `tests/piece_checker_test.py` — mutation fixtures; every
check has at least one fixture it must reject (a validator that has
never failed proves nothing).
**CLI:** `tools/check_piece_cli.py` — runs the checker over `.note`
CSV files.

---

## Types

```python
@dataclass(frozen=True)
class PieceSection:
    name:  str
    start: Fraction     # whole-note offset, inclusive
    end:   Fraction     # whole-note offset, exclusive

@dataclass(frozen=True)
class PieceFault:
    kind:   str                # one of PIECE_FAULT_KINDS
    onset:  Fraction
    voices: tuple[int, ...]
    detail: str
```

`PIECE_FAULT_KINDS` (common/constants.py): `parallel_perfect`,
`unprepared_dissonance`, `range`, `spacing`, `section_boundary`,
`unwarranted_chromatic`.

## Function: `check_piece`

```python
def check_piece(
    notes: list[Note],
    metre: tuple[int, int],
    sections: list[PieceSection] | None = None,
    voice_ranges: dict[int, tuple[int, int]] | None = None,
    max_spacing_semitones: int = PIECE_MAX_SPACING_SEMITONES,
    harmonic_grid: HarmonicGrid | None = None,
) -> list[PieceFault]:
```

### `unwarranted_chromatic` (amended L007/L010, OD-1/B2)

Runs only when `harmonic_grid` is given (the driver passes the
plan's grid; the entry planner's realisation gate renders pre-grid
and passes None). For every note: the pitch class must be diatonic
to the slot's `local_key` natural scale, or licensed as a raised
diatonic — `(pc - 1)` listed in the slot's `raised_natural_pcs`
(chord-required leading tones, including tonicised degrees of
secondary dominants), or the melodic-minor 6th in a slot that raises
the 7th. Everything else is one fault per note, voices = the
sounding voice.

Faults come back sorted by (onset, kind, voices) and are logged at
INFO (L016). The caller decides what zero-hard-faults means for its
gate; the checker only reports.

Input invariants (asserted — these are renderer bugs, not musical
faults): non-empty note list, positive durations, monophonic voices
(no overlapping notes within a voice), valid metre denominator,
well-formed non-overlapping sections.

### Common offsets (D013)

For a voice pair, the common offsets are every attack onset of either
voice at which both voices are sounding. All pairwise checks walk
these offsets and compare SOUNDING pitches, not attacked pairs: when
one voice sustains while the other attacks, they share an offset that
is not an attack of the sustaining voice, and attack-only checking
misses what happens there.

### `parallel_perfect` (D013)

At each pair of adjacent common offsets: fault when the semitone
interval class is perfect (0 or 7 mod 12) at both offsets, the class
is the same, and BOTH voices changed pitch in the same direction.
A repeated or sustained pitch in either voice is oblique motion and
never a parallel; contrary motion into a perfect is the hidden-motion
class (R014 rank 6.5), not a hard fault here.

### `unprepared_dissonance` (R015)

At each common offset on a metrical strong beat
(`subject_generator.metre.is_strong_beat_onset`): if the interval
class is not in `PIECE_CONSONANT_SEMITONE_CLASSES` ({0,3,4,7,8,9} —
the fourth is dissonant in two-voice texture, matching the
generators' degree-class standard), the dissonance must be justified
by at least one of the two voices:

- **accented passing/neighbour:** that voice attacks at the offset,
  approached by step (<= 2 semitones, contiguous predecessor) and
  left by step (contiguous successor);
- **suspension:** that voice sustains into the offset and its
  contiguous successor resolves DOWNWARD by step. No exception
  (R015).

Otherwise: fault. Weak-beat dissonances are not checked (D012: never
apply strict rules uniformly across all phrase positions).

### `range`

Every note's concert pitch must lie within its voice's
`(low, high)`. Voices without an entry in `voice_ranges` use
`PIECE_DEFAULT_RANGE` (harpsichord sounding span, 29..89).

### `spacing`

At every common offset of voices adjacent in index order, the gap
must not exceed `max_spacing_semitones` (default
`PIECE_MAX_SPACING_SEMITONES` = 24).

### `section_boundary` (R016)

When sections are provided: a note whose onset falls in no section is
a fault (it should have been dropped by its renderer); a note whose
`onset + duration` crosses its section's `end` is a fault (it should
have been truncated to the boundary). The check verifies the
renderers honoured the time-window contract; it never truncates
anything itself.
