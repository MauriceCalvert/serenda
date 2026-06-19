---
id: 58
slug: joint-solve-misses-parallel-across-a-rest
severity: low
scope: episode/episode_solver, episode/episode_renderer
rules: [D013]
blocked_by: []
disposition: open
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
parallel_perfect (0,1): parallel octave/unisons 75/8->29/4: 79/67 -> 76/64
```

In `Episode bars 7-12`. `full_C_200.note`, voice 0 (upper): G5 (79) at
onset 9.375 for a quaver -- it ends at 9.5 -- then E5 (76) at 9.75. Voice 1
attacks F4 (65) at 9.5 while voice 0 is silent. The two voice-0 *sounding*
notes (G5 at 9.375, E5 at 9.75) form parallel octaves with voice 1's G4->E4;
the 9.5 offset is not a common offset (voice 0 rests), so it does not break
the parallel -- but the merged-grid solve treats voice 0 as sustaining G5
through 9.5, so its 9.5 vertical (G5/F4, a second) masks the parallel.

Pre-existing and identical to the pre-#0057 baseline (the per-voice solves had
the same blind spot); not a regression of the joint solve. Severity low: octave
across a rest, one swept seed.

## Direction

Make the merged grid rest-aware: a grid position whose realised duration ends
before the next merged onset contributes a SILENCE at the intervening offsets,
not a sustain. The parallel/dissonance checks must then compare a voice's
consecutive SOUNDING verticals (the checker's `_pair_common_offsets`
contract), not the raw merged steps. Equivalently, drop the phantom-sustain
offsets for a voice that rests there from that voice's HC3 "previous vertical".
Needs a falsifiable fixture: a pair where one voice rests between two notes
that parallel the partner, which the rest-aware solve must reject (and a
companion sustained pair it must accept unchanged).
