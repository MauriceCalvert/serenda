---
id: 441
slug: invention-c-seed-42-refuses-in-the-exordium-since-0408
severity: medium
disposition: implemented
scope: exordium, tests
rules: [L004, L021]
blocked_by: []
---

## Problem

Since `d2e9e51d` (#0408), invention C/42 refuses in the exposition, so
`tests/tempo_term_test.py::check_midi_carries_derived_bpm_matching_term` fails on master. That test only
uses the piece as a vehicle to read the `.mid`'s set_tempo.

The refusal is #0408's new seat screen working as designed, the same shape as its P3 (duetto G/1004):

> _find_safe_octave: no opening octave seats this line -- opening degree 3, key C, onset 1, default
> octave 4, compass [29, 89]: octave 4 meets or crosses a voice sharing its body; octave 5 meets or crosses
> a voice sharing its body; octave 3 spans 26..52, outside the compass; octave 6 meets or crosses a voice
> sharing its body; octave 2 spans 14..40, outside the compass; octave 7 spans 74..100, outside the
> compass; octave 1 spans 2..28, outside the compass.

#0408's confirming batch did not include this seed, and nobody ran the test at its gate.

## Repro

In a worktree, select each tree with `git archive <rev> | tar -x -C <dir>` and `PYTHONPATH=<dir>/src`
(git_sop, "Before/after baseline"), then run
`pytest <dir>/tests/tempo_term_test.py::check_midi_carries_derived_bpm_matching_term`:

- `68275514` (`d2e9e51d^`): passes.
- `d2e9e51d`: fails with the message above.
- `eb814631` (master, 2026-09-16): fails identically.

Found by #0397's targeted test gate, 2026-09-16. #0397's own change does not touch the exordium, and the
test fails the same way on the untouched baseline.

## Why its own session

Two questions, neither #0397's:

1. **Is the refusal right for this seed?** Octave 3 is 2 semitones under the compass floor (26 against
   29), and every in-compass octave crosses the voice sharing the body. So the line itself may be the
   fault: its span, the counter-subject draw, or the tonal answer's octave wrap (#0436). This needs the
   #0408 analysis, not a seed swap.
2. **The test.** It asserts nothing about the exposition, so its vehicle should not depend on one seed
   composing. Per M010 and the house pattern (`compose_brief_output_test`), it should pick a composable
   roster piece by property. Changing only the seed would hide question 1, so answer that first.

## Another seat (2026-09-16, #0436 session)

`compose --genre duetto --home-key G --seed 1005` refuses the same way on master `aa266a24` once the draw lands on
`prize_C_21_36` (opening degree 3, key G, onset 1: octave 4 meets or crosses the answer, octave 5 spans 83..91 over
the compass top 89). Reproduced on master with `--subject prize_C_21_36`, so it is this finding's seat screen, not the
#0436 re-sweep that moved seed 1005's draw onto that row. Its answer is real; the countersubject spans 8 semitones
above an answer whose top sits near the compass ceiling.

## Resolution (2026-09-17, on master `0cb0b764`)

**Question 1 is answered by #0464 (`36da607b`).** The refusal was right for the exposition as then seated, and the
fault was upstream. Each voice's octave was chosen alone, so a countersubject that had to clear an answer near the
compass top found no octave (in C/42, octave 6 met the answer, and octave 3 fell under the floor). #0464 now seats the
exposition's register as one decision: the answer drops an octave, as Bach's does 2 times in 15, before the subject
moves.
- `compose --genre invention --home-key C --seed 42` composes: 34 bars, 0 errors, 2 warnings.
- `compose --genre duetto --home-key G --seed 1005` composes: 49 bars, 0 errors. Its row `prize_C_21_36` is gone
  after #0463's re-sweep, but its shape, a countersubject over an answer near the compass top, is exactly the one
  #0464 seats.
- `tests/tempo_term_test.py`: 14 passed.

**Question 2, the test's vehicle, is left as it is.** Choosing a roster piece "by property" still composes one
drawn seed, so it moves the dependence on a seed composing rather than removing it. Any compose-vehicle test has
that dependence, `compose_brief_output_test` included. The test asserts the tempo path, and a refusal in its vehicle
is a real regression that the test should surface, as it did here.
