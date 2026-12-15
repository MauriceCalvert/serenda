## 2026-12-15 (21:18) — Retire the maurice branch rules, ship and the post-commit promoter

The operator's personal branch `maurice` is deleted; the main checkout now sits on `master`. His word 2026-12-15: remove the rules that named it.

- CLAUDE.md Git: "never check out master" and the whole maurice auto-publish / ship / sync paragraph go. A session still never commits on master. Integration is `git merge --ff-only s/<topic>` from the main checkout; if the operator's uncommitted edits block it, stop and report.
- workflow/git_sop.md: the auto-publish section, the `ship` subsection and "a session bringing maurice up to master" are cut. Integration is rewritten for a checked-out master (ancestry check, then ff), and so is prune step 3. One sentence records what was retired and when.
- Deleted the machinery that acted only on maurice: ship.cmd, git_ship.py, git_publish.py (the promoter), their tests, the post-commit hook source, install_git_hooks.py (it installed only that hook), and the hook's .gitattributes pin. The installed .git/hooks/post-commit copy is removed after the ff.
- fingerprints_s0_measure.md: dropped "and maurice rebased" from its run instructions.

Historical mentions (landing records, archived findings, logs) are left as they were.
