## 2026-10-11 (11:00) — plan_execute phase 1: the capriccio planned and executed -- no search, 24/24 seeds compose clean

The capriccio's three searches (the chordal body, the support's inner parts, the runner) and the sweep's restate retry
replaced by plan-then-execute (docs/Tier3_Design/plan_execute.md S7.2, S7.2.1). Measured first: each search made a
strict executor that asserts at a dead step with its counts; 24 capriccios screened at once died early, every one. The
causes became plausibility facts read before each choice: a dissonance lands only where the next strike resolves it
onto a consonance in a set it can play (chordal_lands, backward and memoised); the hands hold every onset of a strike;
a struck 2nd left open, or two dissonances, owed jointly to the next strike; no top line that loops alone; the next
strike can still play; a support's sets held with the runner's reserve and walking on (support_inner_plan); a sweep
anchor that turns back at the band's edge. Deleted: _search/UNWIND, the attempt loop, the give-way after execution,
_finish's re-pricing, both supports' budgets and second pass, the restate retry's silent restatement. Kept: the
plan-time give-way (a cell no set plays alone takes its kind's next). Screen: 24/24 compose, 0 ERRORs, 22-84 s. Bob:
D/1016 one BLOCKER (b19-20, a resolution onto a dissonance; fixed at the rule), then none; Am/1001 none; FLAWs only
(filler inner parts, the body's cell stamped). law_metric_class_test (red at the hand-over) re-seeded on its own
instruction. Phase 2's inventory re-run: plan_execute_phase2_inventory.md.
