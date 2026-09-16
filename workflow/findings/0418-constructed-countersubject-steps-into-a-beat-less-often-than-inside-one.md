---
id: 418
slug: constructed-countersubject-steps-into-a-beat-less-often-than-inside-one
severity: medium
disposition: implemented
scope: counterpoint.cs_build_envelope (admit), counterpoint.cs_build_clash
rules: []
blocked_by: []
---

# The constructed countersubject steps into a beat less often than it steps inside one

Filed 2026-09-16 at the merge of the constructed line countersubject, which the operator ruled to land with this
claim unmet. The design record, the four hard stops and the three rulings still owed are
`docs/Tier3_Design/sg_engaging_subjects_solution.md` §4.7.

## Problem

Bach's countersubjects make every move from one note-motion mix: the moves INTO a beat step 75.2% of the time and
the moves inside a beat 75.0% (the §4.7 corpus measurement). The constructed countersubject does not. Over the test
batch (40 lines, C and Am), its moves into a beat step **57%** against **72%** inside one — a 15-point gap is the
most the design claims, and this one is just over it. The claim passed one draw of the batch and failed the next,
after the close rule changed the draws, so it was never established.

It is reachable only from the subject sweep (`tools/dcp_subject_search.py --invertible false`; the `--product complex`
it once needed retired with the joint path on 2026-09-16, when every sweep became the complex product).
Every genre is `invertible: true`, so no composed piece is affected until a genre asks for a line frame.

## Repro

```
.venv\Scripts\python.exe -m pytest tests/counterpoint/cs_build_test.py::check_moves_into_a_beat_step_like_moves_inside_it_and_the_close_rarely_repeats --runxfail
```

`--runxfail` shows the real assertion (`moves into a beat step 57%, moves inside one 72%`); without it the test is
`xfail(strict=True)` against this finding, and it FAILS as an unexpected pass the day the gap closes — remove the
marker then.

## What is known and what is not

- **Known** (sweep 1, first design): construction cures the plunge the plain-mode solve had — span 6.6, one
  direction 3.4%, continuations 47.1%, strong-beat thirds and sixths 74.9%, all Bach-like — at a yield above the
  invertible frame's and a third of its wall time.
- **Not known:** whether the statement gate's own masked-resolution and exposed-second rules leave room for Bach's
  stepwise beat entries at all, or whether the gap is the forced-step departure a passing entry imposes on the
  figure after it.

## Rulings (operator, 2026-09-16)

The three §4.7 rulings this finding waited on are given.

1. **Ear.** The blind pairs preferred the constructed countersubject over the invertible frame's solved one, 11 to
   4: major 7-3, and minor 4-1 in the five pairs he could choose. The other five minor pairs were awful in both
   versions, a subject-side question deferred by his ruling.
2. **The gap is acceptable.** A leapier-than-Bach but non-plunging countersubject is fine for the invention. This
   finding no longer blocks a line frame; the gap is a measurement to report.
3. **Relax to Bach.** The gate's masked-resolution and exposed-second rules, stricter than Bach, do not bind a
   constructed countersubject beyond Bach's practice.

## Fix sketch — measure first

1. At every beat entry of a test batch, count WHICH envelope rule (`cs_build_envelope.admit`) refuses each step
   candidate: a consonance-with-forced-step conflict with the next figure move, the subject not leaving by step,
   parallel classes, or the candidate falling below the subject. **Predict the census on paper first.**
2. Measure Bach's own practice for the masked-resolution and exposed-second conditions at his countersubjects'
   beat entries, and relax the envelope to it (ruling 3). This retires the earlier choice between the gate's exact
   conditions, a figure change and accepting the gap. The gap itself is accepted (ruling 2), so re-measure it after
   the relaxation, report it, and remove the strict xfail marker if it closes.

## Why its own session

It needs its own measurement (step 1 and Bach's practice in step 2) before the envelope changes. The rulings are
given. The blind pairs, their answers and the unblinded result are in the main checkout at
`output\pruned_worktrees\subject-library-repair\step4_line_ab\cs_ab_keys\`; the thread's continuation prompt is
`continue_cs_composer.md`, two levels up.

## Resolution

2026-09-16, worktree `sg-constructed-cs`; full record `sg_engaging_subjects_solution.md` §4.7 "The clash rules relaxed
to Bach's practice", with the scripts, outputs and written predictions in that worktree's `output\cs_bach_practice\`.

- **Census (fix sketch step 1).** 60.0% of the step candidates at beat entries were refused. By share of refusals:
  both voices attacking with the subject leaving by leap 57.1%, a subject attack inside the note that is not passing
  20.1%, parallels 12.8%, at or above the subject 10.0%. The forced-step departure was not the binding cause.
- **Bach (step 2).** At his countersubject beat entries the gate's detectors fire at 0.5% (masked resolution) and 0%
  (exposed second) as he wrote them. The envelope's proxy refused 17.8% of his stepwise entries, and a real detector
  fired on only 5 of those 49. The strictness was the proxy's, not the gate's.
- **Change.** `cs_build_envelope.admit` now asks exactly what `masked_resolution`, `exposed_second_over_sustain` and
  `unprepared_dissonance` ask, in the statement seat and with the countersubject lifted as the octave certification
  lifts it (`counterpoint.cs_build_clash`). A countersubject-side condition is a departure its successor owes.
- **Result.** Test batch: moves into a beat step 78.0%, inside 78.4%, 48 of 48 lines built. The strict xfail
  XPASSed and was removed. Confirming line sweep (`output\subjects_line_cs2`): into a beat 78.2%, inside 74.5%, 4,082
  subjects, every §4.7 prediction as restated held. Strong-beat thirds and sixths fell from 74.9% to 61.6% (Bach 67%).

