## 2026-09-15 (21:33) — #369 lawcheck git calls ignore a hook's exported repository env

Finding #0369 implemented on s/f0369-lawcheck-gitdir (uncommitted; commit pending operator approval).

Root, measured with a capturing pre-commit hook (git 2.42): a LINKED-WORKTREE commit exports an absolute GIT_DIR + GIT_INDEX_FILE + empty GIT_PREFIX; a main-checkout commit exports no GIT_DIR. With GIT_DIR inherited, gitdate's `git -C <file dir>` took that dir as the work-tree top, the pathspec below matched nothing, and every committed module read as NEW inside a worktree's hook -> M008/M006 enforced on grandfathered modules.

Fix: new workflow/tools/lawcheck/gitrun.py, the single seam for every lawcheck git call. It strips every name `git rev-parse --local-env-vars` lists (githooks(5)'s own recipe; 15 names on 2.42, GIT_COMMON_DIR/GIT_OBJECT_DIRECTORY included), asked of the installed git rather than restated; asserts the list names GIT_DIR. gitdate (3 calls) and baseline (2 calls) route through it. No behaviour change outside a hook.

Repro (4 temporary no-op statements in driver.compose, removed): before, direct exit 0 vs GIT_DIR exit 1 `[M008] function 'compose' has 37 statements`; after, both exit 0. (No module line today: e1651f4a shrank driver.py to 66 statements.)

Tests: 7 new real-git fixtures in lawcheck_test.py (linked worktree + measured hook env), incl. a must-reject proving the inherited query misses and a must-reject for gitrun's guard. lawcheck_test.py 138 pass / 1 fail: check_m006_holds_across_the_project (src/annotation/model.py vs tools/weave_prototype/model.py), pre-existing on master and unrelated. lawcheck --new-only on changed files exit 0; M008 measured (gitrun 15, gitdate 28, baseline 45). validate.py OK.

Docs: CLAUDE.md Testing note, lawcheck README, gitdate/baseline docstrings restated. No music impact.
