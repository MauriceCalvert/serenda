# Git SOP — worktrees, integration, prune

The **rules** are in `CLAUDE.md` § GIT and are binding on their own. This file holds the
*reasons* and the step-by-step recipes, so CLAUDE.md can stay short. Read it when you are
about to create a worktree, integrate, or prune — not at startup.

## Why `master` is never checked out

`master` is the single shared integration line so several sessions can work in parallel
without colliding. Advancing it is a **ref move, not a working-tree operation**, which is
what keeps merges race-free. Never commit on it, never check it out.

## Why the worktree is EXTERNAL

Under `D:\projects\Barok\barok\source\serenda-wt\` — a *sibling* of the repo, never nested
inside `serenda\`. A worktree nested in the repo can silently fall through to the main
checkout (`maurice`) if its `.git` gitfile breaks or a tool resolves a path against the repo
root; an external worktree errors out instead of corrupting mainline.

Branch names are flat (`s/<topic>`). Never create two branches named `X` and `X/y` — a git
directory/file ref collision deletes one.

## Why the worktree is created FIRST

Operator ruling 2026-06-30, superseding "don't create the worktree until you have something
to file". Deferring creation to the write moment leaves the entire read/design phase running
in the SHARED main checkout — the default cwd — the precise window in which a session edits
mainline by mistake. The worktree is the session's workspace boundary, not an output
destination. A pure read-only investigation that truly cannot write is the only exception.

`workflow/tools/guard_worktree_edit.py` (PreToolUse, wired in `.claude/settings.json`)
refuses any Edit/Write targeting the main checkout, so the rule holds mechanically rather
than by memory.

## Why each checkout has its own `.venv`

`wt.cmd <topic>` (→ `workflow/tools/wt.py`) builds the worktree to spec — branch `s/<topic>`
off `master`, checked out at `serenda-wt\<topic>` — and refuses a topic/branch/path collision
before touching git. It also gives the worktree its **own `.venv`** and editable-installs the
project into it, which is what makes `import analysis.run` resolve.

That install is per-checkout **by necessity**: it binds one interpreter to one source tree, so
a global one would make every worktree silently import the MAIN checkout's engine (see
`pyproject.toml`). Run everything with the checkout's own `.venv\Scripts\python.exe`, never a
bare `python`. The main checkout needs the same thing once: `setup.cmd`.

## Integration

Fast-forward (or merge) your branch into `master` **only**. Because `master` is not checked
out, the ff is a cheap ref update: on a race (another session advanced `master` first),
re-read its tip and retry — never hold the merge window open. Run any slow check (e.g. the
full `runtests.cmd`) on your branch FIRST, then do the atomic ff.

## `maurice` follows `master`

Operator ruling 2026-06-27, superseding "a session never syncs `maurice`". After the
integration ff advances `master`, bring `maurice` up to it in the same close-out so the
operator's branch tracks the integration line: from the **main checkout**, with a clean
`maurice` tree, `git merge --ff-only master`.

Committing on `maurice` to keep it current is sanctioned; never rewrite its history or force
it. If `maurice`'s tree is dirty, or it carries its own commits not in `master` so the
`--ff-only` refuses, do **not** force — leave it untouched and report, and the operator
reconciles.

The one sanctioned force is content-checked: when `--ff-only` refuses but
`git diff master maurice --name-status` (excluding files `master` itself just added) shows
**nothing unique** to `maurice`, its divergence is stale and `git reset --hard master` brings it
forward safely. Any file genuinely unique to `maurice` → do not force, report and let the
operator reconcile.

## Before/after baseline in a worktree

Two hazards make a naive A/B invalid, both from the editable install (§ own `.venv`):

- **`git stash` is shared repo-wide** across every worktree — worktree isolation does NOT isolate
  the stash stack. Never run stash/pop in a worktree for an A/B: an empty or untracked-only push
  creates no stash, so a bare `git stash pop` pops *someone else's* work. Use a patch instead:
  `git diff > p.patch; git checkout -- <paths>; <measure baseline>; git apply p.patch`.
- **The venv `.pth` pins imports to the worktree `src`**, so a plain copied-tree baseline silently
  runs the NEW code. Export HEAD with `git archive HEAD | tar -x -C <dir>` and select it with
  `PYTHONPATH=<dir>/src` (which precedes the `.pth`); probe `module.__file__` to confirm which
  tree actually loaded. Keep cwd in the worktree and produce baseline and fixed in the **same
  checkout** — `master` can advance under a worktree mid-session, so a cross-checkout A/B is not
  apples-to-apples.

## Prune recipe

Only after the ff has landed and `git log -1 master` shows your commit. Run from the **main
checkout**, never from inside the worktree you are removing:

1. Unlink any fluidsynth junction first — link-only, never recurse into the junction.
2. Delete the worktree's `.venv`. Being gitignored it does not block the removal, but
   `git worktree remove` deletes the tree recursively and a Windows file lock on `python.exe`
   makes that fail halfway; clearing it first turns a partial failure into a clean removal.
3. `git worktree remove serenda-wt\<topic>`
4. Confirm the branch is in `master` with `git merge-base --is-ancestor s/<topic> master`,
   then `git branch -D s/<topic>`. Use `-D`, **not** `-d`: `-d` checks the branch against the
   checked-out `maurice`, which may not yet contain your work, so it can false-negative with
   "not fully merged". The ancestry-vs-`master` check is the real safety gate regardless of
   close-out order.
5. `git worktree prune` to clear the admin record.

**Never prune before the ff lands on `master`** — that ff is the only confirmation the work is
safe. If `remove` leaves an empty folder behind (a file lock or a stale junction), leave the
folder; `prune` still clears the admin record and the operator removes the husk.

**Never chain commit + ff + prune in one command.** A rejected pre-commit hook leaves the work
UNCOMMITTED while the later `push`/`merge` no-ops against the unchanged tip, and a trailing
`git worktree remove --force` then destroys the tree with the work still in it. Run the commit
alone, confirm `git log -1` actually advanced, *then* ff and prune. Do not `--force` a worktree
that may hold uncommitted work — plain `git worktree remove` refusing a dirty tree is the guard
you want, not an obstacle to override.
