---
id: 464
slug: exposition-seat-finds-no-octave-for-a-bar-2-line
severity: medium
disposition: open
scope: exordium.exordium_safe_octave._find_safe_octave, exordium.exordium_span_octave.dodge_octave
rules: [L003, L004, L021]
blocked_by: []
---

# The exposition finds no octave for a bar-2 line in invention Em/1105

## Problem

`compose --genre invention --home-key Em --seed 1105` refuses in the exposition on master `c0c2787c` (found while
re-running #0438's repros, 2026-09-16; on `e038dd8e` this seed failed on #0438's dominant pedal instead):

```
_find_safe_octave: no opening octave seats this line -- opening degree 3, key Em, onset 1, default octave 4,
compass [29, 89]: octave 4 meets or crosses a voice sharing its body; octave 5 ...; octave 3 ...; octave 6 spans
83..91, outside the compass; octave 2 meets or crosses ...; octave 7 ... outside; octave 1 ... outside.
```

The drawn subject is `subject_Am_9_416` (line frame, gesture `arpeggio(0, 2, 0, 4, 0)+seq(x4)+arpeggio+hold(1/4)+close(1/4)`).
The line entering at onset 1 (bar 2) opens on degree 3 and spans 8 semitones. Every octave in the compass (2 to 5)
meets or crosses the other hand, and 1, 6 and 7 leave the compass. Stack: `imitative_sounding.entries_sounding` ->
`exordium_span.exordium_raw` -> `exordium_span_octave.dodge_octave` -> `_find_safe_octave`.

## Analysis (summary, not traced)

The refusal is the #0408 invariant working as designed: no octave keeps this line off the voice it sounds against.
So the defect is upstream, in the voice it sounds against or the subject draw. The line and the answer overlap
by more than the gap between two adjacent octaves allows, which suggests a wide answer or countersubject in bar 2
against a line whose span reaches into it at every octave. What isn't known: which voice is fixed first, how wide
it is, and whether the pair was certified with the countersubject ABOVE the answer at a seat the exposition can
actually take (#0391's orientation, measured on a register-free realisation).

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Em --seed 1105 --out output\f0464 --no-pdf --mechanical
```

## Why its own session

The exposition seat, the answer-clean certification and the subject draw all meet here. A fix has to find which
one admitted a pair the exposition cannot seat, not loosen the seat.

## More evidence and a root (2026-09-16, later)

**It also blocks the tonal-answer correction.** On branch `s/sg-pair-spelling-blind` (unmerged), the tonal answer
mutates only the head's structural dominant, as Bach does. Invention Am/1000 and Gm/1000 then refuse here the same
way (`opening degree 3, onset 1`: octave 4 meets or crosses the answer, and octave 5 spans 83..93 in Am and 81..91 in
Gm, past the compass top of 89). Dm/1000 and Cm/1000, the same subject `subject_Am_2_206` a fourth or more lower,
compose. On master that subject took a mis-mutated tonal answer whose head ran lower, and that hid the geometry.

**The answer's seat is Bach's.** Over the imitative P1 windows (canonical.db), a lower-voice answer at the fifth
starts a FOURTH below the subject's first note in 9 of 15 cases, 7 below in 4, and 17 below in only 2. The
exposition's stack (answer one key-octave under the subject) matches. The answer seat is not the defect.

**Root (inferred from the numbers, not yet traced in code).** The second entry is certified register-free
(`certify.answer_profile`, unbounded ranges). The exposition then seats the countersubject ABOVE an answer a
fourth under the subject, in the subject's own register, so its top must fit under the compass ceiling. The first
voice's octave (`exordium_span_octave.choose_octave` -> `_pick_voice_octave`, within its band) is chosen without
looking ahead to the whole exposition: in a high key (A, G) the subject sits at A4-F5, and nothing then fits above the
answer. Bach would seat the exposition lower as a unit. So the fix is to seat the exposition's register as ONE
decision (subject octave from the highest line the exposition must hold: the countersubject over the answer), not
to loosen the #0408 seat and not to transpose the answer. That moves the opening register of affected pieces, so
it goes to the ear.

Measurement: `measure_answer_seat.py`, in the main checkout's `output\pruned_worktrees\f0464-seat-analysis\`.
