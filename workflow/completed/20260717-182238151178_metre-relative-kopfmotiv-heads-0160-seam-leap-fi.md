## 2026-07-17 (18:22) — Metre-relative kopfmotiv heads + #0160 seam-leap fix; imitative 6/8 gigue ships (7/8 clean)

Closes finding #0136 blocker 1 and ships the imitative 6/8 gigue. Branch s/metre-relative-heads.

DESIGN. Spec docs/Tier4_Specs/gigue_0136_closure.md, produced through analysis-first
workflows (6-reader understanding pass, blocker-2 root-cause pass) and hardened by TWO
adversarial-evaluation rounds that refuted the first draft repeatedly (siciliano also
moved; the gesture path is live at bias 0.5 not dormant; the seam contract + a global
pipeline-throw were wrong; find_pair_parallels is a correction not a pure tightening;
the surface list missed repetition-lines/knots-decouple). All folded in.

CHANGE 1 -- metre-relative heads (blocker 1). A head rhythm is a metre-agnostic
PROPORTION; enumerate_km_rhythm_patterns is now STARVATION-GATED: where the authored
catalogue fits a metre it returns exactly today's set (byte-identical -- every 4/4 genre
AND the 6/8 siciliano unchanged), and only where the whole set is empty (running in 6/8)
does it down-scale each ratio onto the 1/16 grid (largest fitting), so `running` yields
six 6/8 heads (total 3/8) where it formerly hard-asserted. Off-grid -> drop; all-empty
-> loud throw (L021, never round/borrow). Shared km_zone_admits predicate now the single
authority for the km-template AND gesture paths (A007; byte-exact so the bias-0.5 gesture
rng stream is unperturbed). Ratio machinery split to theory/rhythm_km_ratio.py (M008).
10 falsifiable tests (tests/km_metre_relative_test.py) + 51 existing gesture/kopfmotiv/
generate tests green.

CHANGE 3 -- data/genres/gigue.yaml rewritten periodic/broken_chord -> imitative/dialogue,
subject_length_bars 2 (mandatory for the 6/8 km cap), answer_interval 8 (the fifth answer
was tried and is worse -- literal_repeat/range).

#0160 -- voice-0 register seam-leap (the EMPIRICALLY dominant fault, 3/8 gigue seeds, not
the parallel the finding predicted). Root: reseat_rep_seams left the FIRST rep's OPENING
seam un-reseated (prev_last=None), so the between-section boundary leap was never closed.
Fix: seed prev_last from ctx.prev_seam (the #0008 seam authority). Breach-only ->
clean renders byte-identical. Reopened #0160 (was wontfix) with Resolution. ricercar Dm
1000 repro 1 error -> 0 (new falsifiable check in tests/imitative_seam_leap_test.py);
gigue physical_leap 2/8 -> 0.

RESULT. Gigue 7/8 clean (G major, seeds 42-49). Only seed 47 remains: an episode
sustain-straddle parallel_perfect -- NOT the organum fallback, and in a surface
(solver_path / seam) the planned solver_pair migration may not fix. Split to finding
#0167 (Change 2), a scoped ear-gated follow-up that re-auditions the imitative corpus.
Operator ruling: ship 7/8 + land verified work.

VERIFICATION. lawcheck clean on all changed files; 45 seam/episode/km tests + 51
sg tests green; #0160 + gigue verified by targeted composes. Not committed (awaiting
operator go-ahead).
