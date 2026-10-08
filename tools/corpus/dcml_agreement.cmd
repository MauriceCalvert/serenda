@echo off
REM Measure canonical.db's derived harmony, keys and cadences against a DCML expert-annotated corpus.
REM
REM   tools\corpus\dcml_agreement.cmd --dcml d:\downloads\serenda\bach_en_fr_suites-main
REM   tools\corpus\dcml_agreement.cmd --dcml <root> --corpus <dir> --db canonical.db --floor 0.8
REM
REM The DCML corpus is external (CC BY-NC-SA 4.0) and never committed: pass its root. The corpus
REM DBs live in the MAIN CHECKOUT; from a worktree set SERENDA_CORPUS or pass --corpus.
REM
REM READ-ONLY on both sides. A measurement, not a gate: exit 0 whatever it finds.
REM
REM Uses the checkout's OWN interpreter: a bare `python` has no editable install, so
REM `import analysis` and `import corpus` do not resolve (pyproject.toml).
setlocal
set PYTHONUTF8=1
set ROOT=%~dp0..\..
set PY=%ROOT%\.venv\Scripts\python.exe

if not exist "%PY%" (
    echo FATAL: no venv in this checkout -- "%PY%" does not exist.
    echo Run setup.cmd once to create it, then re-run this.
    exit /b 1
)

"%PY%" "%~dp0dcml_agreement_cli.py" %*
exit /b %errorlevel%
