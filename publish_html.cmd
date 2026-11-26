@echo off
REM Serenda exhibition pages: rewrite publish\index.html and its French twin publish\florence.html
REM from every publish\NNN_* bundle (tools/publish_html.py; runbook S4). Re-run after every publish.
REM Anchored to this file's location, so it runs from anywhere; uses THIS checkout's own venv.
REM The exit code is publish_html.py's own (non-zero when a French title phrase is missing from
REM tools\publish_page\florence.yaml, which it names).
REM   publish_html.cmd
"%~dp0.venv\Scripts\python.exe" "%~dp0tools\publish_html.py" %*
pause