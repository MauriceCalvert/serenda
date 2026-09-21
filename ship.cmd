@echo off
REM Serenda: `ship` -- one-word commit for your `maurice` flow. Stages EVERY
REM change in the checkout -- edits, deletions AND new files -- commits them
REM (auto message, or pass your own: `ship "why"`), and the post-commit hook
REM promotes the commit onto the shared `master` line.
REM `.gitignore` is the only thing that decides what stays out; what the stage
REM newly tracks is named on stdout before the commit.
REM With NOTHING to commit it promotes instead -- the finish for a conflicted
REM auto-reconcile (resolve, `git rebase --continue`, then `ship`). This is what
REM retired sync.cmd.
REM Anchored to this file's location, so it runs from anywhere.
python "%~dp0workflow\tools\git_ship.py" %*
pause
