---
id: 369
slug: lawcheck-hook-treats-every-module-as-new
severity: medium
disposition: implemented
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

## Resolution

2026-09-15, branch `s/f0369-lawcheck-gitdir`. Commit pending operator approval.

**Root, measured.** git exports its repository-local variables to hooks (githooks(5)). A capturing
pre-commit hook on git 2.42 shows a commit in a LINKED WORKTREE exports an absolute `GIT_DIR` (the
worktree's `.git/worktrees/<name>`), an absolute `GIT_INDEX_FILE` and an empty `GIT_PREFIX`; a
commit in the main checkout exports `GIT_INDEX_FILE` and `GIT_PREFIX` but NO `GIT_DIR`. The defect
is therefore worktree-only, which is where every session commits. With `GIT_DIR` inherited,
`git -C <file dir>` took the file's directory as the work-tree top and the absolute pathspec below
it matched nothing.

**Fix.** New `workflow/tools/lawcheck/gitrun.py`, the one seam every lawcheck git subprocess goes
through. It runs git with every name `git rev-parse --local-env-vars` lists removed from the
environment, which is githooks(5)'s own prescription (`unset $(git rev-parse --local-env-vars)`).
The set is ASKED of the installed git, not restated: fifteen names on 2.42, `GIT_DIR`,
`GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_PREFIX`, `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY`,
`GIT_ALTERNATE_OBJECT_DIRECTORIES`, `GIT_CONFIG`, `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_COUNT`,
`GIT_IMPLICIT_WORK_TREE`, `GIT_GRAFT_FILE`, `GIT_NO_REPLACE_OBJECTS`, `GIT_REPLACE_REF_BASE`,
`GIT_SHALLOW_FILE`. The query needs no repository (it answers outside one and under a bogus
`GIT_DIR`), and a list lacking `GIT_DIR` is refused by assert. `gitdate` (three calls) and
`baseline` (two) route through it; no other lawcheck module runs git. `baseline` was never misled
(the hook runs at the work-tree top, where its `-C <root>` coincides with the exported work tree),
but it shared the exposure, so it uses the same seam. Every routed call reads committed objects
only, so a commit's `GIT_INDEX_FILE` is never needed. Outside a hook the environment carries no
repository-local variable and behaviour is unchanged.

**Repro, before and after** (the commands above, with four no-op statements temporarily added to
`driver.compose` and removed afterwards). Before: the direct run exits 0; under `GIT_DIR` it exits
1 with `[M008] function 'compose' has 37 statements (M008 cap 30)`. The report's module line no
longer appears because `e1651f4a` (#0376) shrank `driver.py` to 66 module statements after this
finding was filed (+4 = 70, under the cap). After: both runs exit 0.

**Tests** (`lawcheck_test.py`; real git, a linked worktree, the measured hook environment, the
module one directory below the root):

- `check_worktree_hook_env_misleads_an_inherited_git_query`: MUST-REJECT. The pre-fix add-date
  query in the inherited environment finds nothing; the same arguments through `gitrun` find the
  date. It pins that the fixtures below reproduce the defect rather than pass vacuously.
- `check_is_new_false_for_committed_module_under_worktree_hook_env`: a pre-cutoff committed module
  is not new (pre-fix: `add_date` None, `is_new` True).
- `check_is_new_true_for_module_absent_from_head_under_worktree_hook_env`: absent from HEAD is still
  new (#0279), so the fix is not fail-open.
- `check_new_only_grandfathers_a_committed_module_under_worktree_hook_env`: the repro in miniature
  through `lint_paths(new_only=True, root=".")`, 82 -> 84 in a grandfathered module.
- `check_new_only_still_reports_a_post_cutoff_module_under_worktree_hook_env`: its reject partner.
- `check_discovery_env_clears_git_local_variables_only`: `GIT_COMMON_DIR` and `GIT_OBJECT_DIRECTORY`
  are cleared too; the non-local `GIT_EDITOR` survives, so a blanket `GIT_*` strip would fail.
- `check_gitrun_refuses_a_local_env_list_without_git_dir`: MUST-REJECT for the guard.

`lawcheck_test.py`: 138 passed, 1 failed. The failure is `check_m006_holds_across_the_project`
(`src/annotation/model.py`, added 2026-07-08, against `tools/weave_prototype/model.py`, added
2026-08-30), which is pre-existing on master and independent of this change. `lawcheck_run.py
--new-only` on the four changed `.py` files exits 0. Measured M008: `gitrun.py` 15 statements
(largest function 4), `gitdate.py` 28 (9), `baseline.py` 45 (19).

**Docs** restated in the same change: CLAUDE.md § Testing (the lawcheck note), the lawcheck
`README.md` (the known-gaps bullet, the new hook-independence paragraph, the shared-helpers list),
and the `gitdate.py` and `baseline.py` docstrings.
