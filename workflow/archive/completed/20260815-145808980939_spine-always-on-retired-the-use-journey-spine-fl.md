## 2026-08-15 (14:58) — Spine always-on: retired the use_journey_spine flag

The planned harmonic-journey spine is now unconditional for the prelude. Retired the
experimental `use_journey_spine` brief flag (operator ruling 2026-08-15). The gate is now
data-driven: `device_schedule_spine.has_journey_spine(brief)` is true iff the brief's
schedule_type ships a mined journey artifact (data/mined/<schedule_type>/*_journey.yaml).
The prelude ships prelude_journey.yaml -> always plans its journey; the invention ships none
-> byte-identical dominant walk (off-path unchanged).

Confirmed by compose: prelude seed 1002 plans C->Am->C (a submediant excursion the dominant
walk never makes), one final PAC, no interior cadence (#0289 renderer-fix verified; ear-gate
still the operator's). 112 targeted spine/device-schedule/brief tests green. Landed 0c83e858.

Doc drift cleared same-commit: harmonic_journey_spine.md flag framing retired, measurement
history preserved.
