@echo off
REM Sérenda activity log VIEW: print every entry under workflow/completed/
REM (newest first). Read-only; entries are one-file-per-entry (log.cmd), so the
REM log never conflicts on integration. Older history is under workflow/archive/.
python "%~dp0workflow\tools\completed.py"
