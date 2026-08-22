## 2026-08-22 (12:51) — E010 landed -- a piece with errors is not fit for audition

Operator ruling, landed master+maurice @fec20fd5.

E010 (Process & Verification, laws.md): the checker's ERROR faults (D012 tier;
warnings exempt) gate the audition. A surface the piece checker reports any error
on is not put in front of the ear and does not enter the Bob->Chaz checkpoint;
error_count goes to zero FIRST, then the piece auditions. D015/L030 unchanged --
the generator still logs a residual fault and renders the full surface for
DIAGNOSIS (a compose to --out); rendering it is not auditioning it.

Enforcement wired at the audition-deliverable chokepoint: new
checker/audition_gate.py assert_audition_clean throws (L021 idiom) on any
error-severity fault, called by publisher.publish.publish_piece BEFORE the
FLAC/PDF render -- an error-carrying piece is refused, never rendered and shipped.
Ships 4 tests (E004) incl. the E007 reject fixture. lawcheck + validate green.

Doc-drift closed same commit: CLAUDE.md pipeline gates on the checker before Bob;
runbook S4/S5 state the publish refusal and checker-first gate; finding #0314's
"fit to audition" verdict on its 15-error surface is VOID by E010.

Note: perf_render_audition.py (the P2 render-EVALUATION harness) left ungated on
purpose -- publish is the deliverable the operator actually auditions. Wire the
gate there too if wanted (follow-up).
