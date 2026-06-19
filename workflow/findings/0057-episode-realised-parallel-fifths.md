---
id: 57
slug: episode-realised-parallel-fifths
severity: high
scope: episode/episode_planner, episode/episode_renderer
rules: [D012, D013]
blocked_by: []
disposition: open
---

# Episode realisation can emit parallel fifths the generation guards miss

The pair gate and `_cs_realised_clean` check parallels only on the
canonical STATEMENT walk; the episode planner/renderer place fragment
material at their own realised octaves, which can form parallel perfect
fifths that no statement-frame check sees.

## Repro

Full (`briefs/full.yaml`, default tunables), seed 13 (surfaced after
#0056's R014 fix shifted this seed's subject selection):

```
8.2  parallel_perfect (0,1): parallel fifths 57/8->29/4: 59/52 -> 62/55   # Episode bars 7-10
22.2 parallel_perfect (0,1): parallel fifths 169/8->85/4: 55/48 -> 59/52  # Episode bars 21-24
```

Both are hard ERRORS, both inside episodes (`Episode bars 7-10`,
`Episode bars 21-24` in `full_C_13.trace`), not at an entry or the
statement. The exposition entries on this seed are clean (#0056).

## Direction

The realised-parallel authority (`check_piece`, the same one #0028 uses for
the statement walk) must also govern episode realisation -- either as a
selection filter over episode fragment placements, or by constraining the
episode renderer's octave/fragment choice so two voices never move in
parallel fifths/octaves across an episode common offset (D013). A statement
clean pair is not sufficient; the episode is a separate realised surface.
Needs a falsifiable fixture: an episode placement that yields a parallel
fifth which the guard must reject.
