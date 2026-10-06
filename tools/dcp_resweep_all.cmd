@echo off
REM Regenerate the whole committed DCP subject library in one go (data\counterpoint\subjects\_readme.md,
REM "Re-sweep after 2026-09-17"): the four 2-voice frames, promote, then the two 3-voice frames layered onto the
REM PROMOTED 2-voice invertible frames, promote. Stops at the first step that fails, before anything after it is
REM promoted. Run from anywhere; it works in this checkout. About two hours at 16 workers (his count since 2026-10-04; 32 ran out of commit
REM memory); set DCP_WORKERS to use fewer. Sweep output lands in output\resweep and output\resweep3.
setlocal
pushd "%~dp0.."
if not defined DCP_WORKERS set DCP_WORKERS=24
set PY=.venv\Scripts\python.exe
set SWEEP=%PY% tools\dcp_subject_search.py --harmonic-rhythm bar --metre 4/4 --mode both --workers %DCP_WORKERS%

echo === 1/8 4-4_1bar_bar_2v
%SWEEP% --length-bars 1 --seeds 100 --seed-base 0 --out output\resweep\4-4_1bar_bar_2v --log-file output\resweep\4-4_1bar_bar_2v.log || goto :failed
echo === 2/8 4-4_1bar_bar_2v_line
%SWEEP% --length-bars 1 --seeds 100 --seed-base 0 --invertible false --out output\resweep\4-4_1bar_bar_2v_line --log-file output\resweep\4-4_1bar_bar_2v_line.log || goto :failed
echo === 3/8 4-4_2bar_bar_2v
%SWEEP% --length-bars 2 --seeds 100 --seed-base 0 --out output\resweep\4-4_2bar_bar_2v --log-file output\resweep\4-4_2bar_bar_2v.log || goto :failed
echo === 4/8 4-4_2bar_bar_2v_line
%SWEEP% --length-bars 2 --seeds 100 --seed-base 0 --invertible false --out output\resweep\4-4_2bar_bar_2v_line --log-file output\resweep\4-4_2bar_bar_2v_line.log || goto :failed
echo === 5/8 promote the 2-voice frames
%PY% tools\dcp_promote_subjects.py --src output\resweep || goto :failed
echo === 6/8 4-4_1bar_bar_3v (layered onto the promoted 4-4_1bar_bar_2v)
%SWEEP% --voices 3 --length-bars 1 --out output\resweep3 --log-file output\resweep3\4-4_1bar_bar_3v.log || goto :failed
echo === 7/8 4-4_2bar_bar_3v (layered onto the promoted 4-4_2bar_bar_2v)
%SWEEP% --voices 3 --length-bars 2 --out output\resweep3 --log-file output\resweep3\4-4_2bar_bar_3v.log || goto :failed
echo === 8/8 promote the 3-voice frames
%PY% tools\dcp_promote_subjects.py --src output\resweep3 || goto :failed

echo === done: all six frames re-swept and promoted into data\counterpoint\subjects
popd
endlocal
exit /b 0

:failed
echo === FAILED at the step above; nothing after it ran or was promoted. The logs are in output\resweep and output\resweep3.
popd
endlocal
exit /b 1
