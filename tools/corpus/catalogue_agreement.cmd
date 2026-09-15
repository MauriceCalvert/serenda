@echo off
REM Check bach_catalogue.yaml against the corpus, and project the coverage it would give.
REM Run from the MAIN CHECKOUT (the corpus DBs are gitignored and live only there; from a
REM worktree set SERENDA_CORPUS to point at the main checkout's corpus\ dir):
REM
REM   tools\corpus\catalogue_agreement.cmd
REM   tools\corpus\catalogue_agreement.cmd --catalogue <path> --corpus <dir> --db canonical.db
REM
REM Exit 0 = every ordinal the corpus encodes for a COMPLETELY enumerated work is named.
REM Exit 1 = it names the ones that are not. That is a REGRESSION: finding 0253's defect list
REM (BWV 988, 995, 1033, 537, 901) was fixed when it closed, so exit 1 is never expected.
REM
REM READ-ONLY: it opens the corpus with mode=ro and never writes. Run it BEFORE asking for a
REM rebuild -- it answers "what will the rebuild change?" without the 1.4 GB rebuild.
REM
REM Anchored to this file's location so it runs from anywhere, and it uses the checkout's OWN
REM interpreter rather than whatever `python` is on PATH: a bare `python` has no editable
REM install, so `import analysis` and `import corpus` do not resolve (pyproject.toml).
setlocal
set PYTHONUTF8=1
set ROOT=%~dp0..\..
set PY=%ROOT%\.venv\Scripts\python.exe

if not exist "%PY%" (
    echo FATAL: no venv in this checkout -- "%PY%" does not exist.
    echo Run setup.cmd once to create it, then re-run this.
    exit /b 1
)

"%PY%" "%~dp0catalogue_agreement_cli.py" %*
exit /b %errorlevel%
