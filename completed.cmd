@echo off
REM Sérenda activity log VIEW: print every entry under workflow/completed.d/
REM (newest first) then the historical completed.md tail. Read-only; entries are
REM one-file-per-entry (log.cmd), so the log never conflicts on integration.
python "%~dp0workflow\tools\completed.py"
