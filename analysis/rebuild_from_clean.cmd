@echo off
rem Rebuild the workset-driven analysis from bach_clean.db (the REPAIRED corpus) rather
rem than bach.db. Run from the REPO ROOT of the main checkout.
rem
rem   rebuild_from_clean.cmd              -- preflight only, writes nothing
rem   rebuild_from_clean.cmd --emit       -- + write the clean_<name>.yaml descriptors
rem   rebuild_from_clean.cmd --emit --run -- + run analysis.run on each
rem
rem The preflight is the point: bach_clean.db is a FILTERED corpus (882 pieces vs 1883),
rem not a repaired copy, so a repointed workset selects fewer pieces. The driver reports
rem the loss per workset and refuses the sets it cannot honestly move -- explicit-id
rem families, empty results, and other composers' DBs. See finding #0201 for what still
rem needs a code change (the device/grammar extractors and build_samples.py hardcode the
rem filename bach.db).

setlocal
set PYTHONUTF8=1
set PYTHONPATH=.

python -m analysis.rebuild_from_clean %*
if errorlevel 1 goto :failed

endlocal
exit /b 0

:failed
echo.
echo [rebuild_from_clean] FAILED -- see the error above. Nothing downstream was consumed.
endlocal
exit /b 1
