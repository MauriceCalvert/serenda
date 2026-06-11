---
id: 0013
slug: episode-scale-uses-home-mode
severity: high
disposition: implemented
scope: episode/episode_renderer.py
rules: [L009, L017]
blocked_by: []
---

# Episodes render local keys in the HOME key's mode

## Repro

Compose either v1.2 smoke brief and read the unwarranted_chromatic
faults the new grid-aware checker reports (v1.2 M4):

- `briefs/v1_freude_c.yaml --seed 42`: F#/C#/G# inside the Am key
  area (bars 17-21) — the A MINOR episodes have been sounding in A
  MAJOR;
- `briefs/v1_2_klage_am.yaml --seed 99`: Ab/Bb inside the C key area
  (bars 13-16) — the C MAJOR episodes sound in C MINOR.

## Cause

`driver.compose` computed `mode = parse_key(brief.home_key)[1]` once
and passed it to `render_episode`, which combined that GLOBAL mode
with the LOCAL `spec.from_key` root for every scale lookup
(`_degrees_to_notes`, solver tritone sets, pl ranges). Whenever a
journey area's mode differs from the home mode — vi in every major
journey, III in every minor journey — the episode renders the local
root with the wrong scale. Every v1/v1_1 batch is affected (the Am
areas of all five C major pieces); the fault class was invisible
because no checker examined scale membership before the
unwarranted_chromatic check landed.

## Resolution

`render_episode` no longer takes a mode parameter: mode is derived
from `spec.from_key` (single source of truth, L017), as
episode_planner already does. The driver's global-mode computation
is gone. The v1.2 batch regenerates with correct local scales;
the unwarranted_chromatic faults above disappear (driver smoke runs
in the M4 commit).
