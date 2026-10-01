@echo off
REM Serenda compose: compose piece(s) from a brief YAML or inline --genre (tools/compose.py).
REM Anchored to this file's location, so it runs from anywhere. Uses THIS checkout's own venv
REM -- compose imports the src/ package, so a bare `python` would miss it (CLAUDE.md) -- and
REM caps the BLAS thread pool FIRST (runbook S0 preflight): compose's seed pool caps its own
REM workers (tools\blas_caps.py), and these lines cap compose's OWN process too, where --publish
REM and a suite assembly compose; uncapped, OpenBLAS emits garbage pieces SILENTLY. setlocal keeps
REM them scoped to this invocation; the exit code is compose.py's own status (0 all produced,
REM 1 at least one not -- finding #0287).
REM   compose.cmd --genre invention --home-key C --seed 1000 --out output\lab
REM   compose.cmd --genre invention --seed 1000 --consort baroque_recorder_duo --out output\lab
REM (--consort auto-derives the humanise instrument from the consort; --humanise, if given,
REM  only picks the STYLE.)
setlocal
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
"%~dp0.venv\Scripts\python.exe" "%~dp0tools\compose.py" %*
