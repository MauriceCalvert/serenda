## 2026-08-28 (14:55) — #0342 primary: ladder rung trace survives tree mode

R0.2 (nvoice_readiness.md) drain, #0342 PRIMARY. The live ladder path (device_schedule
prelude) traces as a tree; tree mode discards _lines at serialise, so apply_ladder's per-rung
trace_decision lines vanished from the only trace that carried them -- no surviving record of
whether/which rung fired, defeating the S4.4b rate-review.

Fix: apply_ladder traces each rung via trace_register (the persistent _register_lines buffer
the register footer emits in BOTH modes), not trace_decision. Chose route-through-trace_register
over a firing-field on R1 (keeps per-rung detail, no apply_ladder signature change). Ordering:
emitted at rung time -> R4 lines precede R1/R2, a chronological refinement log. Label: R1's
misleading "ladder/refusals {n}" -> "final refusals {n}" (it counts final gated violations; the
R4 lines now carry firings). register_trace.py docstring drift fixed (trace_decision->trace_register).
Only the LADDER's call changed -- the ~40 other trace_decision callers are unrelated (not #0342's
scope). _CapturingTracer in register_ladder_test updated to capture trace_register.

Fixture (E007): check_a_fired_ladder_trace_survives_a_tree_mode_serialise -- fires the ladder
through a real PipelineTracer in tree mode, asserts the R4 line is in get_output() and a plain
_lines decision is NOT. Verified RED on pre-fix trace_decision, GREEN after. Render byte-inert
(trace file only). #0342 stays OPEN for the riders. Tests 11+9 green; validate 335; lawcheck green.
