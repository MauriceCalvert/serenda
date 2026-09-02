@echo off
REM Serenda: promote your `maurice` commits onto the shared `master` line -- a
REM manual run of the same logic the post-commit hook runs automatically on every
REM commit. Use it after resolving an auto-reconcile conflict (resolve, `git
REM rebase --continue`, then `sync`), or any time to force a promote / catch-up.
REM Anchored to this file's location, so it runs from anywhere.
python "%~dp0workflow\tools\git_publish.py" %*
