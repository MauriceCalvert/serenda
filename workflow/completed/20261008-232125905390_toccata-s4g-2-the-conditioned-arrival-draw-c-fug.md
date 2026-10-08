## 2026-10-08 (23:21) — toccata S4g.2: the conditioned arrival draw (C) -- fugue refusals D 11->4, Dm 8->1; toccata_work audition D/1004, Dm/1009

toccata_implement.md S4g.2, his "go ahead with C": the key journey's arrival draw is CONDITIONED on one area holding
the room of the walk's shortest sequence panel (`any_area_extra_bars`, set by the imitative reservation to entry_bars +
the shortest mined D.sequence run >= MIN_EPISODE_BARS: 1 + 3 for the inventions slice), the jitter drawn again on its
own stream until an area holds it (cap WALK_ATTEMPTS_MAX, moved to common.constants), then refused naming the areas;
the floor adds it once where there are arrivals; driver_weave.first_plannable's wrong message fixed.

Measured before building (the census printing each area's room as the design counts it): the design as written would
have rejected the first draw of five seeds that plan today. Folded: the tonic return IS a development area (the
development runs on to the recap inside it; its room past last_area_min_bars is exactly the head the tiler seats).
Kept as designed: the reservation charges each area the carried cadence's bar though only body//14 survive -- its one
predicted collateral, D 2015, redrawn.

THE GATE, the census (fugue4, toccata work's overrides, seeds 2000-2039): D 11/40 refused -> 4/40, D minor 8/40 ->
1/40; 59 of 80 seeds identical. Still refused (named): D 2010, 2024, 2025, 2034, Dm 2024 -- their only room is the
tonic return's head, which takes a sequence only as the walk's last panel. Surprise: Dm 2008 and 2025 moved; measured,
they now plan their DRAWN subject (0 refused before it) where the planner had refused it and a substitute planned --
the rescue one level down, in first_plannable's subject walk. AFTER: docs/Tier3_Design/toccata/fugue_plan_census_after.txt.

Tests: tests/key_planner_arrival_redraw_test.py (new), tests/planner_body_floor_test.py (O3 arithmetic on the clamp's
bounds, the model's floor with the new term); the gate (toccata_*, assembly, vector_resolver_idiom: 218) and the
plan-level imitative tests (444) green.

Audition of toccata_work (one major, one minor, different chains): Dm/1009 `sequence` (fugue seed 2009, refused before
this change), 60 bars, errors 0, delivered d:\downloads\serenda\toccata_work_Dm_1009_c. D/1006 `fast` REFUSED in its
toccata OPENING's struck-support search (BWV 910/1 row, no inner parts at strike 3 of 6) -- outside this change (the
sectional model reads no journey bound), the same wall S4e recorded on Dm/1002's approach: an open item, now two seeds.
D/1004 `fast` in its place (fugue seed 2006, refused before this change): 60 bars, errors 0, delivered
d:\downloads\serenda\toccata_work_D_1004_c. No Bob (he auditions).
