---
id: 58
slug: joint-solve-misses-parallel-across-a-rest
severity: low
scope: episode/episode_solver, episode/episode_renderer
rules: [D013]
blocked_by: []
disposition: wontfix
---

# The joint pair solve misses a parallel between a voice's consecutive notes across a rest/gap

The `solve_episode_pair` merged grid (#0057) models a voice between its
attacks as **sustaining** its pitch. When a realised note is shorter than the
gap to the voice's next attack (a rest follows), that assumption is wrong: at
the intervening offset the voice is silent, not sounding. The checker pairs
the voice's two consecutive *sounding* notes (skipping the rest) and flags a
parallel; the joint solve, seeing the partner's intervening attack against the
phantom sustain, reads a non-perfect interval there and thinks the parallel is
broken. So a parallel the checker reports survives the joint guard.

## Repro

`python tools/compose_cli.py briefs/full.yaml --seed 200 --out output/x`

`output/x/full_C_200.trace`, fault `10.4`:

```
parallel_perfect (0,1): parallel octave/unisons 75/8->39/4: 79/67 -> 76/64
```

In `Episode bars 7-12`. `full_C_200.note`, voice 0 (upper): G5 (79) at
onset 9.375 (= 75/8) for a quaver -- it ends at 9.5 -- then E5 (76) at 9.75
(= 39/4). Voice 1 attacks F4 (65) at 9.5 while voice 0 is silent. The two
voice-0 *sounding* notes (G5 at 9.375, E5 at 9.75) form parallel octaves with
voice 1's G4->E4; the 9.5 offset is not a common offset (voice 0 rests), so it
does not break the parallel. (See the corrected root cause below: 9.375 and
9.75 are in two *different* solves -- the last rep and the free tail -- so the
phantom-sustain framing in this paragraph is the surface symptom, not the
mechanism.)

Pre-existing and identical to the pre-#0057 baseline (the per-voice solves had
the same blind spot); not a regression of the joint solve. Severity low: octave
across a rest, one swept seed.

## Root cause CORRECTED (2026-06-19) — it is a pinned SEAM, not an in-grid phantom

The original analysis above (a phantom sustain *inside one merged grid*) is
**wrong for this repro**. Instrumenting the seed-200 solve shows the two
paralleling notes are in **two different solves**:

- `79` (G5, voice 0) at onset 9.375 is the LAST note of the last normal
  repetition (`solve_episode_pair` grid for the rep at onset 9 spans only
  `9 .. 19/2`; voice 0's last attack there is 9.375, dur 1/8, ending 9.5).
- `76` (E5, voice 0) at onset 9.75 is the **free tail's opening seed** — a
  *different* `solve_episode_pair` call (the directed free tail), whose first
  knot is the hard continuity anchor.

Voice 0 rests 9.5 .. 9.75 (its last-rep note ends, the tail opens); the
checker pairs the two consecutive SOUNDING verticals 9.375 (`79/67`) and 9.75
(`76/64`) across that rest and flags parallel octaves. No single merged grid
spans 9.375 and 9.75, so no rest-aware merged-grid pass can see it. The
last-rep → free-tail seam has **no boundary veto at all**: the `PairBoundary`
cross-rep veto is set only for non-last reps; the last rep with a free tail
(`has_free_tail`) takes neither the cross-rep branch nor the
abuts-next-section `elif`, and the free-tail solve runs with `boundary=None`.

This is therefore a **continuity-pinned seam parallel** — the same structural
class as [[0054]] / [[0060-crossed-rep-opening-seam-blocks-hard-crossing-constraint]]:
both ends (the last rep's skeleton tail and the free tail's pinned opening
seed) are hard, so a veto at realisation yields infeasibility, not a fix.

## Direction (revised)

Prevent at the seam where it is decided, not in the merged grid:

1. Add a seam veto for the last-rep → free-tail boundary. The last rep's final
   **common-sounding** vertical (rest-aware: skip a voice that rests into the
   seam) must not complete a D013 parallel into the free tail's opening seed,
   mirroring the existing cross-rep `PairBoundary` (#0023) and the start-seam
   contract (#0008). Because the tail's opening seed is the continuity pin, the
   resolvable side is the **last rep's tail** (soft last knot, #0054) and/or a
   deterministic re-pitch of the tail seed — A005, prevention at source (D008).
2. A merged-grid rest-aware pass (track the last common-sounding vertical
   `(pcl, pcf)` and gate the perfect-consonance guards on it) is still correct
   for an *in-grid* rest parallel and a sensible companion improvement, but it
   is NOT what this repro needs and was reverted as corpus-inert on the current
   seeds (it changed no swept output).

Falsifiable fixture: a last-rep/free-tail pair where one voice rests into the
seam and the tail opening parallels the last rep's last sounding vertical — the
seam veto must re-pitch the resolvable side (and a clean seam left untouched).

> Re-scoped from "rest-aware merged grid" to "last-rep → free-tail seam veto"
> on 2026-06-19 after the joint-solve work (#0057/#0059/#0060). Stays `open`.
> The merged-grid rest-awareness fix was implemented and reverted (inert on the
> corpus, did not reach the seam); see `completed.md`.

## Update (2026-06-22) — the seam framing is STALE; this is the sub-beat figuration leak, deferred to #0070

Re-running the seed-200 repro on the current code: fault `10.4` (`79/67 ->
76/64`, parallel octaves) is now at offsets **9.375 -> 9.75 INSIDE "Episode
bars 7-12 C" (bar 10, mid-episode)** — NOT at a last-rep -> free-tail seam.
The episode structure drifted under the 2026-06-19 re-scope, so the
"last-rep → free-tail seam veto" direction targets a boundary this repro no
longer has. A seam veto built to that spec composed seed 200 with the fault
intact and never fired (it was reverted, uncommitted).

The offending note (`E5` at 9.75, voice 0) is a **sub-beat figuration fill**,
not a skeleton knot, and voice 0 **rests** 9.5 -> 9.75 while voice 1 attacks
through. So this is the same class as #0062-episode and the #0023/#0028
realised-pitch leak: the merged grid models the resting voice as sustaining,
so the joint guard sees a phantom 9.5 vertical that breaks the parallel the
checker (rest-aware) correctly reports. Knot-level vetoes cannot reach it —
the notes are figuration.

The only true prevention is rest-aware previous-ATTACK tracking inside the
joint-solve parallel guard (the hot HC3 path) — a core-solver change, risky to
the liked seeds, on a LOW-severity single non-accepted seed (200 is not in the
M0 set {13,42,3331}) that is **already detected** (it surfaces as error
`10.4`). Recommend: treat as #0062-episode was — **defer the prevention into
the [[0070-episode-figuration-head-agnostic-so-distinctive-heads-are-inaudible]]
figuration rebuild** rather than bolt a rest-awareness pass onto the core
guard.

## Resolution (2026-06-22) — WONTFIX as standalone; deferred to #0070

Operator chose deferral. Marked `wontfix` as a standalone item: the prevention
(rest-aware previous-attack tracking in the joint-solve parallel guard) is
folded into the [[0070-episode-figuration-head-agnostic-so-distinctive-heads-are-inaudible]]
figuration rebuild, exactly as the #0062 episode sub-class was. The parallel
remains DETECTED (checker error 10.4) — that is the standing contract — and it
is a single non-accepted seed (200 ∉ M0 {13,42,3331}). No bolt-on change to
the core parallel guard.
