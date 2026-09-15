---
id: 384
slug: chord-quality-draw-reaches-only-the-prelude
severity: medium
disposition: open
scope: composition_model
rules: [D018]
blocked_by: []
---

## Problem

The mined chord-quality draw (`planner_authority.md` S10.3c, #0290) reaches one genre family.
`plan_harmonic_grid` takes `quality` as an opt-in (`src/planner/harmonic_planner.py:251-256`; the
default None leaves "every existing genre unchanged"). The only caller that passes it is
`device_schedule_model` (`src/composition_model/device_schedule_model.py:328`), which is the
prelude. The other five grid builders plan every diatonic slot as the single triad its degree
implies:

- `composition_model/imitative.py:284` (invention, duetto, sinfonia)
- `composition_model/periodic.py:285`
- `composition_model/prelude_arch.py:329`
- `canon/canon_spans.py:98`
- `composition_model/canon_engine_model.py:172`

So an invention plays plain diatonic triads on roots where Bach draws 18 chord types.

**In a major key the extension adds no chromatic notes.** Since `0c4d6f20` the draw's palette is
`locally_complete_qualities`, and a MAJOR key unions a single scale form, so every quality drawn in
major is diatonic (`planner_authority.md:929-938`). In MINOR the harmonic and melodic forms raise the
6th and 7th, and the route does add non-diatonic pitch classes. That is where an A/B can be heard.

A stale comment rides along: `device_schedule_model.py:319-322` still says the two callers passing
`quality=` are in `composition_model/figuration.py`. That module was deleted at `ea2e17f3`.

## Ruling (operator, 2026-09-15)

Extend the draw genre by genre, as an ear A/B, the invention in a minor key first. Canons are
excluded (closed 2026-09-14). The decision is recorded in `planner_authority.md` §11.7e.

## Repro

```
git grep -n "quality=quality_context" -- src
git grep -n "plan_harmonic_grid(" -- src
```

The first shows one caller. The second shows six grid builders.

## Fix sketch

1. Predict first, on paper: the invention's `distinct_pcs` and which slots gain a non-diatonic
   pitch class at one minor-key seed (e.g. `invention Am 1000`). Read them from
   `result.plan.harmonic_grid`, never from the trace labels.
2. Pass the quality context from the imitative model's grid build for the invention only. Duetto and
   sinfonia share that builder, so gate them out until each has had its own A/B.
3. One confirming compose, the checker at zero errors, Bob then Chaz, then the operator ranks the
   A/B. Correct the stale comment in the same change.
4. Next genre only after the invention's verdict.

## Why its own session

It changes the harmony of a live genre, so it needs its own prediction and an ear A/B. The survey
close-out that surfaced it only filed it.
