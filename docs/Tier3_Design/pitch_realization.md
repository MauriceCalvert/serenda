# Pitch Realization Specification

Status: DRAFT — pending review before integration into normative tier.

## 1. Problem Statement

The generation pipeline produces abstract degree sequences (1-7) with
cumulative diatonic pitch levels. The rendering layer converts these to
concrete MIDI pitches. The contract between them is incomplete:

- Tessitura compliance is not guaranteed (pitches may exceed instrument range).
- Voice separation is not guaranteed (voices may cross or collide).
- Cross-key consonance is not validated (CS checked against subject, not answer).
- Octave placement for transposed voices has no principled rule.

Each of these has produced audible faults in exordium output. This spec
defines the complete rule set, with proofs, that eliminates all five gaps.

---

## 2. Definitions

**Degree** `d`: integer in [1, 7]. Represents a diatonic scale step.

**Pitch level** `pl`: signed integer. Cumulative diatonic offset from a
voice's opening note. `pl[0] = 0` by definition. Computed as:
`pl[k] = pl[k-1] + degree_distance(d[k-1], d[k])`.

**Absolute diatonic position** `pos`: `pos = O * 7 + (d - 1)`, where O is
the octave. Uniquely determines a diatonic pitch in any key. For a voice
with opening degree D at octave O: `pos[k] = O * 7 + (D - 1) + pl[k]`.

**MIDI pitch** `m`: `m = (pos // 7 + 1) * 12 + pc`, where
`pc = (root_pc + scale[pos % 7]) % 12`. Deterministic given (pos, key).

**Tessitura** `T`: a closed MIDI interval [lo, hi] defined by the
instrument actuator for a given voice's hand assignment.

**Diatonic tessitura bounds** `[pl_lo, pl_hi]`: the range of pitch levels
such that every rendered MIDI pitch is within T. These are key-dependent.

**Consonant semitone intervals** (mod 12): {0, 3, 4, 5, 7, 8, 9}.
Equivalently: unisons, minor/major thirds, perfect fourths, perfect fifths,
minor/major sixths. Note: the perfect fourth (5) is consonant in
two-voice texture when the lower voice is not the bass.

**Consonant diatonic intervals** (mod 7): {0, 2, 4, 5}. These are unison,
third, fifth, sixth. CAVEAT: diatonic class 4 includes both the perfect
fifth (7 semitones, consonant) and the diminished fifth (6 semitones,
dissonant). See Rule 4.

---

## 3. Axioms (from laws.md)

- **L025**: Every MIDI pitch is computed from an explicit
  (degree, octave, key) tuple. No proximity inference.
- **R014 Tier 1**: Instrument range is a hard invariant, never relaxed.
- **R014 Tier 2**: Voice crossing forbidden except intentional inversion.
- **D010**: Guards detect, generators prevent.
- **D011**: Voice-agnostic generation; no soprano/bass branching.
- **X001**: No post-realization pitch adjustment.

---

## 4. Rules

### Rule 1: Tessitura by Construction

**Statement.** The solver must constrain pitch levels such that every
rendered MIDI pitch falls within the instrument's tessitura T = [lo, hi].

**Mechanism.** Before calling the solver, the caller computes
`pl_lo` and `pl_hi` from T, the voice's opening position, and the key:

```
base_pos = O * 7 + (D - 1)

pl_hi = max pl such that for ALL degrees d in [1,7]:
    pos = base_pos + pl
    if (pos % 7) + 1 == d:
        midi(pos, key) <= hi

pl_lo = min pl such that for ALL degrees d in [1,7]:
    pos = base_pos + pl
    if (pos % 7) + 1 == d:
        midi(pos, key) >= lo
```

In practice, this simplifies to: walk the scale upward from base_pos
until the MIDI pitch exceeds `hi`; the number of steps is `pl_hi`.
Walk downward until MIDI pitch falls below `lo`; the (negative) count
is `pl_lo`.

The solver constrains: `pl[k] >= pl_lo` and `pl[k] <= pl_hi` for all k.

**Proof.** Let `pos[k] = base_pos + pl[k]`. Since `pl_lo <= pl[k] <= pl_hi`,
we have `base_pos + pl_lo <= pos[k] <= base_pos + pl_hi`. By construction
of pl_lo and pl_hi, every MIDI pitch at every diatonic position in
[base_pos + pl_lo, base_pos + pl_hi] is within [lo, hi]. Therefore
`midi(pos[k], key)` is within T. QED.

**Edge case: opening pitch outside T.** If `midi(base_pos, key) < lo` or
`midi(base_pos, key) > hi`, the opening position is invalid. This is an
assertion failure in the brief/voice-placement layer, not in the solver.

**Edge case: pl_lo > pl_hi.** Impossible if the opening pitch is within T,
because pl=0 is within both bounds (the opening pitch is in range, so
pl=0 is valid). Therefore pl_lo <= 0 <= pl_hi, so pl_lo < pl_hi.

**Edge case: key-dependent semitone variation.** A diatonic step spans
either 1 or 2 semitones depending on position in the scale. The
walk-the-scale computation accounts for this because it evaluates actual
MIDI values, not estimated semitone counts.

**Replaces.** `SOLVER_MAX_SPAN_DIATONIC`, `CS_MAX_DESCENT_DIATONIC`, and
all register parameters. These constants encode implicit assumptions
about key and starting position; the walk-the-scale computation makes
them explicit and correct for every case.

---

### Rule 2: Voice Placement

**Statement.** Each voice in a multi-voice texture has an explicit
opening degree and opening octave. These are determined by:

1. The **subject voice** opens at (brief.opening_degree, brief.opening_octave).
   This is the brief's contract; no computation needed.

2. The **answer voice** opens at (answer_degrees[0], answer_octave), where
   answer_octave is determined by the voice assignment:
   - **Invention (answer_interval=8):** answer_octave = opening_octave - 1.
     The answer enters one octave below in the same key.
   - **Fugue (answer_interval=5):** answer_octave = opening_octave - 1.
     The answer enters in the dominant key at the octave below. Since
     the dominant key's degree 1 is a fifth above the home key's degree 1,
     the net effect is the answer sounds approximately a fourth below the
     subject, which is the standard fugal convention.

3. The **CS voice** opens at (cs1_degrees[0], brief.opening_octave).
   The opening octave is the brief's contract, same as the subject.
   Rule 1's tessitura bounds guarantee that the solver only produces
   pitch levels whose rendered MIDI pitches are within instrument range.
   No octave computation or adjustment is needed — the solver handles it.

**Proof.** The opening position is fully determined by the brief. Rule 1
constrains pitch levels to [pl_lo, pl_hi] computed from the instrument
range, key, and opening position. Every pitch level the solver can
produce maps to a MIDI pitch in range. If the opening position itself is
outside the instrument range, that is an assertion failure in the brief
— no valid voice exists at that position. QED.

**Edge case: opening position near tessitura boundary.** If the CS opens
near the top of the instrument range (e.g., B5 in G major, 6 semitones
below the harpsichord ceiling), the upper bound pl_hi will be small,
constraining the CS to a narrow ascending range. This may make the solver
infeasible, which is correct — it means no CS can be written for this
subject in this key within this instrument's range. The pipeline rejects
the subject and tries the next candidate.

---

### Rule 3: Same-Key Rendering

**Statement.** All voices sounding simultaneously must be rendered in the
same key. Degree-space consonance is valid only within a single diatonic
system.

**Rationale.** The solver validates consonance as `(d_a - d_b) % 7` in
`CONSONANT_INTERVAL_CLASSES`. This diatonic interval maps to a specific
semitone interval only when both degrees are interpreted in the same scale.
If voice A is in key K1 and voice B is in key K2, the diatonic interval
`(d_a - d_b) % 7` has no defined semitone meaning.

**Mechanism.** The rendering layer determines a single key for each
temporal section:
- **Exposition bar 1-2 (subject solo):** home_key.
- **Exposition bar 3+ (answer + CS):** answer_key for fugue;
  home_key for invention.

All voices in a section render in that section's key.

**Proof.** Within a single key K, the diatonic interval `(d_a - d_b) % 7`
maps to a deterministic semitone interval via the scale's interval
structure. If this diatonic interval is in CONSONANT_INTERVAL_CLASSES,
the semitone interval is consonant — with one exception handled by Rule 4.
Therefore, the solver's consonance guarantee transfers to semitone space
within a single key. QED.

**Edge case: the subject was generated in home_key but renders in
answer_key.** The CS was validated against the subject in the home key's
degree space. When both CS and answer render in the answer key, the
degree-space intervals are preserved because the degree sequences are
identical — only the pitch-class mapping changes. Consonance depends on
`(d_a - d_b) % 7`, which is key-independent. Therefore the solver's
consonance guarantee holds in any key. QED.

---

### Rule 4: Diminished Fifth Guard

**Statement.** Diatonic interval class 4 (the "fifth") includes the
diminished fifth (degrees 7-4 or 4-7), which is 6 semitones (tritone)
and dissonant. The solver must detect and flag this specific case on
strong beats.

**Mechanism.** After the solver computes allowed degrees for a strong beat
(Step 2), apply an additional filter:

```
for each fixed voice fv:
    fv_deg = degree sounding at this onset
    for a in allowed:
        interval = (fv_deg - a) % 7
        if interval == 4:  # diatonic fifth
            # Check if it's diminished
            st_a = scale_semitones[a - 1]
            st_fv = scale_semitones[fv_deg - 1]
            semitone_interval = (st_fv - st_a) % 12
            if semitone_interval == 6:  # tritone
                remove a from allowed
```

**Proof.** All consonant diatonic intervals except class 4 map exclusively
to consonant semitone intervals:
- Class 0: unison → 0 st ✓
- Class 2: third → 3 or 4 st ✓ (minor/major third)
- Class 5: sixth → 8 or 9 st ✓ (minor/major sixth)
- Class 4: fifth → 7 st ✓ (perfect) OR 6 st ✗ (diminished/tritone)

The filter removes the one case where class 4 is dissonant. After
filtering, every remaining degree is guaranteed semitone-consonant with
every fixed voice. QED.

**Edge case: mode.** In natural minor, the diminished fifth occurs between
degrees 2 and 6 (D-Ab in A minor). The filter uses scale_semitones, which
is mode-aware, so it catches diminished fifths in all modes. In major,
it occurs between degrees 7 and 4 (B-F in C major). Both are handled
by the same semitone check.

**Edge case: raised degree 7 in minor.** When degree 7 is raised (leading
tone in cadential context, L010), the scale_semitones for degree 7
changes from 10 to 11. This eliminates the diminished fifth between
degrees 2 and 6 but creates a new one between degrees 4 and 7# (F-G# in
A minor = augmented second, not a fifth). No new diminished fifth is
created, so the filter remains correct. Note: the solver does not use
raised degree 7; this applies only to the rendering layer's cadential
adjustments.

---

### Rule 5: CS-Answer Consonance

**Statement.** The CS must be validated against the answer on strong beats,
not only against the subject.

**Rationale.** In the exordium, the CS plays simultaneously with the
answer. The solver validates CS against the subject (fixed voice). If the
answer has different degrees than the subject (which it does for
answer_interval=5, tonal answer), the CS-answer intervals are unchecked.

**Mechanism.** The answer is generated before the CS (it is deterministic
from the subject). The answer is included as a second fixed voice in the
CS solver:

```
fixed_subject = FixedVoice(degrees=..., consonance_only=False, distance=Jv)
fixed_answer  = FixedVoice(degrees=..., consonance_only=True)
fixed_voices  = [fixed_subject, fixed_answer]
```

The `consonance_only` flag on FixedVoice controls the pairwise check:
- **False** (subject): use `safe_intervals_for_distance(dist)`, which
  enforces invertibility at the given Jv. Safe set for Jv=7: {0, 2, 5}.
- **True** (answer): use `CONSONANT_INTERVAL_CLASSES` directly: {0, 2, 4, 5}.
  The CS does not need to be invertible with the answer — only consonant.

**Rationale.** The CS is designed for invertible counterpoint with the
subject (so voices can swap registers). It plays alongside the answer
in the exposition but never inverts with it. Requiring invertibility
with the answer would over-constrain the CS and cause unnecessary
infeasibility. Plain consonance is the correct musical requirement.

**Proof.** Step 2 of the solver filters allowed degrees by pairwise
consonance with EVERY fixed voice:

```
for fv in ctx.counterpoint.fixed_voices:
    if fv.consonance_only:
        fv_safe = CONSONANT_INTERVAL_CLASSES
    else:
        fv_safe = safe_intervals_for_distance(dist=fv.distance)
    allowed = [a for a in allowed if (fv_deg - a) % 7 in fv_safe]
```

With two fixed voices, the allowed set is the intersection of degrees
consonant with both (inversion-safe with subject, plain-consonant with
answer). By Rule 3, all voices render in the same key. By the proof of
Rule 3, diatonic consonance transfers to semitone consonance (modulo
Rule 4). Therefore the CS is inversion-safe with the subject AND
consonant with the answer on strong beats. QED.

**Edge case: answer_interval=8 (octave answer).** The answer has identical
degrees to the subject. Adding it as a second fixed voice is redundant
(the intersection is the same as the subject alone). No harm, no benefit.

**Edge case: infeasibility.** Adding a second fixed voice tightens
constraints. Some subjects that previously generated a CS may become
infeasible. This is correct behaviour — the previous CS was only
superficially valid (consonant with subject but not answer). The
infeasibility reveals that no CS exists for this subject-answer pair.
The pipeline rejects the subject and tries the next candidate.

---

### Rule 6: Full-Subject Oscillation

**Statement.** No degree may equal the degree two positions later in the
full assembled subject: `d[k] != d[k+2]` for all k in [0, len-3].

**Scope.** This applies to the complete degree sequence after assembly
from kopfmotiv + fortspinnung + kadenz, not within individual zones.

**Mechanism.** Two-level enforcement:
1. **Within zones:** The solver adds `model.add(d[k] != d[k+2])` for all
   k. This prevents intra-zone oscillation at generation time (D010).
2. **Across zones:** After assembling the full sequence, reject any
   subject where `d[k] == d[k+2]` for any cross-boundary k. This is a
   composition-level guard. Rejected subjects are replaced by the next
   candidate from the pipeline's enumeration.

**Proof.** Level 1 prevents all intra-zone oscillation (the constraint is
hard; the solver cannot produce a solution that violates it). Level 2
catches all cross-boundary oscillation (the check is exhaustive over all
k). Together, they cover every position in the full sequence. QED.

**Edge case: all candidates rejected.** If every (km, fort, kad)
combination produces cross-boundary oscillation, the pipeline returns
no subjects for this seed. The caller uses a different seed. This is
correct: it is better to produce nothing than to produce an oscillatory
subject.

---

### Rule 7: Parallel Perfect Interval Check at Common Offsets

**Statement.** Parallel perfect intervals (unisons, fifths, octaves) are
checked at common offsets (D013) between consecutive strong beats.

**Mechanism.** Already implemented in solver Step 8. This rule restates
D013's requirement that the check uses moments where both voices sound
simultaneously, not attack points alone.

**Proof.** The solver's Step 8 iterates over consecutive strong-beat pairs
and uses `degree_sounding_at` (which returns the degree of the note
sounding at a given position, not just notes attacking at that position).
This correctly implements D013. If both voices move in the same direction
into a perfect interval (unison or fifth in diatonic space), the solver
forbids it. QED.

**Edge case: oblique motion into a perfect interval.** When one voice
sustains while the other moves into a perfect interval, this is NOT
parallel motion (only one voice moves). The solver correctly allows this
because it checks `(dir_inc > 0) == (dir_cs > 0)` — if one direction
is 0, the condition fails and the pair is not forbidden.

---

## 5. Computation: Diatonic Tessitura Bounds

Given: instrument range [lo, hi], key K (root pitch class and mode),
opening degree D, opening octave O.

```python
def compute_diatonic_bounds(
    lo: int,
    hi: int,
    key: str,
    opening_degree: int,
    opening_octave: int,
) -> tuple[int, int]:
    """Return (pl_lo, pl_hi) such that all pitch levels in
    [pl_lo, pl_hi] produce MIDI pitches within [lo, hi]."""
    root_pc, mode = parse_key(key)
    scale = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    base_pos = opening_octave * 7 + (opening_degree - 1)

    # Walk upward
    pl_hi = 0
    while True:
        pos = base_pos + pl_hi + 1
        octave = pos // 7
        deg_idx = pos % 7
        pc = (root_pc + scale[deg_idx]) % 12
        midi = (octave + 1) * 12 + pc
        if midi > hi:
            break
        pl_hi += 1

    # Walk downward
    pl_lo = 0
    while True:
        pos = base_pos + pl_lo - 1
        octave = pos // 7
        deg_idx = pos % 7
        pc = (root_pc + scale[deg_idx]) % 12
        midi = (octave + 1) * 12 + pc
        if midi < lo:
            break
        pl_lo -= 1

    return (pl_lo, pl_hi)
```

**Worked example.** Harpsichord right hand [53, 89], key C major,
opening degree 3, octave 5.

- base_pos = 5*7 + 2 = 37
- Opening MIDI: oct=5, deg_idx=2, pc=(0+4)%12=4, midi=72+4=76 (E5). In range.
- Walk up: pos=38 (F5, midi=77), 39 (G5, 79), 40 (A5, 81), 41 (B5, 83),
  42 (C6, 84), 43 (D6, 86), 44 (E6, 88), 45 (F6, 89). pos=46: G6, midi=91 > 89. Stop.
  pl_hi = 45 - 37 = 8.
- Walk down: pos=36 (D5, 74), 35 (C5, 72), 34 (B4, 71), 33 (A4, 69),
  32 (G4, 67), 31 (F4, 65), 30 (E4, 64), 29 (D4, 62), 28 (C4, 60),
  27 (B3, 59), 26 (A3, 57), 25 (G3, 55), 24 (F3, 53). pos=23: E3, midi=52 < 53. Stop.
  pl_lo = 24 - 37 = -13.
- Result: pl in [-13, 8]. The solver constrains pitch levels to this range.

**Same example in G major** (CS rendering in answer key):
- base_pos = 37 (same diatonic position).
- Opening MIDI: oct=5, deg_idx=2, pc=(7+4)%12=11, midi=72+11=83 (B5). In range.
- Walk up: pos=38: pc=(7+5)%12=0, midi=72+0=72?? No. Let me recompute.
  oct=38//7=5, deg_idx=38%7=3. pc=(7+scale[3])%12=(7+5)%12=0. midi=(5+1)*12+0=72. That's C6? No, midi 72 = C5. Wait...

  Actually (octave + 1) * 12 + pc. oct = 38//7 = 5. (5+1)*12 = 72. pc = 0. midi = 72. That's C5.
  But pos 38 should be ABOVE pos 37 (B5=83). C5=72 < B5=83. Something is wrong.

  The issue: the MIDI formula `(pos//7 + 1)*12 + pc` does not produce
  monotonically increasing MIDI for increasing pos when the key root is
  not C. This is because pc wraps around 12 independently of octave.

  In G major: degree 3 at octave 5 = B5 (83). Degree 4 at octave 5 = C6?
  Let me check: deg_idx = 3 (fourth degree index), scale[3] = 5,
  pc = (7+5)%12 = 0 (C). oct = 5. midi = (5+1)*12 + 0 = 72 (C5).
  But degree 4 in G major is C, and C above B5 should be C6 (midi 84), not C5 (72).

  **This reveals a critical bug in the MIDI computation.** When the root
  pitch class is > 0, the scale wraps past 12, but the octave does not
  increment. Degree 4 in G major at "octave 5" should be C6, but the
  formula gives C5.

This is actually the fundamental problem. The formula
`midi = (pos//7 + 1)*12 + pc` assumes that the scale starts at the
bottom of each octave. For C major this is true (C is pc 0). For G major,
the scale starts at G (pc 7), so degrees 1-3 (G, A, B) are in the upper
half of the MIDI octave, and degrees 4-7 (C, D, E, F#) are in the lower
half of the NEXT MIDI octave. The formula does not account for this
wraparound.

**Corrected formula:**

```
base_pc = root_pc + scale[opening_degree - 1]
base_midi = (opening_octave + 1) * 12 + (base_pc % 12)

For note k:
    step_semitones = cumulative semitone offset from degree[0] to degree[k]
                     using pitch_level to resolve direction
    midi[k] = base_midi + step_semitones
```

But computing cumulative semitone offsets requires tracking actual
semitone intervals, which depends on which specific degrees are traversed.
This is exactly what pitch_level + degree + key should determine.

**The correct, general formula:**

```
For note k with degree d[k] and pitch_level pl[k]:
    diatonic_pos = base_pos + pl[k]
    octave_k = diatonic_pos // 7
    degree_in_scale = diatonic_pos % 7       # 0-based index into scale
    pc = (root_pc + scale[degree_in_scale]) % 12

    # Octave correction: if the pitch class wrapped below the root,
    # we are in the next MIDI octave
    root_pc_of_octave = root_pc
    if pc < root_pc_of_octave:
        octave_correction = 1
    else:
        octave_correction = 0

    midi = (octave_k + 1 + octave_correction) * 12 + pc
```

Wait, this is also not right in general. Let me think more carefully.

The issue: "octave 5 in G major" means the octave starting from G5.
G5=67+12=79. The notes in "G major octave 5" are: G5(79), A5(81),
B5(83), C6(84), D6(86), E6(88), F#6(90). Note that C6 is in MIDI
octave 6 (C6=84=(6+1)*12+0=84? No, (5+1)*12+0=72 is C5, (6+1)*12+0=84 is C6).

So "octave 5 in G major" spans MIDI 79 to 90 (G5 to F#6), crossing the
C-based MIDI octave boundary between B5 (83) and C6 (84).

The formula `(octave + 1) * 12 + pc` gives:
- Degree 1 (G): pc=7, midi = 72+7 = 79 (G5) ✓
- Degree 2 (A): pc=9, midi = 72+9 = 81 (A5) ✓
- Degree 3 (B): pc=11, midi = 72+11 = 83 (B5) ✓
- Degree 4 (C): pc=0, midi = 72+0 = 72 (C5) ✗ Should be C6 (84)!

The formula fails because pc wraps to 0 for C, which is below the root
pc of 7. The fix: when pc < root_pc, add 12 (we've crossed into the
next MIDI octave).

**Corrected formula:**

```
pc = (root_pc + scale[degree_in_scale]) % 12
if pc < root_pc:
    midi = (octave_k + 2) * 12 + pc
else:
    midi = (octave_k + 1) * 12 + pc
```

Verification:
- Degree 1 (G): pc=7, 7 >= 7, midi = 6*12+7 = 79 ✓
- Degree 4 (C): pc=0, 0 < 7, midi = 7*12+0 = 84 (C6) ✓
- Degree 7 (F#): pc=6, 6 < 7, midi = 7*12+6 = 90 (F#6) ✓

This correction is CRITICAL. Without it, all non-C keys produce wrong
MIDI pitches for degrees whose pitch class wraps below the root.

---

## 6. Impact Assessment

This spec identifies six required changes:

1. **Rule 1 (Tessitura):** Replace constant span limits with computed
   diatonic bounds from instrument range + key + opening position.
   Affects: solver.py (SolverContext — replace max_span_diatonic and
   max_descent_diatonic with pl_lo/pl_hi), generate.py (bound
   computation using walk-the-scale), constants.py (remove
   SOLVER_MAX_SPAN_DIATONIC, CS_MAX_DESCENT_DIATONIC).

2. **Rule 2 (Voice Placement):** Subsumed by Rule 1. CS opens at
   brief.opening_octave; tessitura bounds handle the rest. No separate
   implementation needed.

3. **Rule 3 (Same-Key Rendering):** Enforce single key per temporal
   section. Affects: exordium_writer.py.

4. **Rule 4 (Diminished Fifth):** Add tritone filter to solver Step 2,
   strong beats only. Affects: solver.py.

5. **Rule 5 (CS-Answer Consonance):** Generate answer before CS; include
   answer as second fixed voice with consonance_only=True. Affects:
   generate.py, solver.py (FixedVoice gains consonance_only field).

6. **Rule 6 (Oscillation):** Already implemented. Full-subject check at
   assembly level.

7. **MIDI Formula Correction:** The pitch class wraparound bug affects
   ALL non-C major keys. Affects: subject_writer.py
   (degrees_to_midi_with_octave), subject_checker.py, and any function
   that converts (degree, octave, key) to MIDI.

---

## 7. Resolved Decisions

1. **CS octave placement.** The CS opens at brief.opening_octave. Rule 1's
   tessitura bounds (hard solver constraint from instrument range) guarantee
   all pitches are in range. No octave computation or adjustment. If the
   opening position is infeasible, the pipeline rejects the subject.

2. **Diminished fifth scope.** Strong beats only, consistent with current
   architecture. Weak beats permit dissonance (passing tones, R015).

3. **Answer fixed-voice consonance mode.** FixedVoice gains a
   `consonance_only: bool` field. Subject: False (inversion-safe at Jv).
   Answer: True (plain consonance from CONSONANT_INTERVAL_CLASSES).
   The CS is invertible with the subject, consonant with the answer.
