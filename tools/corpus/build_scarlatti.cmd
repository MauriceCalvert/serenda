@echo off
REM Scarlatti corpus build: corpus\scarlatti.db, the CANONICAL schema, from the 69 DCML
REM expert-annotated sonatas (docs\Tier3_Design\dcml\dcml_programme.md S7). The same chain as
REM build_canonical.cmd under the `scarlatti` profile: its own catalogue
REM (docs\Tier6_Reference\scarlatti_catalogue.yaml), no played roster, no committed root, only the
REM DCML root -- written before the first build on a machine by
REM   .venv\Scripts\python.exe tools\corpus\dcml_to_midi.py --dcml d:\downloads\DCML --out d:\downloads\serenda\sources\dcml
REM Run from the MAIN CHECKOUT (the DBs are gitignored, main-checkout only; a worktree may rehearse
REM into its own corpus\):
REM   tools\corpus\build_scarlatti.cmd [d:\downloads\serenda\sources\dcml\scarlatti]
REM Smart and idempotent, certify last and mandatory -- exactly as build_canonical.cmd.
setlocal
set PYTHONUTF8=1
set DCML=%1
if "%DCML%"=="" set DCML=d:\downloads\serenda\sources\dcml\scarlatti
set ROOT=%~dp0..\..
set DB=%ROOT%\corpus\scarlatti.db
set PY=%ROOT%\.venv\Scripts\python.exe
set CATALOGUE=%ROOT%\docs\Tier6_Reference\scarlatti_catalogue.yaml

if not exist "%PY%" (
    echo FATAL: no venv in this checkout -- "%PY%" does not exist.
    echo Run setup.cmd once to create it, then re-run this.
    exit /b 1
)

echo === converge (profile scarlatti) ===
"%PY%" "%~dp0canonical_build.py" --profile scarlatti --dcml "%DCML%" --db "%DB%"
if errorlevel 1 goto :failed

echo === certify (MANDATORY gate -- runs LAST, read-only) ===
"%PY%" "%~dp0canonical_certify_cli.py" --profile scarlatti --db "%DB%" --dcml "%DCML%" --catalogue "%CATALOGUE%"
if errorlevel 1 goto :failed

echo BUILD GREEN: %DB%
exit /b 0

:failed
echo BUILD FAILED -- read the log above; the DB is NOT certified.
exit /b 1
