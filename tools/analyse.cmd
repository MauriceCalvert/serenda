@echo off
REM The analysis engine, start to finish -- phase-ordered and FAIL-FAST (analyse.py).
REM
REM   tools\analyse.cmd                                    the whole canonical corpus
REM   tools\analyse.cmd --catalog BWV --numbers 846,847    one catalogue slice
REM   tools\analyse.cmd --coverage                         + the 0%% coverage flag list
REM
REM Run from the MAIN CHECKOUT: the corpus DBs are gitignored and live only there (set
REM SERENDA_CORPUS to point elsewhere).
REM
REM This driver only READS the corpus. The two phases that write it -- 8 decorate, 9 interpret --
REM belong to src\corpus\build_canonical.cmd, and phase 1 here refuses a corpus they have not
REM been run over rather than analysing a corpus with no Tier-1/Tier-2 layer.
setlocal
set PYTHONUTF8=1
pushd "%~dp0.."
set PYTHONPATH=src;tools

python tools\analyse.py %*
if errorlevel 1 goto :failed

popd
exit /b 0

:failed
popd
echo *** ANALYSIS FAILED -- the run is incomplete; fix the fault and re-run the whole chain. ***
exit /b 1
