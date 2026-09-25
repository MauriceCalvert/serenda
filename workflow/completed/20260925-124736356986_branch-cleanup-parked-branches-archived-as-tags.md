## 2026-09-25 (12:47) — Branch cleanup: parked branches archived as tags, worktrees removed

Operator 2026-09-25, on the branch survey: "this is a mess, clean it all up".

BEFORE: 28 local branches, 17 worktrees. AFTER: 8 branches (master, maurice, and six with a live owner or ruling: s/beat-parallels, s/nvoice-s1, s/cello-c2, s/seq-unit, s/violin-v11, s/cello-bow), 6 worktrees.

ARCHIVED as annotated tags (each verified to point at the old tip; restore with git branch <name> <tag>): archive/c1017-room, archive/panel-cross, archive/thematic-links, archive/w1-panel-head, archive/link-texture, archive/f0417-close, archive/f0435-residue, archive/f0507-metre, archive/w6-fragment, archive/f0496-axis3 (still held for W6), archive/w7-stretto; archive/rescue-0520-entryseat, archive/rescue-0520-entryseat-earlier, archive/rescue-f0508-figure, archive/rescue-f0508-figure-earlier, archive/rescue-w7-alignment-gate-stash. Their worktrees removed; gitignored evidence copied first to serenda-wt/_archive/ (the output/ of f0417-close, f0435-residue, f0507-metre; link-texture's two untracked probe_link_* tools, which the pre-commit lawcheck refused to commit (L028), so they were not committed with --no-verify).

APP WORKTREES: the sessions "Resume N-voice prelude S1.3", "Resume violin prelude V1.1" and "Resume fingerprints W1 thematic links" archived (reversible); their worktrees claude/beautiful-heisenberg-e11500, cranky-bell-07e311, exciting-tereshkova-787001 (fully merged, clean) removed and branches deleted. s/organ-reverb had already been landed and pruned by its own session.

DOCS: git_sop.md gains "Parked branches are archived as tags" (the convention and the restore line); the 28 live-doc references to the deleted branch names now name the tags (algorithmic_fingerprints.md, prelude_voices.md, fingerprints_w5_register.md, fingerprints_w6_episodes.md, continue_code_drain.md). Archived findings and completed-log entries keep the branch names as history; their shas resolve through the tags.
