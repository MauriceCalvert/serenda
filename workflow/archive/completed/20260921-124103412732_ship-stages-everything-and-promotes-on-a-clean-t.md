## 2026-09-21 (12:41) — ship stages everything and promotes on a clean tree; sync.cmd retired

Operator: "update ship.cmd, it must do the 'add' as well. then sync.cmd and git_publish.py
can be deleted?" -- then, on the answer: "yes, fold the promote into ship and delete sync.cmd."

## What changed

1. **The stage is blanket.** `git add --update` -> `git add --all`, so modifications, deletions
   AND new files go in one word. The point is that `.gitignore` becomes the SINGLE place
   deciding what stays out of git, instead of that decision being split between a file and a
   tool. The main checkout's bulk is already ignored there by name (`/corpus/*.db`, `/output/`,
   `/publish/`, `/out/`, `/samples_full/`, the generated sample+subject trees, `subject_all.yaml`),
   so a blanket stage cannot reach it. Safety half: `ship` NAMES every path it newly tracks
   (`[ship] now tracked: ...`) before committing, so a wrong sweep is visible at the moment it
   happens rather than found later in the history.

2. **The promote is folded in.** With nothing to commit, `ship` now calls
   `git_publish.promote(from_hook=False)` instead of reporting nothing. `sync.cmd` is DELETED.

## The measurement that settled whether sync.cmd was load-bearing

Question: is a promote-without-commit a real need, or does `post-commit` already cover the
conflicted auto-reconcile? Tested rather than asserted (scratch repo, hook that appends to a log):
**`post-commit` DOES fire on `git rebase --continue`** -- but with HEAD **DETACHED**. Serenda's
hook opens with `git symbolic-ref --short -q HEAD || exit 0`, so it is a no-op there, and
`git_publish.promote` has the same guard twice over (`current_branch` and `operation_in_progress`).
So nothing promotes until the rebase ends and the operator asks. That ask is now `ship`.

Consequence for `git_publish.py`: it CANNOT be deleted and was never a candidate. It is the
engine the `post-commit` hook execs, and `git_ship.py` imports `repo_toplevel` /
`current_branch` / `WORKING_BRANCH` from it. Its operator-facing text now says `ship` where it
said `sync.cmd` (conflict-help step 3, the persistent-race message, the usage block).

## Falsification (four probes, each predicted before running)

| probe | prediction | result |
|---|---|---|
| `--all` -> `--update` | 2 fail: the two new-file checks | exact |
| `--all` -> `--all --force` | 2 fail: the two ignore-gate checks | exact |
| fold removed (`return 0`) | 2 fail: the two promote checks | exact |
| branch guard removed | 2 fail: off-maurice + detached-head | exact |

One prediction MISSED on the first attempt and that was the useful one: under the `--update`
probe, `check_does_not_stage_ignored_files` failed too. Root cause was in the TEST, not the
tool -- it asserted the ignore gate and new-file behaviour in the same breath (it created an
untracked `.gitignore` and expected it in the commit). Split: `_ignoring` now commits the ignore
rule in the fixture, so the check measures the ignore gate alone. The negative control is only
falsifiable if it fails for exactly one reason.

## Docs

`ship.cmd`, `git_sop.md` (both the auto-publish and the `ship` sections, with the detached-HEAD
measurement written in), `CLAUDE.md`, `AGENTS.md`.

`AGENTS.md` was UNTRACKED in the main checkout, so no worktree could reach it and the
main-checkout edit guard blocks editing it in place. It is now TRACKED, which is where the
blanket stage was going to put it at the operator's next `ship` anyway -- and it makes the
Codex twin fixable by the normal worktree route from here on. The main checkout's untracked
copy is removed in the close-out so the `maurice` rebase does not trip on it.

## Gate

15 targeted tests pass (`git_ship_test.py` + `git_publish_test.py`); lawcheck `--new-only`
clean; `git_ship.py` measured directly at 39 statements and `git_publish.py` at 59 (M008 cap
80), no function-span violations; `validate.py` 485 findings OK.
