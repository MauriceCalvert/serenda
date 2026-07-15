---
id: 0163
slug: spun-gesture-cross-seed-parallels-and-seat-crash
severity: medium
disposition: open
scope: src/figuration/figuration_spun_cell.py, src/figuration/figuration_spun_gesture.py, src/figuration/_skeleton.py
rules: [D012, D013, L003]
blocked_by: []
---

# The spun_gesture texture has pre-existing cross-seed parallels and a figure-seat crash on narrow compasses

Across a seed/key sweep of `prelude_fortspinnung` (11 seeds x 5 keys = 55 pieces), the shipped
spun_gesture texture produces two classes of pre-existing defect that are **not** caused by the
device-schedule VM rework (they are IDENTICAL in state/rotate mode and in the new develop/rosalia
mode — ~10-12 pieces with errors + 4 crashes in both):

1. **Parallel octaves (D013).** Over a long descending-fifths spin the descending figure and the
   held strong-beat support complete consecutive octaves at common offsets (e.g. seed 1002/C:
   `74/50 -> 65/41`, both voices two octaves apart moving in parallel). The support's imperfect-
   consonance preference is meant to guarantee the "all-imperfect" invariant, but a systematically
   descending figure against a held support defeats it at some seams.
2. **Figure-seat crash (L003).** On a narrow instrument compass in some keys the figure root cannot
   be octave-placed: `_skeleton._voice_octave` asserts `no octave places the figuration root
   (degree 3 of 'C', span +2) inside instrument range [53, 65]` (seed 1007, several keys). A hard
   born-in-compass abort, not a logged fault.

The audition target (fortspinnung **seed 1000**, all keys) is clean; these bite other seeds/keys.

## Repro

```
for seed in [1001,1002,1007,3331,99]:
  for key in ['C','G','Am','Em','Dm']:
    compose({'genre':'prelude_fortspinnung','seed':seed,'home_key':key})
# seed 1007/{C,G,Em,Dm}: AssertionError from _skeleton._voice_octave (seat crash)
# seed 1001/Am, 1002/{C,Em,Dm}, 99/{C,Am,Dm}, ...: parallel_octave/unisons ERROR
```
Forcing `spun_develop=None` (rotate/state mode) reproduces the same counts, confirming these are
texture-level, not develop-level.

## Fix (deferred)

Two independent fixes: (a) the support (or a moving peer) must break the systematic parallel over a
descending spin — either give the develop spans the dialogue peer's active parallel-veto second
voice, or add a D013 common-offset check to the held support's selection; (b) the figure seat must
widen or re-octave when a narrow compass cannot hold `root + span` (fix `_voice_octave` / the seat,
never clamp the pitch — L003). Both are spun_gesture-texture work, out of scope for the VM rework.
