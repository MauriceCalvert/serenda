@echo off
REM Three-voice layer for EVERY promoted two-voice frame, in one command (frames: dcp_frames_3v.yaml).
REM
REM   dcp_layer_all.cmd                          a new run under output\layer3
REM   dcp_layer_all.cmd --resume <run dir>       continue a run from its checkpoints
REM   dcp_layer_all.cmd --max-units 8            a short trial: 8 units per frame
REM
REM Any further arguments go straight to dcp_subject_search.py. DCP_WORKERS sets the worker count (default 16).
REM The run holds the MACHINE LOCK (tools\machine_lock.py), like dcp_resweep_all.cmd: it re-launches itself under
REM `machine_lock.py run` unless it already holds it.
setlocal
pushd "%~dp0..\.."
if not defined DCP_WORKERS set DCP_WORKERS=16
set PY=.venv\Scripts\python.exe
if defined SERENDA_HEAVY_LOCK_PID goto :run
%PY% tools\machine_lock.py run --label "dcp_layer_all (%DCP_WORKERS% workers)" -- cmd /c "%~f0" %*
set RC=%errorlevel%
popd
endlocal & exit /b %RC%

:run
echo %* | findstr /c:"--resume" >nul && (
    %PY% tools\dcp\dcp_subject_search.py --workers %DCP_WORKERS% %*
) || (
    %PY% tools\dcp\dcp_subject_search.py --voices 3 --configs tools\dcp\dcp_frames_3v.yaml --workers %DCP_WORKERS% --out output\layer3 %*
)
set RC=%errorlevel%
popd
endlocal & exit /b %RC%
