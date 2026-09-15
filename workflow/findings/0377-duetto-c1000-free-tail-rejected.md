---
id: 377
slug: duetto-c1000-free-tail-rejected
severity: high
disposition: open
scope: episode
rules: [L030, D003]
blocked_by: []
---

## Problem

`duetto` in C at the audition seed 1000 does not compose on the committed library. The episode
renderer rejects the piece: the directed free tail at bar 11 has no clean two-voice solve, even at a
full-octave follower knot window, and L030 forbids the degraded leader-aware organum, so the compose
aborts (`src/episode/render_free_tail_voices.py:350`, `_free_tail_pair_voices`). The refusal itself
is right; the defect is upstream, in whatever puts that tail out of reach (the subject draw or the
register seat, as the assertion says).

A second, smaller defect travels with it: the rejected piece never says which library subject it
drew. The abort comes before the `.brief` (`drawn_subject`) and the `.trace` are written, so the
failure cannot be debugged without re-running under a debugger (D003).

## Repro

On master `cfd6d3e3`, and identically on `5a93f623` (before the subject-library repair and before
`e0071b79` / `751a3094`), so it is not caused by any of them:

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1000 --out output\duetto_c1000
```

Stack: `driver.compose` -> `_render_body_stages` -> `driver_pipeline._render_episodes` ->
`episode_renderer.render_episode` -> `render_free_tail._render_free_tail` ->
`render_free_tail_voices._free_tail_pair_voices` (assertion at line 350).

## Coverage

Found 2026-09-15 while composing the Step-2 baseline of the subject-library repair
(`d:\downloads\serenda\subject_library_repair_handoff.md`). The next seed, 1001, fails differently
(#0378), so no duetto in C at the convention seeds composes on the committed 1-bar frame. Other keys and
seeds are unmeasured.

Two more seats of the same class surfaced on 2026-09-15 while re-sweeping the 1-bar library (each library
change reshuffles which row a seed draws, so which seeds fail moves with it; the draw was computed from the
manifest and verified against a composed `.brief`):

- invention C/1000 on the density-neutral re-sweep (never promoted): the directed free tail at bar 17,
  same assertion as above, on `subject_C_43_117` -- four crotchets. That subject class is now refused at
  composition (at least six notes, two note values before the close; `gesture_legal`, `a6809cce`).
- duetto C/1002 on the library promoted after that rule: `Episode bar 7 (rep 0): no rhythm transform yields
  a clean two-voice texture` (the repetition render, not the free tail) on grail `prize_C_91_18`, an
  eleven-note subject (eight 16ths, a crotchet, a 16th, a dotted 8th) that is legal under every subject
  rule. The same seed composed on the previous library's `prize_C_3_04`. Operator ruled: promote anyway and
  record it here.

**The refusal follows the row, not the key (2026-09-15, survey tranche D, on `5bf772b7`).** The library draw
ignores the key: seed 1000 drew `prize_C_67_16` in G, D and F alike. **duetto G/1002** fails with the same
message as C/1002, `Episode bar 7 (rep 0): no rhythm transform yields a clean two-voice texture`. That makes
it the same row at the same seed in another key, not an independent case. **duetto G/1000** failed the same
way on the library before `5bf772b7`, and composes error-clean on it. G/1001, D/1000 and F/1000 compose
error-clean too.

## Impact

The duetto cannot be auditioned at the runbook's seed convention, and the repair's composed-piece A/B
has no duetto baseline. The duetto is the one genre that draws the grail rung.

## Fix sketch

Analysis first, no knob: (1) make a rejected piece name its drawn subject (log the stem before the
body stages, or write the `.brief` before rendering) so the failure is self-describing; (2) with the
stem known, determine whether the infeasibility is the subject (its register or head against the
episode's follower band) or the episode plan for any subject at this seat, by re-composing with the
same row pinned (`--subject <stem>`) and a different row at the same seed.
