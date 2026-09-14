---
id: 362
slug: bourree-bass-fitter-aborts-the-compose
severity: medium
disposition: open
scope: realizer
rules: []
blocked_by: []
---

## Problem

Three seeds in thirty abort the compose outright with

```
FAILED: no parallel-clean consonant chord-tone bass fits below melod...
```

This is a HARD failure, not a fault count: the piece is not produced at all. A ~10% abort
rate on a supported genre means one seed in ten is simply unavailable to an audition sweep,
and the message names the symptom (no candidate bass survived the filter) rather than the
cause (why the melody left no admissible bass).

## Repro

Reproduces identically on unmodified `master` -- verified this session in a clean baseline
worktree, so it is NOT caused by the 9-8 cadence work that surfaced it:

```
.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --seed 2003 --seed 2008 --seed 2016 --out output\base
```

All three seeds raise during compose. Seeds 2000-2029 otherwise succeed, so the failing set
is stable and small enough to bisect against.

## Why it is its own session

The failure is in the melody/bass fitting path, unrelated to the cadence layer that surfaced
it; folding a fix into a cadence change would make that change unreviewable. It needs its own
root-cause analysis: whether the melody is genuinely unaccompaniable (a generation defect
upstream) or the bass filter is over-constrained (a legality defect), and those two have
opposite fixes. Do not widen the filter before establishing which.
