## 2026-09-29 (19:58) — Violin V1.1 refused by its critics; V1 stands

**Verdict: V1.1 is not built and will not land; V1 (master `d28d7e68c`, released by his ear 2026-09-24) stands
unchanged.** The operator ruled today that V1.1 is built *"only if reviewers pass"*. Three critics read revision c
(revision b restated on master `7a374ab19`, every number re-derived, G2 narrowed by `open_tonic`):

- cello-lessons NOT-BUILDABLE, 2 fatals: G2 writes 1006/1 18-21's held-third-rising-to-the-fourth line relative to
  the pedal over every stopped tonic pin (B♭ 7-11, heard; 16 of 72 census placements, 693,792 realisation-passages,
  uncounted because the census and R-7 look only for untransposed copies); RET's re-voicing cure has no Bach witness
  (returns inside one held figure are exact, 10/10; every non-exact return crosses a figure boundary), and it rises:
  6 ranks rise twice running over the tonic pedal in 4 of 6 statements (V1: 1), passed by the steps-only RISE.
- preservation NOT-BUILDABLE, 1 fatal: D 1000 loses the stepwise statement glide he heard (4 of 5 statement bars
  rewritten, 25.4% of its notes) with no Bob fault in D; Bob never read D or A.
- Chaz buildable-with-fixes: 0 fatals, 16 fixes (one writer per re-fit through a registry, one census engine, C1 and
  `close` two predicates, provenance, M008, guards, E008).

Recorded as `docs/Tier3_Design/violin_prelude.md` §12 (12.0 what V1.1 was, revisions a-c; 12.1 revision c's changes,
nine laws n/n, the six's moved bars 62/158 and 19.9%, the census; 12.2 each critic's measurements; 12.3 the rulings a
next design must start from: R3's scope, R-7's reach, the layer that cures the literal copies (walk or figure), R4's
pins, a Bob read of D and A; 12.4 the ruling and the §11.16 carry-overs). Stale lines fixed: the status line and §11.16
point to §12; the four `OURS_violin_v1` mentions note the folder is cleared and the six recompose byte-identical on
master; the violin grammar readme's `pedal_holds` "retired by" cell and the cello doc's coordination line no longer
name the deleted branch. No code, rule file, test, finding or todo changed. Worktree `serenda-wt\violin-v11` (gitignored
scratch only: designs b and c, the critiques, the evidence trees) and branch `s/violin-v11` deleted with this commit's
landing, per `git_sop.md` *Parked work is addressed or deleted*.
