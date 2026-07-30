@echo off
REM Canonical-corpus build chain (canonical_corpus_spec.md S8 + population design).
REM Run from the MAIN CHECKOUT (corpus DBs are gitignored, main-checkout only):
REM   tools\corpus\build_canonical.cmd [E:\Music\midi\Bach]
REM The chain runs entire or not at all; certify is the MANDATORY final gate --
REM never omit it, never trust a DB whose certify step did not run green.
REM
REM No PYTHONPATH and no pushd here any more: the engine imports resolve from this
REM checkout's editable install (pyproject.toml). That is also why the checkout's OWN
REM interpreter is used rather than whatever `python` is on PATH -- a different one
REM would build against a different checkout's source. setup.cmd creates it.
setlocal
set PYTHONUTF8=1
set SOURCES=%1
if "%SOURCES%"=="" set SOURCES=E:\Music\midi\Bach
set ROOT=%~dp0..\..
set DB=%ROOT%\corpus\canonical.db
set PY=%ROOT%\.venv\Scripts\python.exe
set RULES=%ROOT%\src\corpus\tools\canonical\source_exclusions.yaml

if not exist "%PY%" (
    echo FATAL: no venv in this checkout -- "%PY%" does not exist.
    echo Run setup.cmd once to create it, then re-run this.
    exit /b 1
)

echo === build (phases 0-6 + vMovement) ===
"%PY%" "%~dp0canonical_build.py" --sources "%SOURCES%" --db "%DB%"
if errorlevel 1 goto :failed

echo === certify (phase 7, mandatory gate) ===
"%PY%" "%~dp0canonical_certify_cli.py" --db "%DB%" --sources "%SOURCES%" --exclusions "%RULES%"
if errorlevel 1 goto :failed

echo BUILD GREEN: %DB%
exit /b 0

:failed
echo *** BUILD FAILED -- the target must not be trusted; fix the fault and re-run the whole chain (delete %DB% first). ***
exit /b 1
