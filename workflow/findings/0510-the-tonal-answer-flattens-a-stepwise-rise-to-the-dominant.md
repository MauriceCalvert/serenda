---
id: 510
slug: the-tonal-answer-flattens-a-stepwise-rise-to-the-dominant
severity: medium
disposition: open
scope: counterpoint.answer.tonal_notes (and its mirror subject_generator.subject_dcp_answer); every imitative exposition whose subject rises by step to a degree 5 it then leaves by leap
rules: []
blocked_by: []
---

# A subject that climbs to its dominant is answered with a repeated note, and loses its point

## Problem

Blind Bob on a duetto, subject `C D E F G | B D` -- a stepwise rise through the tonic scale to the
dominant, then the dominant triad (2026-09-20):

> the second voice enters and begins the same climb -- and on the step where the tune should crest,
> **it repeats the note it just sang instead. The stair isn't there.** The whole point of the
> subject is that it reaches the fifth degree; the answer refuses to.

The notes. Subject (bar 1): `C4 D4 E4 F4 G4 B3 D4`. Answer (bar 2): `G3 A3 B3 C4 **C4** F#3 A3` --
every note the real fifth above except the fifth one, which is mutated a fourth up and so repeats
the C that precedes it.

He ranked it first in his worst-first list of the piece's faults, and named it without being told
what a tonal answer is -- he heard a thwarted rise, not a broken convention.

## Root

`counterpoint.answer.tonal_notes` mutates every degree-5 note in the head that is not PASSING,
where passing means *reached and left by step*:

```python
def passing(i: int) -> bool:
    return (0 < i < last
            and abs(levels[i] - levels[i - 1]) <= _MAX_STEP_LEVELS
            and abs(levels[i + 1] - levels[i]) <= _MAX_STEP_LEVELS)
```

This subject's 5 is at index 4, levels `[0, 1, 2, 3, 4, -1, 1]`. It is reached by step (4 to 3 is
one level) and left by a LEAP (4 to -1 is five levels), so `passing` is False and it mutates.

The rule is doing exactly what it says. The gap is in what was measured. The 2026-09-16 measurement
behind it (`data/counterpoint/subjects/_readme.md`) covered two cases -- "12 of 14 opening 5s
mutate, 3 of 50 passing 5s do" -- and the classifier is binary, so the **third** case falls to the
mutating side by default: a 5 that is neither the opening note nor a passing note, but the ARRIVAL
of a stepwise rise, left by a leap because the subject's next gesture begins there.

Musically that 5 is the opposite of a structural dominant. It is the goal of the climb, and the
climb is the subject's identity; mutating it turns the last step into a repeated note. The library
readme records this exact failure mode as the reason the PREVIOUS rule was replaced -- "which
turned a head running up through its dominant into a repeated note and a chromatic slide" -- so the
new rule has inherited the old rule's worst case through a different door.

## Why it survived

Nothing downstream can see it. `answer_clean` tests whether the countersubject carries a hard fault
against the answer, not whether the answer preserves the subject's shape; the checker reads
verticals; and the sweep's own ranking never looks at the answer's contour.

The piece contains its own control. Bar 24 is a STATEMENT in the dominant key area (the trace:
`treatment=statement cause=panel_end`), so the subject is transposed literally and its climb
survives -- `G4 A4 B4 C5 D5 F#4 A4`, the fifth note a real fifth above the subject's. Bar 2, the
ANSWER, is the same five degrees with the last one pulled back to a repeat: `G3 A3 B3 C4 C4`. The
ear therefore hears the intact version and the flattened version of one line within one piece,
and the flattened one comes first. Nothing reports the disagreement.

## What must be measured before any fix

Bach's expositions, for the third case alone: a head that rises BY STEP to a degree 5 and leaves it
by leap -- is that 5 answered at the fourth or at the fifth? The two numbers already in hand (opening
5s 12/14, passing 5s 3/50) do not cover it and must not be extended to it by assumption. The
measurement decides whether `passing` should be widened to "reached by step from below" or whether
the arrival case needs its own clause.

There is no mined artefact for this: `data/mined/_corpus/` holds no answer table, and the original
measurement's scripts were lost (a `worktree remove --force`). It is a fresh read of `canonical.db`.

## Repro

Write this brief -- the frame is reachable only from a brief, because `harmonic_rhythm` has no
CLI switch and the frame folder is named from it:

```yaml
genre:            duetto
home_key:         C
seed:             1000
harmonic_rhythm:  half_bar
subject_library:  imported
subject_stem:     prize_C_16_12
```

```
.venv\Scripts\python.exe tools\compose.py <that file> --out output\f0510
```

Bar 1 is the subject, bar 2 the answer. Any subject whose head climbs stepwise to a 5 and then
leaps shows it -- the frame and the library are incidental.

## Related

- #0509: the same piece's stretto, a separate defect.
- The rule's own history: `data/counterpoint/subjects/_readme.md`, *Which notes a tonal answer
  mutates (2026-09-16)*.

## The control: the same rule on an OPENING 5, approved blind (2026-09-20)

A third piece in the same family pinned `prize_C_17_00`, whose subject OPENS on degree 5 (`G F E D
C | A B`). Its answer mutates that 5 the same way -- `C3 C3 B2 A2 G2 E3 F#3`, the opening note pulled
to the tonic and everything after it the real fifth -- and blind Bob, reading it with no knowledge of
the rule or of this finding, called it

> a correct tonal answer ... the head leap flattened to a repeated note so the descent lands on 5,
> the tail pointing at G. **Orthodox, and right.**

Same rule, same mutation, same repeated note, opposite verdict. The difference is which 5 is being
answered: the opening dominant of a subject that BEGINS there (Bach: 12 of 14 mutate, and the ear
agrees) against the goal of a stepwise climb that the subject spends five notes reaching. That is
the distinction `tonal_notes`' binary passing/not-passing test cannot draw, and it is the whole of
this finding.

## Operator ruling 2026-09-21

**RULED WITH #0489 -- ONE SESSION FIXES BOTH.** See #0489 for the full statement.

This is the same rule breaking on a different note: the answer flattens a stepwise climb to the
dominant into a repeated note, where #0489 has it open with a leap where the subject stepped. One
corpus read of what Bach's answers do to the opening settles both, and the two clauses are written
once rather than edited twice.

Do NOT take this finding on its own -- doing so forces the same measurement to be paid twice.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
