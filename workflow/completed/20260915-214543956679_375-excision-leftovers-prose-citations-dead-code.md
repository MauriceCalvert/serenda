## 2026-09-15 (21:45) — #375 excision leftovers: prose, citations, dead code cleared

Cleared the no-decision parts of #0375 in worktree s/f0375-excision-leftovers (uncommitted).

- Prose: every listed docstring/comment/trace/data header/readme now describes the live system
  (FigurationSpec planners, VM-only device_schedule route, emit.py callers, exordium writer facade,
  dormant surface family, genres readme defaults and preset count, composition_model readme rows,
  compose.py help examples, imitative L1 Subject trace text).
- Citations: all 17 prelude_probe.md / periodic_probe.md lines annotated "design doc retired at
  6d27e2b8"; piece_checker_chromatic also repointed to laws.md L010.
- Dead code: FIGURATION_CHROMATIC_PATTERN (+re-export), validate_variation_invariants (+re-export),
  SolverResult.grid (+builder param; its one reader never saw a non-None value).
- policy.yaml: figuration slots_by_model row removed. Finding: slots_by_model has no production
  reader (only load-time validation; slots_for_model is test-only), so Forms without a row get no
  error and no default -- operator question recorded in the finding.
- Verify: invention C/1000 before/after -- .note/.mid/.human.mid byte-identical, .trace differs only
  in the L1 Subject line (predicted). 204 targeted tests green; lawcheck clean.
- Left open: legality occasions without presets, VALID_IDIOMS, inert knobs, suites.yaml, slots_by_model.
