## 2026-07-21 (16:38) — Relax final-cadence law: LastCadenceIsPAC -> LastCadenceIsAudible

Operator ruling 2026-07-21: "a piece can end with any distinctly audible cadence, and
decorations around the cadence are permitted (as Bach does)". This relaxes the former
FormalPlan invariant that FORCED every piece to close on a PAC.

Changes (branch s/seed-audition):
- plan_invariants.validate_cadence_invariants: the last cadence must be a genuine
  cadence TYPE (any of CADENCE_TYPES = PAC/IAC/DC/HC/PHRYGIAN), not specifically PAC.
  Still rejects: no cadence, an unknown-type final, and any per-type span violation.
- cadence_planner.plan_cadences final assert: keeps "final cadence at total_bars" but
  drops "== PAC" (any genuine type).
- validation/formal_plan.als: LastCadenceIsPAC assert + check renamed to
  LastCadenceIsAudible (in CadenceKind); added the missing PHRYGIAN to the CadenceKind
  sig (pre-existing drift -- code had 5 types, the mirror had 4).
- docs: laws.md D017 gains a "Final-cadence TYPE" clause (any audible cadence,
  decorations permitted, names the relaxed invariant); ontology.md constraint relaxed
  from "final cadence must be authentic to I/i".
- tests: figuration_test flipped -- a final HC now PASSES; new reject fixture for an
  unknown-type final (falsifiable floor kept). 31 pass.

Decorations are NOT banned (operator clarified they are Bachian) -- the strength-5
final-only decoration menu (D017: cadential-trill, hemiola) stays. Behaviour of every
existing genre is UNCHANGED: they still build PAC finals, which remain permitted; the
relaxation only ADDS the option of a non-PAC close (used next by the derivation prelude's
material-derived ending). prelude regression byte-identical (291 notes); fugue/chaconne/
wtc regression running. lawcheck clean. No commit.
