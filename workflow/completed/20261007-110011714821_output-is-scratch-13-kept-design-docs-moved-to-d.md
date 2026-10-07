## 2026-10-07 (11:00) — output/ is scratch: 13 kept design docs moved to docs/Tier3_Design, tracked_output guard

His ruling 2026-10-07: output/ is a gitignored temp, not the place for material that should be kept.

Thirteen kept documents had been force-added under the ignored /output/ (the fortspinnung design + revA/revB, the plan-fidelity spec and its checks JSON, the Bach/our episode measurement reports, design_cs_character, design_stamp_support, design_n4_admission, the one-hand step-7 record). They moved by git mv to docs/Tier3_Design/<topic>/ (fortspinnung, countersubject, cadences, rows, one_hand), and every reference was repointed: ~110 sites across src/, tests/, tools/, data/mined, docs and workflow/todo.md, plus memory and serenda-wt/_prompts outside the tree. Immutable logs (workflow/completed, archives) keep the old paths as history. Generated files under output/fortspinnung (bach_episodes.json, screens, bob sheets) stay there as scratch.

Guard so it cannot recur: workflow/tools/tracked_output.py, wired into validate.py (which the pre-commit hook runs), refuses any path in the index under the root output/ (src/output/ is source and is not touched); falsifiable fixtures in tracked_output_test.py. CLAUDE.md (Documentation), workflow/README.md (Invariants) and .gitignore state the rule.
