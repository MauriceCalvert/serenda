---
id: 0016
slug: fugue2-genre-unplannable
severity: high
disposition: implemented
scope: planner/formal_planner.py, episode/episode_planner.py, planner/entry_planner.py
rules: [D015]
blocked_by: []
---

# fugue_2 genre cannot plan: every brief asserts in formal planning

## Repro

Every fugue_2 brief fails before rendering, deterministically and
seed-independently (verified at v1.2 M7 HEAD 8718883 and again after
the third-listening commits, 2026-06-11):

```
python tools/compose_cli.py <brief> --out output/tmp
# brief: genre: fugue_2, affect: Freude, home_key: C   (any seed)
```

| brief                          | seeds tested  | failure |
|--------------------------------|---------------|---------|
| fugue_2 / Freude / C           | 1, 7, 42, 99  | `Episode at bar 41: planned duration 7/4 > available 1 after 0 reduction attempts` (episode_planner.plan_episodes) |
| fugue_2 / Freude / G           | 1, 7, 42, 99  | same assert, same bar |
| fugue_2 / Klage / Am           | 1, 7, 42, 99  | `entries at bars 14 and 14 overlap` |

Two distinct failure modes, both structural (pre-render planning), so
no seed retry can escape them:

- **Major keys:** the episode planned at bar 41 wants 7/4 whole-notes
  but only 1 bar remains before the next fixed structure; the
  reduction loop makes 0 attempts before the assert.
- **Minor keys:** two entries are planned at the same bar (14) and the
  overlap assert fires even earlier, in entry planning.

## Analysis

The formal-planner geometry (entry/episode/cadence layout) has only
ever been calibrated against invention briefs: the v1, v1_1 and v1_2
batches are all inventions, and no fixture composes a fugue_2
end-to-end. fugue_2's differing parameters (48 default bars, extended
scope, 3-bar subjects, half-bar harmonic rhythm, stretto required,
journeys with 4 stations) produce layouts the episode planner cannot
fit. This is a latent v1-era defect, not a v1.2 regression — the same
asserts reproduce on earlier states of the tree.

Severity high: one of the two shipped genres is entirely
non-functional, and D015 (faults reported, never raised) is violated
in spirit — a user-reachable brief dies on an assert instead of
producing a traced, reportable outcome.

## Resolution

v1.3 N5 (2026-06-11). Two converging fixes:

1. The v1.3 N4 seed-aware geometry (bars drawn from GENRE_BARS_RANGE,
   arrival jitter, journey route selection, cadence budget) dissolved
   both planning asserts: the bar-41 episode-duration corner and the
   bar-14 entry collision were artifacts of the fixed 48-bar/4-station
   layout that fugue_2 always produced.
2. The fifth-answer pitch levels violated the pair convention
   pl[0] = 0 (a uniform -3 shift the octave-anchored writers reject);
   _answer_pitch_levels now normalises relative to its first level —
   a no-op for octave answers, so the frozen invention path is
   byte-identical.

First fugues a 2 ever composed end-to-end: fugue_2/Freude/C seeds
42/7/13 (46/46/47 bars, 4/1/2 errors) and fugue_2/Klage/Am seeds
99/1 (44/46 bars, 2/3 errors), all with grid, preparation, anacrusis
and coordinated spelling active. The episode planner's duration
reduction loop remains assert-on-failure (D015 tension) — if a
future brief corners it again, that is a new finding against
episode_planner robustness, not a reopening of this one.