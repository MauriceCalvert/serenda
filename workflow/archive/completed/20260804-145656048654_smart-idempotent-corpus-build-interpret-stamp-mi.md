## 2026-08-04 (14:56) — Smart idempotent corpus build + interpret stamp + mine currency gate

build_canonical.cmd is now smart and idempotent (operator ruling): canonical_currency.build_plan
reads every pass's latest tDerivation stamp against its code version and converge redoes only
the stale suffix -- nothing / interpret / decorate+interpret / delete-and-rebuild. A journal
sidecar refuses (collision hazard); only a provably stale corpus is ever deleted; certify runs
after every convergence. interpret_all now stamps interpret/<INTERPRET_VERSION> (single row,
replaced per run); certify invariant 14 demands the stamp exist, be single and match the
certifying code (certify_snapshot, split under M008 with canonical_full_build); the analysis
engine refuses a stale stamp at phase 1 (corpus_provenance.require_current_interpret). Closes
the hole found in review: a post-merge mine would have consumed the pre-5.7 tHarmony silently.

Validated on the clone: converge planned INTERPRET (stamped NEVER vs 3.0.0), ran one pass,
second run read CURRENT -- nothing to run; certify GREEN with the stamp in the report line.
src/analysis/_readme.md rewritten (it still described decoration/interpret/certify as living
inside analysis -- retired architecture, plus the poisoned tPieceClass name); runbook 0a
updated, including repairing literal backspace/tab bytes that had mangled its command blocks.
Fixture truth recorded: a fixture corpus plans REBUILD (load@test, no select stamp), and the
currency tests construct the built state explicitly. Gate: lawcheck 0, validate 268 OK,
65 targeted tests passed, certify GREEN.
