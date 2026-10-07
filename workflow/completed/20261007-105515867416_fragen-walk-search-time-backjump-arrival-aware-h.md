## 2026-10-07 (10:55) — FRAGEN walk search time: backjump, arrival-aware half bars, lazy laws; still dark

FRAGEN walk search time (his item 2), design_fortspinnung.md S8.13.16. STOPPED at the hard stop; the walk stays DARK.

Measured first (the engine instrumented on fugue4's 12 BUDGET episodes): ~4,100 of 6,600 nodes were REPLAYS (a walk dead in bar 1 re-proven under every landing -- the failure memo keyed by the whole plan); phantom refusals (the checker read the walk-so-far's end as the end of the line: parallels across the unwalked hole to the next span, "never resolved" seconds); the reachable set blind to the verified list; a node's cost in eager laws.

Landed (sound by measurement: every OK episode whose chain is unchanged sounds identical, no verify assertion):
- F1 the BACKJUMP: a plan whose walk fails short of the landing has its run prefix checked once against the prefix's own reachable set (reachable(through=u)); a refused prefix is never extended or landed.
- F2 a half bar judged WITH ITS ARRIVAL; the foundation's next-span notes never context (as first built they bridged the hole and masked a real parallel -- sinfonia C 1 bar 14 asserted; corrected, must-reject fixture).
- F3 the laws run lazily in rank order (same sequence; a node about half the cost).
Refuted and withdrawn (each measured on the six captured pieces): a forward check on every admitted run, without and with the prefix's reachable set (4 OK -> BUDGET: passing checks cost more than the plans they spare), and a START check on first-bar runs (C 4 bar 20 OK -> BUDGET).

Result vs S8.13.15 on fugue4 C 1-4, 6 + sinfonia C 1: OK episodes cheaper (C 6 bar 10 542 -> 161 nodes, C 2 bar 25 292 -> 77), C 3 bar 21 resolved, 4 OK episodes better-ranked; but 11 of 43 still exhaust the budget, fugue4 complete 62%. Real path, walk switched on for the measurement only: sinfonia C 1 composed fully walked in 97 s (was 126), .note byte-identical to the render Bob read; fugue4 C 1 still fails (313 s) on bar 14 PLAN-EMPTY -- fill rate, not search. Diagnosis: on 3-4-bar episodes the admissible (runs, walk) set is thin and deep in rank order (first runs chosen blind to the bass's join); the cure is a construction, not a faster search. Next: the fill-rate design round (S8.13.15 list). Tests: tests/weave_walk_search_test.py (10).
