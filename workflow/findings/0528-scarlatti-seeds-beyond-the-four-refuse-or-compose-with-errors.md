---
id: 528
slug: scarlatti-seeds-beyond-the-four-refuse-or-compose-with-errors
severity: high
disposition: open
scope: scarlatti (G3c lines: melody register, beat_bass line, surface)
rules: [L003, L021, D010]
blocked_by: []
assignee:
---

## Problem

Every scarlatti gate so far has composed the same four seeds (C/1, G/2, Am/2, Dm/4), all clean. Sixteen other seeds
(W4-03's style scorecard, keys rotating, seeds 1-16) show the genre is not robust: **2 of 16 refuse** and **3 compose
with checker ERRORs**. All five reproduce identically on master before G3d.2 (`76f3cda96`) and on G3d.2a
(`cc0225260`), so they come from G3c's lines, not from the grips or the priced bass (G3d.2p even cut their warnings:
D/3 14 -> 6, F/4 24 -> 9, Gm/16 18 -> 6).

| Seed | Outcome |
|---|---|
| Dm/6 | refused: `surface lead note MIDI 91 at 123/16 is outside the singing band` |
| F/12 | refused: `surface lead note MIDI 91 at 17/8 is outside the singing band` |
| D/3 | 2 ERRORs: `unresolved_struck_second` (soprano and bass) bars 6 and 18, beat 3.5 -- E4 against D4, both leave by leap |
| F/4 | 1 ERROR: `literal_repeat` (bass) bars 30-31 -- a 3-event cell looped 3x |
| Gm/16 | 1 ERROR: `masked_resolution` (bass and soprano) bar 65 -- C4 resolves by leap to F3 while D4 sounds 2 st away |

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre scarlatti --home-key Dm --seed 6 --out <dir> --mechanical --no-pdf
```
(likewise F/12, D/3, F/4, Gm/16; each about 5 s; logs in the session's `output\w4_ours16\`, and on the two older trees
`D:\q1\_w4_out_76f3cda96\`, `D:\q1\_w4_out_cc0225260\`).

## Coverage

16 seeds, 8 keys: 11 clean, 3 with ERRORs, 2 refused -- about a third of seeds. The Q1 sets and every G3 gate compose
only the four.

## Impact

A third of scarlatti seeds cannot be delivered (refused, or carrying a checker ERROR). The genre's gates certify four
seeds and say nothing about the rest; any published piece drawn on another seed is at risk.

## Fix sketch (design needed -- why this is a finding)

Three distinct causes, each needing analysis of G3c's line construction, none in reach of the W4 study:

1. **The lead's register**: two seeds put the surface lead at MIDI 91, above the singing band -- a planning-time
   register (the frame's `mel_high`, the figure deployment's seat, the head transposition) that the surface asserts
   on. Trace where 91 is chosen; the band must bind before deployment, not refuse after (L021).
2. **The bass line's ERROR kinds** (`literal_repeat`, the struck 2nd against the soprano, `masked_resolution`): the
   `beat_bass` search (`gait.gait_bass` legality + `gait_bass_priced`) is hard only on its own predicates; these three
   checker ERROR kinds are not in its legality. Per CLAUDE.md *Out of the rut*, a generator is hard on checker ERROR
   kinds: read them through the checker's own finders (L017), as G3d.2p reads the two warning kinds.
3. **The gate**: add a seed sweep (e.g. 16 seeds) to the scarlatti gate so robustness is measured, not assumed.
