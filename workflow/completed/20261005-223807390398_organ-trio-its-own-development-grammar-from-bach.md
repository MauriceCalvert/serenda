## 2026-10-05 (22:38) — Organ trio: its own development grammar from Bach's organ-trio finales -- longer episodes, 40-50 bars

His ruling (2026-10-05): longer organ-trio episodes, by subject lengths, 40-50-bar pieces, the key plan unchanged. Record: design_fortspinnung.md S8.9.

Mined data/mined/organ_trios from BWV 525-530's finales (the first movements' subjects are unmeasurable: 4 of 6 refused, 2 works under the planner's blend of 3). The panel-layout mine now refuses and records a work it cannot class (no subject length under a non-transition opening run), as the entry-spacing mine does. Links in subject lengths: inventions p50 3.5, organ-trio finales p50 6.7 (the census's 6).

organ_trio.yaml: device_grammar organ_trios (grammar promoted), journey_shape inventions (new key, defaults to device_grammar elsewhere: fugue4, trio_sonata, sinfonia recompose byte-identical), body_bars_range [40, 50]. body_bars_range whitelisted as read (formal_planner) in the plan-fidelity contract.

Compose organ_trio C 1/2/5/6: 0 errors, 44-49 bars, entries 10/9/10/11, development episodes 5-11 bars (longest was 5). Transitional: the march still fills the episodes; not for his ear until FRAGEN fills them. Also fixed a stale test keyword (journey_station_shape_test: route_len -> route_lengths).
