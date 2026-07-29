@echo off
REM Serenda full test suite -- EVERY location in the repo that holds tests.
REM
REM Seven roots. They are separate because each needs a different sys.path: the
REM engine roots have their own pytest.ini pythonpath, and the three tool roots
REM put their OWN directory on the path (their modules import each other as flat
REM siblings), so each must run with that directory as cwd.
REM
REM   tests\                 -> pythonpath=src .   the engine suite
REM   analysis\tests\        -> pythonpath=src .   the analysis harness
REM   gestures\tests\        -> pythonpath=.       run from gestures\
REM   rtsf\tests\            -> conftest inserts src\ + rtsf\
REM   workflow\tools\        -> flat script dir (includes lawcheck\)
REM   tools\lab\             -> flat script dir
REM   tools\callgraph\       -> flat script dir
REM
REM Until 2026-07-29 this ran the first two ONLY, so 45 test files across five
REM roots were never executed by "the full suite" -- which is how rtsf\ came to
REM sit with three collection errors and tools\lab\subject_runner.py with two
REM dead imports (#0212), both unnoticed. Add a root here when you add tests.
REM
REM Paths are anchored to this file's location, so it runs from anywhere.
REM Exit code is non-zero if ANY root fails.
setlocal
set FAIL=0

call :suite "engine"    "%~dp0."                tests           %*
call :suite "analysis"  "%~dp0."                analysis\tests  %*
call :suite "gestures"  "%~dp0gestures"         tests           %*
call :suite "chromatic" "%~dp0rtsf"             tests           %*
call :suite "workflow"  "%~dp0workflow\tools"   .               %*
call :suite "lab"       "%~dp0tools\lab"        .               %*
call :suite "callgraph" "%~dp0tools\callgraph"  .               %*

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
python -m pytest "%TARGET%" %1 %2 %3 %4 %5 %6 %7 %8 %9
set RC=%ERRORLEVEL%
popd
endlocal & if not "%RC%"=="0" (set FAIL=1)
exit /b 0
