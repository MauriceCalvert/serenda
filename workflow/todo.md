# TODO

Loose work items without a single repro. Concrete defects go to
`workflow/findings/` (run `todo.cmd` at the repo root for the queue).

## Operator decisions needed

- **Generator D013 gate vs driver-side pair selection.** The frozen
  generator's pair-quality gate samples subject-vs-CS parallels
  strong-beat-to-strong-beat (objective.py PR-011/012) — the
  attack-only sampling D013 outlaws — so pairs with weak-position
  parallel octaves pass it. v1 works around this OUTSIDE the freeze:
  driver.py generates pairs along a deterministic seed sequence and
  keeps the first that passes a full common-offset D013/R015 walk in
  every journey mode, plus a line-span cap (13 diatonic steps). Default
  chosen: keep the generator byte-identical, select at the driver.
  The alternative — adding the D013 walk INSIDE the generator's pair
  gate — is the cleaner permanent home but changes which subjects
  existing seeds produce, which ruling 3's byte-identity freeze
  forbids without your sign-off. Decide after the listening session.
- **Acceptance criterion 2 is not yet met for seed 42**: 12 hard
  faults remain (finding #0008's taxonomy: episode solver internals,
  exordium CS placement, section-seam parallels). Item-5 structural
  work cut 95 -> 12; the rest needs surgery in as-built machinery.
  Options: accept the batch for listening with the fault dashboard
  visible (default chosen — the listening drives what gets fixed
  first), or hold the gate until #0008 closes.

Add Andante's full 28K diminution table to episode_solver.

Audit Andante's 30+ Viterbi cost terms (docs/Tier4_Specs/viterbi_specs.md)
against episode_solver's implemented set; port the terms that matter.
Follows from the 2026-06-10 episode-canon ruling (option A).
