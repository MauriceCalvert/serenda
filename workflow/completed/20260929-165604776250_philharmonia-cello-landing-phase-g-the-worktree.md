## 2026-09-29 (16:56) — Philharmonia cello landing, phase G: the worktree-edit guard finds the main checkout by identity

Phase G of the Philharmonia cello landing (PLAN.md; designs/diag.txt C2 with its critique's
amendments). A separate commit on s/cello-philharmonia (it has nothing to do with the cello, so it
reverts on its own). Only the branch's copy changed: the live hook runs from each checkout's own
copy, so the main checkout gets it when maurice is rebased onto master after the landing.

**Identity, not name.** `workflow/tools/guard_worktree_edit.py` decided "the main checkout" by a
path component spelled 'serenda' (and none 'serenda-wt'). It refused
`D:\downloads\serenda\...` (no checkout at all; the todo.md entry of 2026-09-28, now removed) and
let `d:\PROJECTS\Serenda\...`, `D:\projects\serenda-wt\..\serenda\...` and relative paths into the
real main checkout through. Now `main_root` finds the main checkout from the guard's OWN checkout:
`.git` a directory -> that checkout; else the gitfile's admin dir (absolute or relative gitdir)
and its `commondir` -> the common `.git`, whose parent is the main checkout -- what
`git rev-parse --git-common-dir` reports, with no git process. `in_main_checkout` normalises the
target (Git Bash `/d/` -> `D:/`, a `\\?\` / `\\.\` prefix stripped, UNC form kept, `realpath`,
`normcase`) and compares PATH COMPONENTS with the normalised root -- no string prefix, no os.sep
test, no commonpath (which raises across drives). Constants are function-local; the docstring
states the fail-open contract honestly, including its one exception (see below), and what the
guard does not see (tools outside the hook's matcher).

Decision beyond the design: the target is resolved with `os.path.realpath` (non-strict), not
compared lexically, so a path reaching the main checkout through a link or a short name is refused
too ("resolved path identity"); the design's objection (a file that may not exist) does not hold
for the non-strict form. Measured: ~80 ms per hook call, python start-up dominated.

**Behaviour, measured on real payloads with the hook's own `python`:** downloads 0 (was 2);
case variant, `..` traversal, `\\?\` form of the main checkout 2 (the first two were 0); main,
`/d/...`, nested `.claude\worktrees\n` 2 (unchanged); a serenda-wt worktree 0 (unchanged).

**Tests** (`workflow/tools/guard_worktree_edit_test.py`, NEW, 10 checks): main/linked/relative-
gitdir/nested roots on fake repos; a `.git` file that is no gitfile is refused; git rev-parse as
the independent oracle for the root; must-reject every spelling of a main-checkout path and its
`\\?\` form; must-allow a worktree, the downloads folder, `serendafoo`, another drive, and the
`\\?\` form of each; the same decision on real directories; the real guard end to end (2 with
'SHARED main checkout', 0, and fail-open on a broken payload). Falsified against the old guard:
it passes the case variant and the traversal and refuses the downloads path. lawcheck clean
(full and --new-only); M008: 37/80, largest function main 14. validate OK. git_sop.md states the
identity rule.

**Not fixed, outside this file:** the hook command in `.claude/settings.json` runs
`python "$CLAUDE_PROJECT_DIR/workflow/tools/guard_worktree_edit.py"`; if that checkout lacks the
script, `python` itself exits 2, which Claude Code reads as a block of every edit (fail CLOSED).
Closing it means changing the hook command (a persistent-config change the operator must approve);
the docstring now states it instead of claiming an unconditional fail-open.
