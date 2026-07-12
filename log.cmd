@echo off
REM Sérenda activity log: write a dated entry file to workflow/completed/,
REM newline-safe (never churns LF<->CRLF). The body is read from stdin; the
REM title is the quoted argument. Path is anchored to this file's location.
REM   echo "what I did" | log.cmd "Short title"
REM   log.cmd "Short title" < entry_body.md
python "%~dp0workflow\tools\log.py" %*
