@echo off
REM Sérenda full test suite. Two roots, each with its own pytest.ini/pythonpath:
REM   tests\          -> pythonpath=src  (589 tests)
REM   gestures\tests\ -> pythonpath=.    (31 tests; run from gestures\)
REM Paths are anchored to this file's location, so it runs from anywhere.
REM Exit code is non-zero if EITHER root fails.
setlocal
set FAIL=0

echo === main suite (tests\) ===
python -m pytest "%~dp0tests" %*
if errorlevel 1 set FAIL=1

echo.
echo === gestures suite (gestures\tests\) ===
pushd "%~dp0gestures"
python -m pytest tests %*
if errorlevel 1 set FAIL=1
popd

echo.
if %FAIL%==0 (echo ALL SUITES PASSED) else (echo SUITE FAILURES — see output above)
pause
exit /b %FAIL%
