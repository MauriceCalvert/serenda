@echo off
REM Serenda full test suite -- EVERY location in the repo that holds tests.
REM
REM Four roots. The engine root needs no path setup at all: the import root comes from
REM the editable install in THIS checkout's .venv (pyproject.toml). That is why every
REM suite runs on that interpreter rather than on whatever `python` happens to resolve
REM to -- a global interpreter would either fail to import the engine or, worse, import
REM a different checkout's. The three tool roots additionally put their OWN directory on
REM the path (their modules import each other as flat siblings), so each must run with
REM that directory as cwd.
REM
REM   tests\                 -> the engine suite, and since the import-root collapse
REM                             also the analysis\, chromatic\ and corpus\ subpackages
REM                             that used to be four separate roots
REM   tools\                 -> the tools' own *_test.py (each bootstraps its own
REM                             sys.path), run from the repo root like the engine;
REM                             lab\ and callgraph\ are ignored here, run below
REM   workflow\tools\        -> flat script dir (includes lawcheck\)
REM   tools\lab\             -> flat script dir
REM   tools\callgraph\       -> flat script dir
REM
REM Until 2026-07-29 this ran 2 of the then 7 roots, so 45 test files were never
REM executed by "the full suite" -- which is how the chromatic prototype came to sit
REM with three collection errors and tools\lab\subject_runner.py with two dead
REM imports (#0212), both unnoticed. Add a root here when you add tests.
REM It happened again: tools\*_test.py (62 files by 2026-10-09) ran in no suite, which
REM is how a G3d span change broke tools\nvoice_finals_census_test.py unseen (G3d
REM review R, docs\Tier3_Design\scarlatti_grips\build_log.md). Hence the tools root.
REM
REM Paths are anchored to this file's location, so it runs from anywhere.
REM Exit code is non-zero if ANY root fails.
REM Scripted invocation must redirect stdin (runtests.cmd ... ^< NUL) or the trailing
REM pause blocks; the pause is kept for the operator's interactive run.
setlocal
set FAIL=0

REM This checkout's interpreter. Resolved once and passed down, so a missing venv is one
REM clear message here instead of four ModuleNotFoundError storms below.
set PY=%~dp0.venv\Scripts\python.exe
if not exist "%PY%" (
    echo FATAL: no venv in this checkout -- "%PY%" does not exist.
    echo Run setup.cmd once to create it, then re-run this.
    exit /b 1
)

call :suite "engine"    "%~dp0."                tests  %*
call :suite "tools"     "%~dp0."                tools  --ignore=tools\lab --ignore=tools\callgraph %*
call :suite "workflow" "%~dp0workflow\tools"   .      %*
call :suite "lab"       "%~dp0tools\lab"        .      %*
call :suite "callgraph" "%~dp0tools\callgraph"  .      %*

echo.
if %FAIL%==0 (echo ALL SUITES PASSED) else (echo SUITE FAILURES -- see output above)
pause
exit /b %FAIL%

REM ---------------------------------------------------------------------------
REM :suite <label> <cwd> <target> [pytest args...]
REM
REM The pushd is CHECKED. Unchecked, a failed pushd left the previous cwd in
REM place and the relative target then resolved against the repo root -- so
REM "gestures tests" silently re-ran the engine suite and the driver still
REM printed ALL SUITES PASSED with a whole root missing. A root that cannot be
REM entered is a hard stop, not a pass.
REM ---------------------------------------------------------------------------
:suite
setlocal
set LABEL=%~1
set DIR=%~2
set TARGET=%~3
shift & shift & shift
echo.
echo === %LABEL% suite (%TARGET%) ===
pushd "%DIR%"
if errorlevel 1 (
    echo FATAL: cannot enter "%DIR%" -- suite "%LABEL%" was NOT run
    endlocal & set FAIL=1
    exit /b 1
)
"%PY%" -m pytest "%TARGET%" %1 %2 %3 %4 %5 %6 %7 %8 %9
set RC=%ERRORLEVEL%
popd
endlocal & if not "%RC%"=="0" (set FAIL=1)
exit /b 0
