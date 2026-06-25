@echo off
REM Serenda parallel-work helper: create an EXTERNAL git worktree on an
REM s/<topic> branch off master, at ..\serenda-wt\<topic> (a sibling of the
REM repo, never nested in it). Path is anchored to this file's location, so it
REM runs from anywhere. Exit code is wt.py's: 0 = made, non-zero = refused.
REM   wt.cmd <topic>      e.g.  wt.cmd figure-trading
python "%~dp0workflow\tools\wt.py" %*
