## 2026-08-26 (22:34) — Perfection ceiling: chord_not_stated/unrooted_arrival demoted to warning; queue closed wontfix

Operator ruling 2026-08-26, "perfection is not reachable." After two days of diminishing-
returns whack-a-mole toward error-free pieces, the operator called the ceiling.

CHANGE (worktree s/perfection-ceiling off master @ec512046):
- constants_piece.py: moved chord_not_stated AND unrooted_arrival from PIECE_ERROR_KINDS to
  PIECE_WARNING_KINDS. _assign_severities partition stays valid; they now return "warning".
- Generation is UNAFFECTED: both kinds were already in TWO_VOICE_NON_ERROR_KINDS, so
  TWO_VOICE_HARD_ERROR_KINDS / PAIR_GATE_HARD_KINDS are byte-identical. Only the piece-level
  E010 audition tier changed. Compose output is byte-for-byte the same; what changed is which
  pieces PASS the gate.
- Docs (same commit): laws.md E010, piece_checker.md severity table + "both rules are error"
  statement; superseding banners on the two live design docs root_pin.md (Stage 5 "flip to
  throw" abandoned) and episode_root_statement.md (RETIRED, build not carried out). Historical
  measurement logs (planner_authority, vm_*, harmonic_grammar_campaign) left untouched.
- Tests: removed 3 stale strict-xfail markers (gait x2, periodic x1) that tracked
  unrooted_arrival firing as an error (findings 0315/0310) -- they XPASS now it's a warning.
  Fixed 2 example fixtures (audition_gate_test used chord_not_stated as an "error" example ->
  parallel_perfect; render_test severity error -> warning).

FINDINGS: all 8 open closed wontfix (0207, 0282, 0284, 0297, 0308, 0330, 0332, 0334) with a
## Resolution note. validate.py: OK 327 findings valid.

VERIFICATION (gate): 126 affected tests pass. Demo: invention/C/1 now composes 0 errors,
7 warnings (was gated on chord_not_stated) -> reaches audition; exit code 0.

PRE-EXISTING RED, NOT TOUCHED: canon_invariant[42]/[13] fail on the base (ec512046) with
voice_unison (a distinct L004 kind, untouched). Not a regression; not in scope of this ruling.
