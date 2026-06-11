---
id: 0010
slug: fragmentation-cs-rep-overlap
severity: high
disposition: implemented
scope: entry/entry_renderer.py
rules: [D008, R016]
blocked_by: []
---

# Fragmentation CS fragment bleeds into the next repetition

## Repro

`python tools/compose_cli.py briefs/v1_2_klage_am.yaml --seed 99 --out
output/_m3_smoke` (first A minor composition, v1.2 M3). Crash:

```
AssertionError: check_piece: overlapping notes in voice 0 at onsets
135/8 and 135/8 - a voice is monophonic; fix the renderer (D008)
```

raised from the entry planner's realisation gate while rendering a
fragmentation candidate.

## Cause

`render_entry` (fragmentation branch) sequences head cells every
`head_span` = sum of the LEAD's first four head durations, and emits
the CS head delayed by `FRAGMENT_FOLLOWER_DELAY` (1/8) with `end` =
the ENTRY end, not the repetition end. Any CS head longer than
`head_span - 1/8` therefore runs past the repetition boundary into
the next repetition's CS notes — in the crashing case the fourth CS
note lands at exactly the next repetition's first CS onset: two
notes in one voice at the same onset. The C major batches (v1/v1_1)
never drew a pair with such CS head durations; the first Klage pair
(seed 99 -> generator seed 1735072617) does.

## Resolution

Each repetition's lines are now R016-truncated to the repetition
window: `rep_end = min(rep_start + head_span, end)` passed as `end`
for both voices. The lead is unaffected (its head sums to exactly
`head_span`); the CS fragment's tail is truncated at the repetition
boundary, which restores per-voice monophony by construction
(generator prevents, D010). Regression test:
`tests/entry_renderer_test.py::check_fragmentation_cs_stays_inside_its_repetition`.
