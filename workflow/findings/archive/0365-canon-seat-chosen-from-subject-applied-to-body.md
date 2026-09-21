---
id: 365
slug: canon-seat-chosen-from-subject-applied-to-body
severity: medium
disposition: wontfix
scope: canon.canon_engine
rules: [D010, L017]
blocked_by: []
---

## What is wrong

The canon's per-voice seat octave is chosen from the **two-bar subject** and then applied to the
**eight-bar solved dux**. `canon_engine.build_ctx` seats before the solve:

```python
seats: dict[int, int] = image_seats(
    spec=spec, subject=subject, key=key, compass=compass, centres=centres)
```

and `canon_solver.solve` then mints every image of the finished generator line at those seats
(`image_notes(ctx=ctx, gen_line=gen_line, body_end=ctx.body_end)`).

`image_seat_octave` chooses the octave whose **sounding median is nearest the planned centre**. So
the register decision for a whole voice is made from a quarter of that voice — the first lag-cycle
— and the other three quarters do not exist yet when it is made.

## Why the bound does not make it safe

`_DUX_ARCH_SPAN = 7` keeps the generator's pitch levels within ±7 diatonic steps of its opening, so
the body cannot run away. But ±7 steps is a full octave, and the seat ladder moves in octaves — so
the body's median can legitimately sit a whole seat-step away from the subject's, which is exactly
the granularity the seat decides at. The arch bounds the drift; it does not make the subject's
median an unbiased estimator of the body's.

## Why it matters now

Draw-time selection (`canon.canon_select`, landed 2026-09-14) ranks candidates partly on the
subject's own median offset, and the direct-pair gap guard evaluates the realised inter-voice gap
**at the seats `image_seats` returns**. Both are therefore reasoning about a register the piece
only approximately sounds at. The shape half is unaffected — Bach's corpus counterpart is measured
on the subject too (the leader through one lag), so that comparison is apples-to-apples — but the
gap half judges a seat that was chosen from a sample.

This does not make the guard wrong; the seat it judges is the seat the engine really uses, so the
guard catches the failures that really happen. It makes the *seat* approximate, and the guard
inherits the approximation.

## What is not the fix

**Do not re-propose a relational or joint seat.** It was built, measured and reverted: it changed
2 of 16 pieces and did not move the ear. The seat ladder is not the lever, and this finding is not
a request to revisit it.

## What needs measuring first

How far the solved body's median actually drifts from its subject's, per preset, over a seed
sweep. If the drift is under half a seat step the current seat is fine and this closes as
`wontfix` with the number recorded. If it routinely crosses a seat step, the question is whether
the seat can be taken after the solve without breaking the draw/render agreement that
`build_ctx`'s docstring rests on ("the solve context both the draw and the render build
identically") — a re-seat between them would make the pair that solved at the draw fail at render,
which `solve_pair` asserts against.

## Provenance

Found 2026-09-14 while building canon subject selection. Carried on that session's outstanding
list, not fixed there: it is a register question, not a selection one, and any change to it moves
every canon and needs its own ear gate.


## Resolution — WONTFIX: the canon genre is closed (operator, 2026-09-21)

No code. `wontfix` is terminal-by-decision, and the decision is the genre's.

The operator closed canons on **2026-09-14** -- *"approved, reluctantly, we've gone as far as
we can on canons"* -- after the Bob/Chaz checkpoint refused both sides of the subject-selection
A/B for reasons no canon lever reaches: no chromaticism, image and free bass entering together,
the appended close, the circling bass. Subject selection was not the binding constraint, and the
remaining constraints are the scope ruling's own deliberate cuts.

Open canon findings were kept in the queue after that ruling. On **2026-09-21** the operator
ruled they go to `wontfix`: with the genre closed they are not work any session will take, and
listing them told every session to act on a genre that is not being worked. Reopen only if the
operator reopens canons -- the defect each describes is still in the tree, and this file, kept
verbatim in archive/, is the record of it.

Scope note: this closes the canon GENRE findings only. The `corpus.canonical` findings (#0390,
#0405, #0471, #0473) are the canonical DB and are untouched, as is #0351 -- its scope is
`checker.repetition`, a false positive on any ground-bass opening, which every genre shares.
