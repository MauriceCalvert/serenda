---
id: 341
slug: register-frame-draw-two-unimplemented-spec-clauses
severity: low
disposition: implemented
scope: planner.register_frame_draw
rules: []
blocked_by: []
---

## Problem

Two spec clauses the S1 frame draw does NOT implement -- split off from the #0335 rider list
because each is a distinct mechanism (a trace wiring; a device-schedule dependency), not part of
the apex-clamp fix. Both are silent deviations from `register_authority_specs.md`.

**(A) `floor_exception` is loaded but never stamped into the trace (§9.1).** The under-floor
ruling is read into `RegisterArtefact.floor_exception` (`register_frame_load.py:120,137`) and
gates the population assert, but §9.1's other half -- "stamps the ruling into the trace" -- is
unimplemented. `RegisterFrame` does not carry `floor_exception`, and `register_plan_lines`
(`src/planner/register_trace.py:17`) builds the R1 line from `frame` alone, so the trace never
records that a piece drew from a floor-exempted hull (the 15 two-part inventions). Wiring it needs
the field threaded `draw_frame` -> `RegisterPlanResult`/`run_register_plan` -> `trace_register_plan`
-> `register_plan_lines` (four signatures).

**(B) `_apex_span` ignores the §12.2 B.3 `climax_block`/`widen_climax_panel` intersection.**
Spec §12.2 B.3 (~L862): the apex window is "(apex_frac position) ∩ `climax_block`/
`widen_climax_panel` where it fires". `_apex_span` (`register_frame_draw.py:99-107`) computes only
the apex_frac position -- it never intersects the device schedule's climax block, because
`draw_frame` has no access to the device schedule. Narrow reach (only the `late_singleton` shape
takes a tight apex window at all), but an unrecorded deviation.

Found by the 2026-08-28 multi-agent adversarial review (0db021cf..8b42434c), carried as riders on
#0335 and split out here when #0335 was drained (the apex clamp + quantile fallback + the
mechanical riders landed; these two did not, being separate mechanisms).

## Repro

- (A) `git grep -n floor_exception src/planner/register_trace.py` -> no hit; compose any invention
  (floor-exempted `inventions` hull) and read the `.trace` REGISTER block -> no floor-exception row.
- (B) `register_frame_draw.py:99-107` -- `_apex_span` takes no device-schedule / climax argument.

## Impact

Latent. (A) is a trace-completeness gap: a floor-exempted draw is indistinguishable in the trace
from a full-population one -- a review reading the trace cannot see the exemption was in play.
(B) narrows to `late_singleton` apex windows, which the current prelude/invention draws rarely
take; the apex window may sit outside a climax block the schedule declared.

## Fix sketch

- (A) Thread `floor_exception` from the artefact through the draw result to `register_plan_lines`
  and print it on the R1 line (or a dedicated row) when non-None. Ship a fixture: an invention (or
  a synthetic floor-exempted hull) whose trace carries the exemption.
- (B) Give `draw_frame`/`_apex_span` the device-schedule climax block (thread it from
  `run_register_plan`, which has the plan) and intersect the apex window with it; OR, if the S1
  dark frame genuinely should not see the schedule, RECORD that deviation in §12.2 B.3 / §10 as a
  deliberate S1 limitation rather than leaving the spec claiming an unimplemented intersection.

## Resolution

Implemented 2026-08-28 (`s/register-defect-drain`). Both clauses closed; byte-inert on render
(both are trace/spec only) -- verified by before/after prelude AND invention composes: `.note` +
`.mid` byte-identical, the prelude R1 line unchanged.

- **(A) `floor_exception` stamped into the trace — FIXED.** Threaded from the artefact through the
  trace: `run_register_plan` binds the artefact it already loads for `reach_bounds` and passes
  `artefact.floor_exception` to `trace_register_plan` -> `register_plan_lines`, which appends
  ` | floor_exception <ruling>` to the R1 line ONLY when present (a full-population draw's line is
  byte-unchanged). `_canon_plan` passes None (no artefact). Verified: an invention compose (the
  floor-exempted `inventions` hull) now carries
  `floor_exception operator-ruling-2026-08-27-invention-slice-is-the-15-two-part-inventions` on R1,
  while a prelude (full-population) R1 line is byte-identical. Fixtures:
  `register_trace_test.check_floor_exception_is_stamped_into_the_r1_line_when_present` +
  `check_a_full_population_r1_line_carries_no_floor_exception`.
- **(B) `_apex_span` climax_block intersection — RECORDED as a deliberate S1 limitation (no code
  change).** The S1 frame draw is schedule-blind by construction (`draw_frame` takes no device
  schedule; the schedule is `run_register_plan`'s), and `climax_block` returns None on every live
  slice (inventions/preludes), so the intersection is a no-op today and the apex_frac-only
  computation is correct. Threading the schedule into the dark frame would violate its isolation for
  a case that never fires, so the deviation is now recorded in spec §12.2 B.3 as an explicit S1
  limitation with the wiring to do when a slice whose schedule fires a `climax_block` is drawn -- no
  longer a silent gap. (Also on #0341's re-scope note in the same spec bullet.)
