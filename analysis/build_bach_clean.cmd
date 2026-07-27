@echo off
rem Full bach_clean rebuild: source build -> Tier-1 decoration -> Tier-2 interpret -> certify.
rem
rem Run from the REPO ROOT of the MAIN CHECKOUT (the corpus DBs are gitignored and live
rem only there). There is no partial rebuild: every driver DROPs+CREATEs over the whole
rem corpus and cells_build's df/idf are corpus-wide aggregates, so the chain runs entire
rem or not at all. certify_build is the MANDATORY final gate -- never omit it.
rem
rem   build_bach_clean.cmd              -- stamps the E008 snapshot with today's date
rem   build_bach_clean.cmd 2026-07-27   -- stamps an explicit date
rem
rem Known property, not a defect: tCell.id is minted by INSERT lastrowid and is NOT stable
rem across rebuilds, so any external citation of a cell id is invalidated by this run.

setlocal

set PYTHONUTF8=1
set DB=gestures/corpus/bach_clean.db

rem --run-date is argparse-required on the six interpret builds and is NOT accepted by
rem decorate.py or certify_build.py. It used to be hardcoded here, which silently
rem mis-stamped the snapshot on every re-run.
if "%~1"=="" (
    for /f %%d in ('python -c "import datetime; print(datetime.date.today().isoformat())"') do set RUNDATE=%%d
) else (
    set RUNDATE=%~1
)

echo [build_bach_clean] target   = %DB%
echo [build_bach_clean] run-date = %RUNDATE%

set PYTHONPATH=gestures
echo.
echo === tools.bach_clean.build
python -m tools.bach_clean.build --source gestures/corpus/bach.db --target %DB%
if errorlevel 1 goto :failed

set PYTHONPATH=.
echo.
echo === analysis.decoration.decorate
python -m analysis.decoration.decorate --db %DB%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.build
python -m analysis.interpret.build --db %DB% --run-date %RUNDATE%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.harmony_build
python -m analysis.interpret.harmony_build --db %DB% --run-date %RUNDATE%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.nct_build
python -m analysis.interpret.nct_build --db %DB% --run-date %RUNDATE%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.cadence_build
python -m analysis.interpret.cadence_build --db %DB% --run-date %RUNDATE%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.cells_build
python -m analysis.interpret.cells_build --db %DB% --run-date %RUNDATE%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.theme_build
python -m analysis.interpret.theme_build --db %DB% --run-date %RUNDATE%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.piececlass_build
python -m analysis.interpret.piececlass_build --db %DB% --run-date %RUNDATE%
if errorlevel 1 goto :failed

echo.
echo === analysis.interpret.certify_build  (MANDATORY gate: all 7 HARD checks must be 0)
python -m analysis.interpret.certify_build --db %DB%
if errorlevel 1 goto :failed

echo.
echo === post-build: bar_unreliable census
python -c "import sqlite3; c=sqlite3.connect('gestures/corpus/bach_clean.db'); print(dict(c.execute(\"SELECT value,COUNT(*) FROM tMeta WHERE type='bar_unreliable' GROUP BY value\")))"

echo.
echo [build_bach_clean] OK -- chain complete and certified.
endlocal
exit /b 0

:failed
echo.
echo [build_bach_clean] FAILED at the step above. The corpus is now PARTIALLY REBUILT
echo [build_bach_clean] and must not be trusted or benchmarked -- fix the fault and
echo [build_bach_clean] re-run the whole chain.
endlocal
exit /b 1
