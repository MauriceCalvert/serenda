@echo off
REM Regenerate the whole committed DCP subject library in one go (data\counterpoint\subjects\_readme.md,
REM "Re-sweep after 2026-09-17"): the four 2-voice frames, promote, then the two 3-voice frames layered onto the
REM PROMOTED 2-voice invertible frames, promote. Stops at the first step that fails, before anything after it is
REM promoted. Run from anywhere; it works in this checkout. About thirteen hours at 16 workers, eleven and a half of
REM them in step 3 (2026-10-06); the default is 24 (his count for this script, 2026-10-07); set DCP_WORKERS to use
REM fewer. A unit a MemoryError kills is re-run once; one killed twice is logged and recorded in its manifest's
REM failed_units, and the step completes. Sweep output lands in output\resweep and output\resweep3.
REM
REM   dcp_resweep_all.cmd        every step, 1-8
REM   dcp_resweep_all.cmd 3      RESUME at step 3: the steps before it are kept as they lie in output\resweep*
REM
REM The whole run holds the MACHINE LOCK (tools\machine_lock.py): it re-launches itself under `machine_lock.py run`
REM unless it already holds it, so every other session's heavy job queues behind it (2026-10-06: run beside other
REM sessions' composes, its step 3 died of MemoryError).
setlocal
pushd "%~dp0..\.."
if not defined DCP_WORKERS set DCP_WORKERS=24
set PY=.venv\Scripts\python.exe
set SWEEP=%PY% tools\dcp\dcp_subject_search.py --harmonic-rhythm bar --metre 4/4 --mode both --workers %DCP_WORKERS%
set FROM=%~1
if "%FROM%"=="" set FROM=1
for %%s in (1 2 3 4 5 6 7 8) do if "%FROM%"=="%%s" goto :lock
echo === refused: the start step must be one of 1-8, got "%FROM%"
popd
endlocal
exit /b 2

:lock
if defined SERENDA_HEAVY_LOCK_PID goto :step%FROM%
%PY% tools\machine_lock.py run --label "dcp_resweep_all from step %FROM% (%DCP_WORKERS% workers)" -- cmd /c "%~f0" %FROM%
set RC=%errorlevel%
popd
endlocal & exit /b %RC%

:step1
echo === 1/8 4-4_1bar_bar_2v
%SWEEP% --length-bars 1 --seeds 100 --seed-base 0 --out output\resweep\4-4_1bar_bar_2v --log-file output\resweep\4-4_1bar_bar_2v.log || goto :failed
:step2
echo === 2/8 4-4_1bar_bar_2v_line
%SWEEP% --length-bars 1 --seeds 100 --seed-base 0 --invertible false --out output\resweep\4-4_1bar_bar_2v_line --log-file output\resweep\4-4_1bar_bar_2v_line.log || goto :failed
:step3
echo === 3/8 4-4_2bar_bar_2v
%SWEEP% --length-bars 2 --seeds 100 --seed-base 0 --out output\resweep\4-4_2bar_bar_2v --log-file output\resweep\4-4_2bar_bar_2v.log || goto :failed
:step4
echo === 4/8 4-4_2bar_bar_2v_line
%SWEEP% --length-bars 2 --seeds 100 --seed-base 0 --invertible false --out output\resweep\4-4_2bar_bar_2v_line --log-file output\resweep\4-4_2bar_bar_2v_line.log || goto :failed
:step5
echo === 5/8 promote the 2-voice frames
%PY% tools\dcp\dcp_promote_subjects.py --src output\resweep || goto :failed
:step6
echo === 6/8 4-4_1bar_bar_3v (layered onto the promoted 4-4_1bar_bar_2v)
%SWEEP% --voices 3 --length-bars 1 --out output\resweep3 --log-file output\resweep3\4-4_1bar_bar_3v.log || goto :failed
:step7
echo === 7/8 4-4_2bar_bar_3v (layered onto the promoted 4-4_2bar_bar_2v)
%SWEEP% --voices 3 --length-bars 2 --out output\resweep3 --log-file output\resweep3\4-4_2bar_bar_3v.log || goto :failed
:step8
echo === 8/8 promote the 3-voice frames
%PY% tools\dcp\dcp_promote_subjects.py --src output\resweep3 || goto :failed

echo === done: all six frames re-swept and promoted into data\counterpoint\subjects
popd
endlocal
exit /b 0

:failed
echo === FAILED at the step above; nothing after it ran or was promoted. The logs are in output\resweep and output\resweep3.
echo === Resume at that step with: tools\dcp\dcp_resweep_all.cmd ^<step^>
popd
endlocal
exit /b 1
