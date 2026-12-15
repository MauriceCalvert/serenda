# Git SOP — worktrees, integration, prune

The **rules** are in `CLAUDE.md` § GIT and are binding on their own. This file holds the
*reasons* and the step-by-step recipes, so CLAUDE.md can stay short. Read it when you are
about to create a worktree, integrate, or prune — not at startup.

## Where changes go

Make session edits in an external worktree. The operator's standing authorisation of 2026-11-19 covers committing completed, verified work. Stage the paths the session owns, then fast-forward local `master`. Pruning and pushing each require separate approval.

## Why sessions never commit on `master`

`master` is the single shared integration line so several sessions can work in parallel
without colliding. It is checked out in the main checkout, which is the operator's: his own
work is committed there. A session never commits on it; its work reaches `master` only by a
fast-forward from its own branch. (Until 2026-12-15 the main checkout sat on a personal branch,
`maurice`, auto-published to `master` by a post-commit hook and the `ship` command. The branch
was deleted, and the hook, `ship` and the promoter went with it.)

## Why the worktree is EXTERNAL

Under `<worktrees>\` — a *sibling* of the repo, never nested
inside `serenda\`. A worktree nested in the repo can silently fall through to the main
checkout (`master`) if its `.git` gitfile breaks or a tool resolves a path against the repo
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
than by memory. It finds the main checkout by IDENTITY -- the working tree whose `.git` is a
directory, read from its own checkout's gitfile and `commondir` -- never by a folder name, and
compares the target as a resolved path: `d:\downloads\serenda\` and every `serenda-wt` worktree
pass, while any spelling of a main-checkout path (case, `..`, relative, `/d/...`, `\\?\`) and a
worktree nested inside the repo are refused. A checkout picks the guard up from its OWN copy, so
a change to it reaches the main checkout only when it is fast-forwarded into `master`.

## Why each checkout has its own `.venv`

`wt.cmd <topic>` (→ `workflow/tools/wt.py`) builds the worktree to spec — branch `s/<topic>`
off `master`, checked out at `serenda-wt\<topic>` — and refuses a topic/branch/path collision
before touching git. It also gives the worktree its **own `.venv`** and editable-installs the
project into it, which is what makes `import analysis.run` resolve.

That install is per-checkout **by necessity**: it binds one interpreter to one source tree, so
a global one would make every worktree silently import the MAIN checkout's engine (see
`pyproject.toml`). Run everything with the checkout's own `.venv\Scripts\python.exe`, never a
bare `python`. Use `setup.cmd --python-only` for just the main checkout environment. Run `setup.cmd` to install Composer prerequisites and open the UI.

## Integration

Fast-forward your branch into `master` **only**, from the main checkout:

```
git merge-base --is-ancestor master s/<topic>
git merge --ff-only s/<topic>
```

Run any slow check (e.g. the full `runtests.cmd`) on your branch FIRST, then do the ff. If
another session advanced `master` first, the ancestry check fails: rebase your branch onto
`master`, re-check, and retry. Because `master` is checked out, the ff also updates the main
checkout's working tree. If the operator has uncommitted edits to a file the ff touches, git
refuses; stop and report. Never stash, discard or commit his edits to clear the way.

**Committing in a worktree: rebase first, stage only named paths.** In a worktree, rebase onto
`master` immediately before committing, and stage only the paths you changed, by name (`git add
<path> ...`; never `git add --all` / `-A` / `.`). A stale tree committed whole silently reverts
other sessions' work: the ff carries the stale copies of their files as deletions or rollbacks,
and nothing fails (`9a2167eba` deleted lane D2's O.1d hand-off marks and its log entry,
2026-10-02, restored in `7e560ed45`).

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

1. Delete the worktree's `.venv`. Being gitignored it does not block the removal, but
   `git worktree remove` deletes the tree recursively and a Windows file lock on `python.exe`
   makes that fail halfway; clearing it first turns a partial failure into a clean removal.
2. `git worktree remove serenda-wt\<topic>`
3. Confirm the branch is in `master` with `git merge-base --is-ancestor s/<topic> master`,
   then `git branch -D s/<topic>`. The ancestry check against `master` is the safety gate;
   `-D` skips git's own check, which compares against whatever HEAD the command runs in.
4. `git worktree prune` to clear the admin record.

**Never prune before the ff lands on `master`** — that ff is the only confirmation the work is
safe. If `remove` leaves an empty folder behind (a file lock), leave the
folder; `prune` still clears the admin record and the operator removes the husk.

**Never chain commit + ff + prune in one command.** A rejected pre-commit hook leaves the work
UNCOMMITTED while the later `push`/`merge` no-ops against the unchanged tip, and a trailing
`git worktree remove --force` then destroys the tree with the work still in it. Run the commit
alone, confirm `git log -1` actually advanced, *then* ff and prune. Do not `--force` a worktree
that may hold uncommitted work — plain `git worktree remove` refusing a dirty tree is the guard
you want, not an obstacle to override.

## Parked work is addressed or deleted, never archived

A branch that will NOT merge -- parked, ear-refused, marked "not for master", or a `rescue/`
salvage -- is either ADDRESSED (a live owner takes it now) or DELETED. It is never kept "for later"
as a branch, a tag or an evidence folder (operator 2026-09-28: *"archiving is just creating debt.
either we address or delete"*, retiring the 2026-09-25 `archive/*` tags and `serenda-wt\_archive\`).
To delete one:

1. The design doc records what was built, what was measured and why it will not land, in the same
   change -- that record, not the code, is what stops the idea being re-proposed blind. A finding
   file that exists only on the branch is brought to `master` (closed, with its `## Resolution`)
   first.
2. Docs that name the branch, its tip or its evidence paths are reworded to the record, in the same
   change.
3. Remove the worktree and delete the branch as in the prune recipe, with `--force` / `-D` only
   because the operator ruled the work deleted -- the ancestry check does not apply to work that is
   meant to die.

The one exception is a piece a live owner has been handed and will harvest (named in its plan); it
goes the moment that owner lands or drops it.

## Publishing to GitHub

The repository is public on GitHub **without its history** (operator 2026-11-29: the history is for him, the files are for everyone). `github.cmd` (`tools/github_publish.py`, also `tools.cmd github publish`) does it from this repository: it writes ONE snapshot commit of `master`'s tree onto the local `public` branch, a line that shares no commits with `master`, and pushes `public` to the remote's `main`. Run it from the main checkout after work has landed on `master`; it publishes `master`, not your working tree.

- **`.gitignore` is the whole exclusion list.** What `master` tracks is what is published, so a file not to be published is ignored and untracked (`git rm --cached`), never listed anywhere else. Audio, the corpus databases, engraved library PDFs, the Bach source MIDI and every dot folder are ignored. The publish refuses a tree that tracks a dot-folder file, a `.flac` or `.db`, or a file near GitHub's 100 MB limit, which catches a mistake.
- **Dot folders are local.** `.claude/` and `.agents/` are not tracked; `wt.py` copies them from the main checkout into each new worktree, because the guard hook that refuses edits in the main checkout lives in `.claude/settings.json`.
- **Untracking a file deletes it from every checkout that updates to that commit.** Copy such files aside before integrating the commit and restore them after.
- **Only `public` is ever pushed to the public remote, as `main`.** Never push `master`, `--all` or `--mirror` there. Add the remote once with `git remote add github https://github.com/<you>/<repo>.git`.
- Commit hashes quoted in the notes and findings name private history and do not resolve on GitHub.
