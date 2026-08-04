## 2026-08-04 (15:16) — Smart idempotent build + interpret stamp + identity/currency split

Close-out increment on s/chordid, after the chord-identifier build (previous entry). Ruled
in review: (1) tools\corpus\build_canonical.cmd is SMART and IDEMPOTENT -- canonical_currency
compares every pass's latest tDerivation stamp against its code version and converge() redoes
only the stale suffix; the only auto-delete is a provably stale Tier-1; journal sidecars
refuse (collision hazard); certify runs after every convergence. (2) interpret_all stamps
interpret/<version> (single row, replaced per run); certify demands the stamp match the
certifying code; the analysis engine refuses a stale stamp at phase 1. (3) The stamp was
EXCLUDED from corpus IDENTITY (stamp_of) after review caught that exact-equality membership
would have invalidated every id-carrying artefact per re-interpret -- identity = Tier-1
generations, currency = the phase-1 gate, and run.json records the interpret stamp beside
the identity. (4) src/analysis/_readme.md rewritten -- it described decoration/interpret/
certify as living inside the analysis package, retired architecture. (5) Stale
data/mined/preludes deleted (operator ruling; the composer reads the promoted
data/grammars/device_schedule/preludes.yaml, unaffected); the re-mine recreates it against
the current corpus with actuators<=4. (6) Operator todos recorded in workflow/todo.md:
register trajectory role->voice (own session); render SOP expanded brief + PDF in full
bundles. Gate: lawcheck 0, currency battery 12/12, full targeted battery green, certify
GREEN on the re-interpreted clone.
