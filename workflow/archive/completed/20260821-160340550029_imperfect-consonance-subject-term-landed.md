## 2026-08-21 (16:03) — Imperfect-consonance subject term landed

Subject-side half of the thin-harmony fix. New _imperfect_terms in
counterpoint.objective_duet.duet_terms(): rewards consonant AND NOT perfect
(3rd/6th/10th, classes {3,4,8,9}) at W_IMPERFECT=15/cell, doubled on strong
beats -- subject+CS SOUND THE THIRD without a chord declaration. Objective only
(reorders the legal set, S2 c.3); conformance falsifier passes byte-for-byte, so
invertibility legality + certification untouched.

5-seed A/B (W toggled 0<->15; 0 = old objective exactly): isolated subject solve
28.4% -> 48.0% imperfect (Bach ~47%), mostly by turning clashing passing-tones
into thirds, structural perfects largely preserved. Composed whole invention
diluted by episodes (25.6 -> 36.4%), errors 22 -> 18. Bob PASSED the treatment
(real counterpoint, proper arc) but flagged one INTRODUCED unison smudge at bars
16-17 (both voices E4 x3) -- an episode/render ripple, the planner half's
territory, not the subject solve.

deep_1bar grail prizes checked as an alternative: only ~30-38% imperfect at the
subject-demo level -- invertibility selection does NOT seat the third (orthogonal
axes). Combining (deep sweep UNDER the term) is the path to third-rich prizes;
not run.

Landed @07a92640 on master (now e72842f6 via concurrent dcp-clean-output merge);
maurice ff'd. Worktree s/dcp-third-subject pruned. Measurement probes were
scratch (L016 print), not committed; reproduce by toggling W_IMPERFECT to 0.
