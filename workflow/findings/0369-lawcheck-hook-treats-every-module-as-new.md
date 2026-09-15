---
id: 369
slug: lawcheck-hook-treats-every-module-as-new
severity: medium
disposition: open
scope: workflow/tools/lawcheck
rules: [M006, M008, E007]
blocked_by: []
---

## Problem

Inside the pre-commit hook, `gitdate.is_new` classifies EVERY committed module as new, so the
not-retroactive laws (M008 size, M006 duplicate basename) are enforced on modules they
grandfather. A direct `lawcheck_run.py` run on the same file says the opposite. Two runs of one
checker on one file disagree depending only on the environment.

Mechanism: git exports `GIT_DIR` to hooks. `gitdate.add_date` runs
`git -C <file dir> log --follow --diff-filter=A -- <absolute path>`, and `_absent_from_head`
runs `git -C <file dir> ls-tree HEAD -- <absolute path>`. With `GIT_DIR` set and no
`GIT_WORK_TREE`, git takes the `-C` directory as the top of the work tree, so neither
pathspec resolves. `add_date` returns None, `_absent_from_head` returns True, and `is_new` returns
True: the #0279 "brand-new module absent from HEAD" branch fires for a file that has been in
HEAD for months.

The `--new-only` baseline hides it most of the time. The parent is misclassified the same way, so
an already-over-cap module's violation is subtracted by magnitude, and a commit only trips when it
grows such a module or pushes one past a cap.

## Repro

From a worktree, on a module added before 2026-06-29 (`src/driver.py`, added 2026-06-10), with a
change that adds statements to it:

```
.venv\Scripts\python.exe workflow\tools\lawcheck\lawcheck_run.py --new-only src\driver.py
```
exits 0. The same with `GIT_DIR` set as git sets it for a hook (Git Bash):
```
GIT_DIR="$(git rev-parse --absolute-git-dir)" .venv/Scripts/python.exe workflow/tools/lawcheck/lawcheck_run.py --new-only src/driver.py
```
reports `[M008] function 'compose' has 37 statements` and `module has 84 statements`,
verbatim what the real pre-commit hook printed when it refused the commit (2026-09-15). Directly:
`gitdate.add_date` gives `2026-06-10` normally and `None` under `GIT_DIR`, and `is_new` flips
from False to True.

## Coverage

`lawcheck_test.py` exercises `is_new` through the `SERENDA_LAWCHECK_NEW` seam and real git, never
with a hook's `GIT_DIR` in the environment, so no fixture reaches this branch.

## Impact

- The hook enforces caps the law's text says do not apply (M008: "existing modules are exempt
  until rewritten"). Any change that grows a grandfathered over-cap module (`driver.compose` is
  already at 33) is refused at commit time, although the direct pre-check told the author it
  was fine.
- CLAUDE.md's Testing note says the direct run can fail OPEN. This is the converse: the hook
  fails CLOSED. The two gates cannot both be trusted, and today neither implements the law
  exactly.

## Fix sketch

Run gitdate's git subprocesses with `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and
`GIT_PREFIX` removed from the environment, so `-C <file dir>` discovers the repository (a
worktree's own `.git` file included) the same way in a hook as outside one. Add a fixture that
sets `GIT_DIR` and asserts a pre-cutoff committed module is NOT new, and one asserting that a
module absent from HEAD still IS new under `GIT_DIR`. Once fixed, re-state CLAUDE.md's Testing
note to match.
