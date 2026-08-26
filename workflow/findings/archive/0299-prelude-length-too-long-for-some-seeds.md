---
id: 0299
slug: prelude-length-too-long-for-some-seeds
severity: low
disposition: wontfix
scope: src/composition_model/device_schedule_model.py, src/composition_model/device_schedule_geometry.py
rules: []
blocked_by: []
---

# Prelude length runs too long for some seeds — should target ~30 bars

Operator audition 2026-08-15: `prelude_1002` (spine on) composed **68 bars**; the operator wants
preludes around **30**. The length is the device walk's self-sizing — `resolve_total_bars` = the sum
of each walked device's `span_bars` (`device_schedule_model`) — and is INDEPENDENT of the
harmonic-journey spine, which does not set `total_bars`. Some seeds draw long device chains and the
piece runs long.

## Repro
`compose --genre prelude --home-key C --seed 1002` → 68 bars (both flag off and on).

## Direction (summary analysis, not a fix on the spot)
The self-sizing walk has no length target. The clean route is a MINED prelude-length distribution the
planner draws against (the journey mine's `data/mined/preludes/prelude_journey.yaml` carries `size`
stats but not yet a per-piece bar-count population), or the harmonic-journey bar-budget (§1.2 of
`harmonic_journey_spine.md`) SETTING the length rather than the device walk — which is the spine's
stated design but is not yet wired (the walk still owns `total_bars`). A hardcoded cap is forbidden
(hardcoded-musical-parameters-forbidden); derive the target from the corpus.

## Resolution

Triaged **wontfix** on 2026-08-25 in the findings-drain pass: deferred ear/design work the operator chose not to pursue now.
