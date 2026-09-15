## 2026-09-15 (23:18) — #0377 episode refusals self-describing; six-seed measurement names the re-strike on a sixteenth (surprise, stopped)

Worktree s/f0377-duetto-free-tail (base 5bf772b7). Uncommitted; commit pending operator approval.

Task 1 (diagnostics, no notes change). The episode DP solves take infeasible_out and report the emptied
column (onset, candidates, what surviving states sounded, per-veto census) -- episode/solver_infeasibility.py;
the pair solve's dead debug_label print is gone. Every path records its decline (episode/render_refusal.py):
the compound carrier and plain arpeggio return a CarrierDecline (candidates + refusing gates, via
rank_seated_refusing and _refusing_gate), the exchange records it declined, each transform pair a leader-solo
or joint decline with knots and per-window deaths; the rep rejection and the free-tail assert print them under
"Why each path declined, in the order tried:". A refused compose now writes its .trace, closed by a
"Refused: <type>" block (driver_refusal.writes_trace_on_refusal on driver.compose; one L001-justified try that
re-raises; no trace when the compose raised before starting its own tracer). Part 1's .brief-at-the-draw kept.
Confirmation (predicted): duetto C/1000 .note/.mid byte-identical to the pre-Task-1 branch compose and to the
main checkout at 1d5d4fbf (.brief differs only by bass_idiom/invertible). Targeted tests 171 passed;
lawcheck --new-only clean; M008 counted (render_certified_arpeggio 80, render_repetition_solve 78).

Task 2 (measurement). Draws re-derived from the manifest (major grail pool 32, all answer-clean). Seeds 1002
(control) 1009 1015 1016 1018 1025 1031: refused 1002 b7 rep0, 1009 b20 rep2, 1016 b44 rep3, 1018 b32 rep3,
1031 b8 rep3; 1015 and 1025 compose. Neither prediction held (re-strike: all refuse at gap 1; octave leap:
only 1015) -> surprise, stopped. Established: every refusal empties the STRICT LEADER SOLO solve at the second
of two adjacent equal-pitch knots on the repeat veto, for both transform pairs, in a kadenz compound episode
(gaps 1/5/9/13), on a rep where both certified carriers also declined (varied gates). Fitted hypothesis, not
confirmed: the re-strike sits on a sixteenth, which no diminish transform subdivides (min_input_duration 1/8),
so the knots stay adjacent; the composing rows re-strike on eighths. Grail pool: the five sixteenth re-strikes
are exactly the five refusing seeds. Proposed: trace which path realised each rep and recompose 1015/1025 to
confirm, then (a) skeleton viability refuses such a zone (126/500 rows compound, 38 exchange; 5/32 grail),
or (b) fold the re-struck sixteenth at extraction. No generation fix implemented. #0377 stays open.
