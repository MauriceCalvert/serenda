@echo off
REM Serenda: publish the tree of master to GitHub as one new snapshot commit on the `public` branch, and push it.
REM Private history stays here; see workflow\git_sop.md "Publishing to GitHub". Pass --no-push to only write the snapshot.
python "%~dp0tools\github_publish.py" %*
pause
