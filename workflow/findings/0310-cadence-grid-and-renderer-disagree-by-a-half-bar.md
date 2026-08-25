---
id: 0310
slug: cadence-grid-and-renderer-disagree-by-a-half-bar
severity: medium
disposition: wontfix
scope: src/planner/cadence_planner.py, src/realizer/ (the shared cadence renderer), src/checker/piece_checker.py
rules: [D013, R015]
blocked_by: []
---

# The cadence grid and the cadence renderer disagree by a half-bar

The harmonic grid places the final `V` and `I` a half-bar LATER than the shared cadence
renderer actually emits them. The music is right and the grid is wrong, but the checker
reads the grid, so every device-schedule piece reports two to three spurious
`chord_not_stated` errors plus an `unrooted_arrival` at its own close.

## Repro

```bash
python tools/compose.py --genre prelude --home-key C --seed 1008
```

19 bars, `D.close` at b18-19, `final PAC (home C)`. The trace reports:

```
18.1: [error] chord_not_stated -- the IV of C major plans C E F A, but C E A never sound in bar 18 beats 1-2
18.1: [error] parallel_perfect -- soprano and bass: parallel octaves/unisons: G5/G2 -> F4/F2
19.1: [error] chord_not_stated -- the V of C major plans D G B, but D G B never sound in bar 19 beats 1-2
19.1: [error] unrooted_arrival -- structural arrival on the V of C major: the lowest sounding note is C, not the root G
19.3: [error] chord_not_stated -- the I of C major plans C E G B, but E G B never sound in bar 19 beats 3-4
```

## What is actually sounding

Read the `.note` for bars 18-19:

| beat | soprano | bass | sonority |
|---|---|---|---|
| 18.1 | F4 (half) | F2 (half) | **IV**, root only |
| 18.3 | D4 (quarter) | G2 (half) | G + D |
| 18.4 | B4 (quarter) | G2 (held) | G + B -> together **V** = G D B |
| 19.1 | C5 (whole) | C3 (whole) | **I** |

So the piece plays `IV -> V -> I`: a clean perfect authentic cadence with the tonic
arriving on the final bar's downbeat and held a whole note. That is the correct Bach
ending.

The GRID, meanwhile, plans `IV` across b18, `V` at b19 beats 1-2, and `I` at b19 beats
3-4. From the `V` onward the renderer is exactly **one half-bar ahead** of the plan.
Every reported fault above except `parallel_perfect` is that one displacement, counted
three times.

## Which side is wrong

The RENDERER is musically right; the GRID should be repaired to match it. A final tonic
arriving halfway through the last bar (the grid's reading) is not a cadence anyone
writes, and the grid's own `I` slot then has only two beats of a bar the renderer has
already filled with a whole note.

This also means the three `chord_not_stated` errors here are NOT the known VM instrument
(the "do not drive it to zero" ruling, which is about four-note chords being thinner in
the surface than in the plan). These are a plan that points at the wrong beats.

## The second, separate fault

`parallel_perfect` at b18.1 is real voice-leading, not a grid artefact: b17 beat 4.5
sounds G5 over G2 (compound octave) and b18 beat 1 sounds F4 over F2 (compound octave),
both descending. It sits at the **body -> cadence span seam**: the cadence renderer does
not receive the previous span's closing pair (the `SpunCarry` threading that
`render_spun_span` does for elaborate spans, finding #0177), so it cannot check D013
across the boundary and has no way to see the octave it is about to parallel.

## Why this deserves its own session

- The cadence planner and the shared cadence renderer serve EVERY genre -- invention,
  fugue, minuet, chaconne, canon. A grid realignment perturbs every genre's final
  cadence and needs an ear gate per genre.
- Both faults are PRE-EXISTING and long-standing. Baseline compose of `prelude` seed
  1000 taken before the 2026-08-15 figure-contract work already carried them (12 errors,
  including `chord_not_stated` at b17/19/20 and `unrooted_arrival` at b17); after that
  work it is 10. Nothing in the figure contract caused or worsened this.
- Folding it into a prelude-scoped commit would have implemented the generalisation
  rather than the ruling, and made that commit unreviewable.

## What a fix has to decide

1. Whether `plan_cadences` derives the cadence's chord onsets from the renderer's layout,
   or the renderer is handed the grid's onsets and made to honour them. (The first is
   almost certainly right: the renderer encodes the cadence's musical shape, including
   the `suspension-4-3` tell the trace names.)
2. How the cadence span receives the preceding span's closing pair, so the seam parallel
   is checkable at all -- probably the same `SpunCarry` the elaborate spans already
   thread.
3. Whether the checker should distinguish "the plan points at the wrong beats" from "the
   surface is thinner than the plan", which today both surface as `chord_not_stated`.

## Related

Blocks nothing, but it is directly underneath **break-is-form / the arc**
(`prelude_subject_spine.md` step 3): the arc's taper has to land on the close, and
designing that taper against a cadence whose grid and renderer disagree means building on
a known-crooked foundation. Settle this before the arc's ending is tuned by ear.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
