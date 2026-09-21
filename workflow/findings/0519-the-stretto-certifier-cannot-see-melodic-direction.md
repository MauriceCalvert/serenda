---
id: 519
slug: the-stretto-certifier-cannot-see-melodic-direction
severity: high
disposition: open
scope: subject_generator.subject_checker_voices.build_voice_events and subject_checker_pitch._assign_octaves; subject_dcp_stretto_offsets (the caller that has the contour and does not pass it)
rules: []
blocked_by: []
---

# The stretto certifier realises a register-normalised line, so it cannot judge melodic motion

## Problem

`subject_checker_voices.build_voice_events` turns a subject's DEGREES into MIDI through
`subject_checker_pitch._assign_octaves`, which chooses each note's octave to keep the line inside a
14-semitone window, targeting the previous note:

```python
target: float = centre if i == 0 else float(prev_midi)
best_octave: int = _best_octave_for_target(..., register=register, target=target, ...)
```

The leader is realised in `CHECKER_LEAD_REGISTER` (60, 74), the follower in `CHECKER_CS_REGISTER`
(43, 57). When the line would leave its window the octave flips, and a diatonic step DOWN comes out
as a leap UP of ten or eleven semitones.

For the VERTICAL this is harmless and deliberate -- `evaluate_stretto_offset` compares
`interval_st % 12`, and an interval class is register-invariant, which the module docstring states
as the reason the convention is safe. **For MELODIC motion it is not harmless, and nothing in the
module says so.**

## Measured

Over the committed `4-4_1bar_bar_2v` frame's own rows, comparing each realised pair against the
row's `subject_pitch_levels` -- the composer's true, direction-preserving contour:

| | true diatonic step-downs | read as a step down in the realised MIDI | BROKEN |
|---|---|---|---|
| leader register (60, 74) | 777 | 730 | **47 (6.0%)** |
| follower register (43, 57) | 777 | 749 | **28 (3.6%)** |

And the two registers **disagree with each other on 75 of 3,925 note pairs (1.9%)**: the same two
notes of the same subject read as a step down in one voice and as a leap up in the other.

## Why it matters now

#0511's fix -- admit a strong-beat dissonance that is a prepared SUSPENSION (operator ruling
2026-09-21) -- needs exactly one melodic fact: does the suspended voice resolve DOWN BY STEP. On
this data that question cannot be answered. A suspension test built on the realised MIDI would be
wrong on 6% of the step-downs it judges and self-contradictory on 2% of them, and the direction of
the error is not even consistent between the two voices.

It is not only #0511. Any rule the certifier might want that reads CONTOUR rather than harmony --
a leap bound, an approach test, a resolution test -- is unavailable for the same reason, and would
be silently wrong rather than refused. The existing gates happen to be harmonic, which is why this
has never bitten.

## The fix, and what must be measured first

**The contour already exists and is already stored.** Every manifest row carries
`subject_pitch_levels`, the composer's diatonic contour, and `subject_dcp_stretto_offsets.
viable_stretto_offsets` is called by code that has it. The certifier is simply never given it:

```python
def viable_stretto_offsets(
    subject_degrees: list[int], subject_durations: list[Fraction],
    answer_degrees: list[int], answer_durations: list[Fraction], ...)
```

So the fix is to thread the pitch levels through to `build_voice_events` and realise the line on
its OWN contour instead of re-deriving one -- which also makes the realised line the line the
composer wrote, rather than a normalised stand-in for it.

**Measure the blast radius before writing it** (the lesson #0504 paid for twice this session: a
name-based grep missed a caller and the first compose died on it). `build_voice_events` is called
by the stretto scorer, the inversion-stretto scorer and the answer-stretto scorer at least; a SHAPE
search, not a name search, over every call site and every construction of the degree/duration pair.

**Then re-measure the verticals.** Realising on the true contour moves the MIDI, and although the
interval CLASS is register-invariant in principle, the `_assign_octaves` normalisation currently
guarantees both voices sit inside a fixed window. Prove the certified set is unchanged for every
committed row before changing anything, or the fix silently re-certifies the library.

## Repro

A committed row, `subject_Am_57_39` of `4-4_1bar_bar_2v`: degrees `[5, 4, 3, 2, 4, 3, 2, 1, 1, 1]`
over pitch levels `[0, -1, -2, -3, -1, -2, -3, -4, 3, 3]` -- a plain descending scale, every step
down by one level.

```
.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from fractions import Fraction as F; from subject_generator.subject_checker_voices import build_voice_events, CHECKER_LEAD_REGISTER as R; e=build_voice_events([5,4,3,2,4,3,2,1,1,1],[F(1,8)]*8+[F(1,8),F(1,8)],F(0),'Am',R); print([x.midi for x in e])"
```

Its third and fourth notes are levels -2 then -3, a step DOWN that the composer wrote. Realised in
the leader's register they come out **60 then 71, a leap UP of eleven semitones**, because level -3
falls out of the (60, 74) window and the octave flips. Any test asking "did this voice resolve down
by step" reads a descending scale as an ascending leap.

The whole-population numbers are in *Measured* above; this is one of the 47.

## Related

- #0511: the finding this blocks. Its ruling (suspension only) stands; this is the price.
- #0509: the same module's other blind spot -- it compares SEMITONE classes, so a chain of
  diatonic tenths is invisible. Both are the same root cause wearing two faces: the certifier
  works in a realised MIDI that is right about harmony and wrong about line.
