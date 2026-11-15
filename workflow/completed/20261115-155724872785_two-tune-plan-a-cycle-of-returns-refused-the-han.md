## 2026-11-15 (15:57) — two-tune plan: a cycle of returns refused -- the hang that took the full suite down

The full suite hung at tests/two_tune_plan_test.py::check_spans_too_short_for_his_rates_are_refused_never_short_changed
and took the machine down once (no page file). A stack sample put it in two_tune_plan._maps: since d4852f407 a
return of a return follows its chain to the first source, and the test's pairs ((5, 25), (25, 5)) are a cycle, so
the walk never ends. A cycle of returns is now refused by name ("copy one another in a cycle ... a planner fault"),
REJECT fixture check_a_cycle_of_returns_is_refused (a pair cycle and a return of itself); the test's case is
((25, 5), (15, 35)), which still puts a return in both spans and reaches the refusal it was written for. The file's
10 tests pass in 0.5 s; lawcheck --new-only clean; validate OK.
