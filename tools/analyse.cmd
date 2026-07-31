@echo off
REM The analysis engine, start to finish -- phase-ordered and FAIL-FAST.
REM
REM   tools\analyse.cmd                                    the whole canonical corpus
REM   tools\analyse.cmd --catalog BWV --numbers 846,847    one catalogue slice
REM   tools\analyse.cmd --genre allemande                  one movement-genre family
REM   tools\analyse.cmd --work-genre prelude-and-fugue     one work-genre family
REM   tools\analyse.cmd --list-genres                      what those two flags accept
REM   tools\analyse.cmd --coverage                         + the 0%% coverage flag list
REM
REM Run from the MAIN CHECKOUT: the corpus DBs are gitignored and live only there (set
REM SERENDA_CORPUS to point elsewhere).
REM
REM No PYTHONPATH and no pushd: the engine imports resolve from this checkout's editable install
REM (pyproject.toml), which is also why the checkout's OWN interpreter is used rather than whatever
REM `python` is on PATH -- a different one would analyse through a different checkout's source.
REM setup.cmd creates it.
setlocal
set PYTHONUTF8=1
set ROOT=%~dp0..
set PY=%ROOT%\.venv\Scripts\python.exe

if not exist "%PY%" (
    echo FATAL: no venv in this checkout -- "%PY%" does not exist.
    echo Run setup.cmd once to create it, then re-run this.
    exit /b 1
)

REM This driver only READS the corpus. The two phases that WRITE it -- 8 decorate, 9 interpret --
REM belong to tools\corpus\build_canonical.cmd, and phase 1 here refuses a corpus they have not
REM been run over rather than analysing one with no Tier-1/Tier-2 layer.
"%PY%" "%~dp0analysis\analysis_engine.py" %*
if errorlevel 1 goto :failed

exit /b 0

:failed
echo *** ANALYSIS FAILED -- the run is incomplete; fix the fault and re-run the whole chain. ***
exit /b 1
