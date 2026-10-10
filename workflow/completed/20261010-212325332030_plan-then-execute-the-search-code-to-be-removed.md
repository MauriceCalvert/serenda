## 2026-10-10 (21:23) — Plan, then execute: the search code to be removed (design, on hold)

The operator ruled on 2026-10-10 that the engine searches where it should plan: "remove all the search code. back to
basics. plan properly and then execute, it must pass or there's a bug". Design and hand-over:
docs/Tier3_Design/plan_execute.md. Planner (may optimise exactly) -> plausibility check -> executor (left to right,
best of local options, never backtracks) -> checker once. Four sweeps inventoried about 110 search sites. Phase 1 the
capriccio, phase 2 the woven fugue. The project is on hold for about a month; section 7 is the work to be done.
Also landed: pytest-xdist in the dev extras (the full suite in about 5 minutes on 16 workers).
