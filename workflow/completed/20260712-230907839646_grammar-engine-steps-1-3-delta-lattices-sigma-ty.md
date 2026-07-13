## 2026-07-12 (23:09) — Grammar engine: steps 1-3 (Delta lattices + Sigma type-machine)

Building the BaroqueGrammarModel formal core per docs/Tier3_Design/baroque_grammar_engine.md SS9, in worktree serenda-wt/grammar-engine (branch s/grammar-engine). New package src/baroque_grammar/.

STEP 1 (dimension schema Delta): dimension_schema.py -- the closed schema, each dimension classed once as CONSTRAINT (meet-folded, narrow-only) or DEFAULT (cascade), each constraint naming its LatticeKind. 13 constraint dims + 2 default. "Drawn" is not a third bucket.

STEP 2 (lattices + meet): five lattice kinds -- SET (powerset intersect), INTERVAL (integer band), MIN (panel_ceiling), CONJUNCTION (cell_traits clause-union, order reversed), REFINES (tonal_plan poset). lattice_meet.narrow folds one node against the accumulated meet, rejecting EMPTY (contradiction) and WIDENING (child re-admits what an ancestor narrowed; meet(x,acc)==x identity) with located messages. constraint_fold folds a chain to one ConstraintMap. 10 fixtures green (a widening attempt per kind + empty-meet + confluence + positive narrow).

STEP 3 (finite tonal type Sigma): sigma_state (Region ~10 slots, Forces, Currency, the flag record), verb_name (the closed 14 verbs incl. LIQUIDATE -- a doc SS1 partition gap), per-verb partial transitions (material/frame/surface), the dispatch table, sigma_walk (panels + fresh-frame delegation), sigma_accept, sigma_check.type_check. TRANSIT(retransition) is the unique dominant_locked writer; a terminal home CLOSE clears terminal_owed exactly once. 9 fixtures green: ThroughComposed arch + RoundedBinary recap ACCEPT; recap-before-lock, contrast-over-ceiling, unbalanced-depth, delegate-close-not-discharging-parent, double-terminal-close, ANSWER<2-voices, hanging-pedal all REJECT.

All lawcheck-clean (M008/L019/L022/A001). Tests: tests/baroque_grammar_lattice_test.py (10), tests/baroque_grammar_sigma_test.py (9). Next: step 4 sentence-patch ops, step 5 RESOLVE, step 6 verb stubs, step 7 prelude node tree + reproduce the spun_gesture anchor.
