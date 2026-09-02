@echo off
REM Serenda: `ship` -- one-word commit for your `maurice` flow. Stages your
REM tracked edits, commits them (auto message, or pass your own: `ship "why"`),
REM and the post-commit hook promotes the commit onto the shared `master` line.
REM New files are deliberate: `git add` them first, then `ship`.
REM Anchored to this file's location, so it runs from anywhere.
python "%~dp0workflow\tools\git_ship.py" %*
