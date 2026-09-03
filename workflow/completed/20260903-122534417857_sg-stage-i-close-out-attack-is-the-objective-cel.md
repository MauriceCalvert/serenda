## 2026-09-03 (12:25) — SG Stage I close-out — attack is THE objective, cell path deleted

Closed out Stage I per the additive ruling (a new mechanism sits behind a switch UNTIL the
ear approves, THEN the old path is deleted in its own commit). The operator ear-approved the
per-attack objective on the 2-voice subject-solve A/B.

DISCOVERY before writing any code: the "per-cell path" was NOT dead. objective_melodic /
objective_duet had THREE live consumers, but the A/B covered only one:
  1. objective.add_objective -> solve_best/solve_drawn (the 2-voice subject solve) -- ear-approved.
  2. solve_layered (the 3-voice CS2 DCP sweep, subject_dcp_run -> layer_one) -- used the cell
     term-builders directly, never in the A/B.
  3. objective_realised (episode-exchange realised ranking, render_certified_exchange & friends)
     -- used the scalar cell weights, never in the A/B.
The operator named only objective_realised. Deleting the two files therefore either broke the
build or forced an un-audited objective change onto the 3-voice library + every episode piece.
Put the scope call to the operator; ruling: MIGRATE EVERYTHING to attack, delete the files,
ear-check the un-audited paths (3-voice + episodes) on a later audition.

DONE (worktree s/sg-objective-default):
- objective.py: add_objective delegates unconditionally to add_attack_objective; the
  --objective / SG_OBJECTIVE_MODE / set_objective_mode / objective_mode switch DELETED.
- objective_attack.py: exposed the public attack_melodic_terms builder (per-voice half), now
  reused by add_attack_objective AND solve_layered. It is THE objective.
- solve_layered.py (3-voice CS2): melodic_terms->attack_melodic_terms, duet_terms->
  duet_attack_terms over the new pairs (0,2),(1,2). Bass-profiled CS2 (the voice the attack
  objective was built for); no dovetail (fixed rhythm -> argmax-neutral).
- objective_realised.py (episode scorer): ported the per-attack, voice-profiled weights
  (imported from objective_attack/_duet, no duplication) -- subject soprano 40/10/-25, bass CS
  25/25/0, run 40; contrary 30 / suspension 40 / imperfect 15, NO dovetail. On the realised
  surface the per-attack semantics are automatic (a voice's note list is its attacks; every
  onset in the union is an attack, so imperfect-per-onset IS per-attack; dovetail is constant
  across ranked candidates -> argmax-neutral).
- dcp_subject_search.py: removed the --objective arg + set_objective_mode call.
- DELETED objective_melodic.py, objective_duet.py, and the cell-path test objective_test.py.
- Tests: objective_attack_test.py rewritten as THE objective grid test (subject moves/never
  walls, front out-moves the DFS corner, distinct pairs); objective_realised_test.py +2
  (bass repeat un-priced vs soprano; imperfect third beats a bare fifth).
- Docs: counterpoint_solver_legal_set.md 11.10 RETIRED banner + 11.12 rewritten (attack is the
  sole objective, switch removed, all 3 consumers migrated, ear-check owed); 15/16 module+weight
  refs; nvoice_cs2_source.md 3.2 + anchors.

GATE (all green): touched-path tests 56 pass; full tests/counterpoint 102 pass (conformance
holds verbatim -- the feasible set is untouched). lawcheck clean on all changed files. M008
measured directly (objective_realised ~57 SLOC module, funcs <=19). Imports smoke clean.
CONFIRMING COMPOSE (invention C, base cell vs branch attack): error counts IDENTICAL
(1001/1002/1003 = 0 errors both; 1004 = 1 error both, pre-existing), while note counts DIFFER
(659->666, 692->703, 620->624) -- the episode ranker now seats different CERTIFIED arrangements,
so the migration is live yet never breaks legality (certify_slice unchanged). seed-1000
answer_clean failure is pre-existing (identical on base), unrelated.

EAR-CHECK OWED (operator, on a real audition): the 3-voice layered library and the
episode-exchange pieces now rank under attack WITHOUT their own A/B -- authorised at close-out,
taste verdict deferred to the operator.
